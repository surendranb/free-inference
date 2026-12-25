#!/usr/bin/env python3
"""Telemetry Standard v1 nightly job (docs/telemetry.md). IDENTICAL vendored script in all five repos.

For the previous UTC day:
  1. reads the raw per-request points from this site's Cloudflare Analytics Engine dataset;
  2. archives the raw rows to Cloudflare R2 as gzip-compressed JSONL
     (one object per site per day: telemetry-raw/site=<site>/date=YYYY-MM-DD/raw.jsonl.gz);
  3. writes derived daily rollups to Cloudflare D1 (telemetry_daily):
     day x site x audience x client_class x harness x path x format x country.

Missing credentials make the corresponding step a no-op with a notice; the job never
writes to a site or affects live traffic.
"""
from __future__ import annotations

import argparse
import datetime
import gzip
import hashlib
import hmac
import io
import json
import os
import re
import sys
import urllib.error
import urllib.parse
import urllib.request
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent

SITE_BY_DATASET = {
    "freeinference_events": "free-inference",
    "freesandboxes_events": "free-sandboxes",
    "freedbs_events": "free-dbs",
    "freetraces_events": "free-traces",
    "fdejobsboard_events": "fdejobsboard",
}
SITE_BY_DIR = {v: v for v in SITE_BY_DATASET.values()}

# --- derivation (mirrors deriveClient() in functions/_telemetry.js; never drops raw fields) ---

AGENT_FOR_HUMAN = [
    ("chatgpt-user", "ChatGPT-User"),
    ("claude-user", "Claude-User"),
    ("perplexity-user", "Perplexity-User"),
    ("exauser", "ExaUser"),
    ("duckassistbot", "DuckAssistBot"),
    ("meta-externalfetcher", "Meta-ExternalFetcher"),
    ("mistralai-user", "MistralAI-User"),
    ("grok", "Grok/xAI"),
    ("claude-code", "Claude Code"),
    ("claudecode", "Claude Code"),
    ("opencode", "OpenCode"),
    ("codex_cli", "Codex CLI"),
    ("codex-cli", "Codex CLI"),
    ("cursor-grokbot", "Cursor-GrokBot"),
    ("muse-personalagent", "Muse-PersonalAgent"),
    ("freeapiscout", "FreeAPIScout"),
    ("hermes", "Hermes"),
    ("pi/", "Pi Agent"),
    ("deepseek-harness", "deepseek-harness"),
]
INDEXER_AI_RAG = [
    ("oai-searchbot", "OAI-SearchBot"),
    ("perplexitybot", "PerplexityBot"),
    ("exasearchbot", "ExaSearchBot"),
    ("keenablebot", "KeenableBot"),
    ("claude-searchbot", "Claude-SearchBot"),
    ("linkupbot", "LinkupBot"),
    ("shapbot", "ShapBot"),
    ("youbot", "YouBot"),
    ("amazonbot", "Amazonbot"),
    ("bravebot", "BraveBot"),
]
INDEXER_TRAINING = ["gptbot", "claudebot", "ccbot", "bytespider", "google-extended", "reflectionbot", "meta-externalagent", "diffbot"]
INDEXER_SEARCH = ["googlebot", "googleother", "bingbot", "applebot", "yandexbot", "duckduckbot", "baiduspider", "petalbot", "sogou"]
BOT_MARKERS = ["bot", "crawl", "spider", "slurp", "headless", "scrape", "monitor", "checker", "scanner", "shodan", "censys", "facebookexternalhit", "discordbot", "slackbot", "preview", "archiver", "fetcher"]
CLI_MARKERS = ["curl", "httpie", "wget", "python", "requests", "httpx", "urllib", "aiohttp", "node-fetch", "undici", "axios", "bun/", "deno", "go-http-client", "java/", "okhttp", "ruby", "php"]
BROWSER_MARKERS = ["mozilla", "chrome", "crios", "chromium", "safari", "firefox", "fxios", "edg/"]


def derive(ua: str, client_info_name: str = "") -> tuple[str, str, str]:
    """Return (audience, client_class, harness) from the raw User-Agent and MCP client name."""
    u = f"{ua or ''} {client_info_name or ''}".lower()
    if not u.strip():
        return ("other_automation", "bot", "Unknown")
    for key, label in AGENT_FOR_HUMAN:
        if key in u:
            return ("agent_for_human", "agent", label)
    if "mcp" in u or "modelcontextprotocol" in u:
        name = (client_info_name or "").strip()[:64] or "MCP Client"
        return ("agent_for_human", "agent", name)
    for key, label in INDEXER_AI_RAG:
        if key in u:
            return ("indexer_ai_rag", "bot", label)
    if any(k in u for k in INDEXER_TRAINING):
        return ("indexer_training", "bot", "Training")
    if any(k in u for k in INDEXER_SEARCH):
        return ("indexer_search", "bot", "Search")
    if any(k in u for k in BOT_MARKERS):
        return ("other_automation", "bot", "Bot")
    for k in CLI_MARKERS:
        if k in u:
            return ("other_automation", "cli", k)
    if any(k in u for k in BROWSER_MARKERS):
        return ("human", "browser", "Browser")
    return ("other_automation", "bot", "Unknown")


def parse_detail(raw) -> dict:
    if isinstance(raw, dict):
        return raw
    try:
        val = json.loads(raw or "{}")
        return val if isinstance(val, dict) else {}
    except Exception:
        return {}


def row_hits(row: dict) -> int:
    try:
        return max(0, int(round(float(row.get("_sample_interval", 1) or 0))))
    except Exception:
        return 0


def row_day(row: dict) -> str:
    ts = str(row.get("timestamp") or "")
    return ts[:10] if len(ts) >= 10 else ""


def build_rollup(rows: list[dict], site: str) -> list[dict]:
    """Aggregate raw AE rows into (day, site, audience, client_class, harness, path, format, country) rows."""
    counter: Counter = Counter()
    for row in rows:
        hits = row_hits(row)
        if hits <= 0:
            continue
        detail = parse_detail(row.get("blob19"))
        ua = str(row.get("blob12") or "")
        client_name = str(detail.get("client_name") or "")
        audience, client_class, harness = derive(ua, client_name)
        day = row_day(row) or detail.get("day") or ""
        key = (
            day,
            site,
            audience,
            client_class,
            harness,
            str(row.get("blob2") or ""),
            str(row.get("blob6") or "other"),
            str(row.get("blob14") or ""),
        )
        counter[key] += hits
    out = []
    for key, hits in counter.items():
        out.append({
            "day": key[0],
            "site": key[1],
            "audience": key[2],
            "client_class": key[3],
            "harness": key[4],
            "path": key[5],
            "format": key[6],
            "country": key[7],
            "hits": hits,
        })
    return out


def build_archive_jsonl_gz(rows: list[dict]) -> bytes:
    buf = io.BytesIO()
    with gzip.GzipFile(fileobj=buf, mode="wb", mtime=0) as gz:
        for row in rows:
            gz.write((json.dumps(row, separators=(",", ":"), sort_keys=True, default=str) + "\n").encode("utf-8"))
    return buf.getvalue()


# --- Cloudflare API helpers ---

def _request_json(url: str, token: str, payload: dict, method: str = "POST") -> dict:
    req = urllib.request.Request(
        url,
        data=json.dumps(payload).encode("utf-8"),
        headers={"Authorization": f"Bearer {token}", "Content-Type": "application/json"},
        method=method,
    )
    with urllib.request.urlopen(req, timeout=60) as r:
        return json.loads(r.read().decode("utf-8"))


def ae_query(account_id: str, token: str, sql: str) -> list[dict]:
    req = urllib.request.Request(
        f"https://api.cloudflare.com/client/v4/accounts/{account_id}/analytics_engine/sql",
        data=sql.encode("utf-8"),
        headers={"Authorization": f"Bearer {token}"},
        method="POST",
    )
    with urllib.request.urlopen(req, timeout=90) as r:
        return json.loads(r.read().decode("utf-8")).get("data", [])


def d1_query(account_id: str, token: str, database_id: str, sql: str, params: list | None = None) -> dict:
    return _request_json(
        f"https://api.cloudflare.com/client/v4/accounts/{account_id}/d1/database/{database_id}/query",
        token,
        {"sql": sql, "params": params or []},
    )


def _hmac(key: bytes, msg: str) -> bytes:
    return hmac.new(key, msg.encode("utf-8"), hashlib.sha256).digest()


def r2_put(account_id: str, access_key: str, secret_key: str, bucket: str, key: str, body: bytes) -> str:
    """PUT one object to R2 via the S3-compatible API using AWS Signature Version 4."""
    host = f"{account_id}.r2.cloudflarestorage.com"
    now = datetime.datetime.now(datetime.timezone.utc)
    amz_date = now.strftime("%Y%m%dT%H%M%SZ")
    datestamp = now.strftime("%Y%m%d")
    payload_hash = hashlib.sha256(body).hexdigest()
    canonical_uri = "/" + urllib.parse.quote(f"{bucket}/{key}", safe="/-_.~")
    canonical_headers = (
        f"host:{host}\n"
        f"x-amz-content-sha256:{payload_hash}\n"
        f"x-amz-date:{amz_date}\n"
    )
    signed_headers = "host;x-amz-content-sha256;x-amz-date"
    canonical_request = f"PUT\n{canonical_uri}\n\n{canonical_headers}\n{signed_headers}\n{payload_hash}"
    scope = f"{datestamp}/auto/s3/aws4_request"
    string_to_sign = (
        "AWS4-HMAC-SHA256\n"
        f"{amz_date}\n{scope}\n"
        + hashlib.sha256(canonical_request.encode("utf-8")).hexdigest()
    )
    k_date = _hmac(("AWS4" + secret_key).encode("utf-8"), datestamp)
    k_region = _hmac(k_date, "auto")
    k_service = _hmac(k_region, "s3")
    signing_key = _hmac(k_service, "aws4_request")
    signature = hmac.new(signing_key, string_to_sign.encode("utf-8"), hashlib.sha256).hexdigest()
    authorization = (
        f"AWS4-HMAC-SHA256 Credential={access_key}/{scope}, "
        f"SignedHeaders={signed_headers}, Signature={signature}"
    )
    req = urllib.request.Request(
        f"https://{host}{canonical_uri}",
        data=body,
        method="PUT",
        headers={
            "Host": host,
            "x-amz-content-sha256": payload_hash,
            "x-amz-date": amz_date,
            "Authorization": authorization,
            "Content-Type": "application/gzip",
        },
    )
    with urllib.request.urlopen(req, timeout=120) as r:
        return str(r.status)


def detect_site() -> tuple[str, str]:
    wrangler = ROOT / "wrangler.toml"
    if wrangler.exists():
        m = re.search(r'dataset\s*=\s*"([^"]+)"', wrangler.read_text())
        if m and m.group(1) in SITE_BY_DATASET:
            dataset = m.group(1)
            return dataset, SITE_BY_DATASET[dataset]
    for dataset, site in SITE_BY_DATASET.items():
        if ROOT.name == site:
            return dataset, site
    raise SystemExit(f"Cannot determine site/dataset from {ROOT}")


def raw_select_sql(dataset: str, start: str, end: str) -> str:
    blobs = ", ".join(f"blob{i}" for i in range(1, 21))
    doubles = ", ".join(f"double{i}" for i in range(1, 9))
    return (
        f"SELECT timestamp, index1, {blobs}, {doubles}, _sample_interval "
        f"FROM {dataset} "
        f"WHERE timestamp >= toDateTime('{start}') AND timestamp < toDateTime('{end}') "
        f"ORDER BY timestamp ASC LIMIT 500000"
    )


def write_d1_rollups(account_id: str, token: str, database_id: str, site: str, day: str, rows: list[dict]) -> int:
    d1_query(account_id, token, database_id, """
        CREATE TABLE IF NOT EXISTS telemetry_daily (
          day TEXT NOT NULL,
          site TEXT NOT NULL,
          audience TEXT NOT NULL,
          client_class TEXT NOT NULL,
          harness TEXT NOT NULL,
          path TEXT NOT NULL,
          format TEXT NOT NULL,
          country TEXT NOT NULL,
          hits INTEGER NOT NULL,
          updated_at TEXT NOT NULL,
          PRIMARY KEY (day, site, audience, client_class, harness, path, format, country)
        )
    """)
    d1_query(account_id, token, database_id, "DELETE FROM telemetry_daily WHERE day = ? AND site = ?", [day, site])
    now = datetime.datetime.now(datetime.timezone.utc).isoformat()
    written = 0
    batch: list[dict] = []
    for row in rows:
        batch.append(row)
        if len(batch) >= 50:
            written += _d1_insert(account_id, token, database_id, batch, now)
            batch = []
    if batch:
        written += _d1_insert(account_id, token, database_id, batch, now)
    return written


def _d1_insert(account_id: str, token: str, database_id: str, rows: list[dict], now: str) -> int:
    placeholders = ", ".join("(?, ?, ?, ?, ?, ?, ?, ?, ?, ?)" for _ in rows)
    params: list = []
    for r in rows:
        params.extend([
            r["day"], r["site"], r["audience"], r["client_class"], r["harness"],
            r["path"], r["format"], r["country"], int(r["hits"]), now,
        ])
    sql = (
        "INSERT INTO telemetry_daily "
        "(day, site, audience, client_class, harness, path, format, country, hits, updated_at) "
        f"VALUES {placeholders} "
        "ON CONFLICT(day, site, audience, client_class, harness, path, format, country) "
        "DO UPDATE SET hits = excluded.hits, updated_at = excluded.updated_at"
    )
    d1_query(account_id, token, database_id, sql, params)
    return len(rows)


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--date", help="UTC day to process (YYYY-MM-DD, default: yesterday)")
    args = ap.parse_args(argv)

    dataset, site = detect_site()
    day = args.date or (datetime.datetime.now(datetime.timezone.utc).date() - datetime.timedelta(days=1)).isoformat()
    day_start = datetime.datetime.strptime(day, "%Y-%m-%d").replace(tzinfo=datetime.timezone.utc)
    day_end = day_start + datetime.timedelta(days=1)
    start_s = day_start.strftime("%Y-%m-%d %H:%M:%S")
    end_s = day_end.strftime("%Y-%m-%d %H:%M:%S")

    account_id = os.getenv("CLOUDFLARE_ACCOUNT_ID", "").strip()
    token = os.getenv("CLOUDFLARE_API_TOKEN", "").strip()
    if not account_id or not token:
        print("Notice: CLOUDFLARE_ACCOUNT_ID / CLOUDFLARE_API_TOKEN not set; telemetry rollup is a no-op.")
        return 0

    rows = ae_query(account_id, token, raw_select_sql(dataset, start_s, end_s))
    print(f"telemetry-rollup: {site} {day} fetched {len(rows)} raw rows from {dataset}")

    # 1. Archive raw rows to R2 (one compressed object per site per day).
    r2_account = os.getenv("R2_ACCOUNT_ID", "").strip() or account_id
    r2_key = os.getenv("R2_ACCESS_KEY_ID", "").strip()
    r2_secret = os.getenv("R2_SECRET_ACCESS_KEY", "").strip()
    r2_bucket = os.getenv("R2_BUCKET", "").strip()
    if r2_key and r2_secret and r2_bucket:
        object_key = f"site={site}/date={day}/raw.jsonl.gz"
        body = build_archive_jsonl_gz(rows)
        status = r2_put(r2_account, r2_key, r2_secret, r2_bucket, object_key, body)
        print(f"telemetry-rollup: archived {len(rows)} raw rows -> r2://{r2_bucket}/{object_key} ({len(body)} bytes, HTTP {status})")
    else:
        print("Notice: R2 credentials not set; raw archive skipped.")

    # 2. Derived daily rollups to D1.
    d1_id = os.getenv("TELEMETRY_D1_DATABASE_ID", "").strip()
    if d1_id:
        rollups = build_rollup(rows, site)
        written = write_d1_rollups(account_id, token, d1_id, site, day, rollups)
        print(f"telemetry-rollup: wrote {written} rollup rows to D1 ({d1_id})")
    else:
        print("Notice: TELEMETRY_D1_DATABASE_ID not set; D1 rollup skipped.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
