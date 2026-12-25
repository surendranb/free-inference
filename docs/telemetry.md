# Telemetry Standard v1 — raw edge capture, three-audience view

One instrumentation contract shared by all five directory sites. This file is **identical in every repo** (`docs/telemetry.md`); do not edit it in one repo without porting the exact same change to the other four.

| Site id | Domain | Edge binding | Analytics Engine dataset |
|---|---|---|---|
| `free-inference` | freeinference.dev | `FI_EVENTS` | `freeinference_events` |
| `free-sandboxes` | freesandboxes.com | `FS_EVENTS` | `freesandboxes_events` |
| `free-dbs` | freedbs.dev | `FD_EVENTS` | `freedbs_events` |
| `free-traces` | freetraces.dev | `FT_EVENTS` | `freetraces_events` |
| `fdejobsboard` | fdejobsboard.com | `FDE_EVENTS` | `fdejobsboard_events` |

**Core principle (owner directive):** capture everything useful at the Cloudflare worker level, then decide storage and use. Nothing is dropped at capture — raw URL (including query string), raw referer, raw User-Agent, client IP, and all Cloudflare geo/ASN fields are stored on every request. Classification, audience separation, spoof detection and geo derivation happen downstream from those raw fields. Never remove or stop collecting a field without the owner's explicit approval.

## 1. One shared edge logger

All five repos vendor the **same byte-identical module** at `functions/_telemetry.js` (sha256 `19bad106…`) and call `emitRequestEvent(context, {...})` from their Pages Functions (`functions/[[path]].js`, `functions/mcp.js`, `functions/api/subscribe.js`). That module writes one Analytics Engine point per non-static request.

- Non-blocking and failure-proof: `emitRequestEvent` wraps everything in `try/catch`; a missing or broken binding returns the built point and never throws or alters the response.
- Surfaces: `edge` (HTML pages, `/apply/*` redirects), `api` (`/v1/*`, `.md` twins, `llms.txt`, JSON feeds, `skill.md`, `/api/subscribe`), `mcp` (`POST /mcp`), `pipeline` (nightly OTLP spans).

## 2. Canonical event names (index)

Every request gets exactly one canonical `event` value:

| Event | When |
|---|---|
| `page_view` | An HTML document is requested (all client types, including non-2xx — filter by `double1` status downstream) |
| `data_fetch` | A machine-readable resource or API is requested (markdown twin, `llms.txt`, `skill.md`, JSON feed/data, `/v1/*`, `/api/*`, guidance) |
| `apply_click` | `fdejobsboard` `/apply/<slug>` redirect to an ATS |
| `subscribe` | Newsletter subscription succeeds (`POST /api/subscribe`) |
| `mcp_initialize` | MCP `initialize` request handled |
| `mcp_tool_call` | MCP `tools/call` request handled |
| `mcp_request` | Any other `/mcp` request (tools/list, ping, preflight, rejected, unparsed) |
| `tool_call` | Browser (`web` surface, GA4): WebMCP tool invoked or MCP install snippet copied |
| `outbound_click` | Browser (`web` surface, GA4): external provider/company link clicked |
| `pipeline_run` | Nightly/refresh Python pipeline span (`core/telemetry.py`) |

## 3. Raw Analytics Engine record — 20 blobs, 8 doubles, 1 index

Identical layout in every dataset. Do not add, remove, or reorder fields without bumping the standard in all five repos.

`indexes`: `[event]`

`blobs`:

| # | Field | Contents |
|---|---|---|
| 0 | `event` | Canonical event name (above) |
| 1 | `surface` | `edge` \| `api` \| `mcp` |
| 2 | `path` | URL pathname |
| 3 | `query` | Full raw query string (without `?`) |
| 4 | `url` | Full URL including query string |
| 5 | `method` | HTTP method |
| 6 | `file_type` | Negotiated response type: `html`, `markdown`, `json`, `llms`, `skill`, `feed`, `api`, `mcp_card`, `guidance`, `other` |
| 7 | `content_type` | Response `content-type` |
| 8 | `accept` | Request `Accept` header |
| 9 | `accept_language` | Request `Accept-Language` header |
| 10 | `sec_fetch` | `mode=…;dest=…;purpose=…` |
| 11 | `referer` | Full raw Referer URL |
| 12 | `user_agent` | Raw User-Agent |
| 13 | `ip` | Client IP (`cf-connecting-ip`) |
| 14 | `country` | `cf.country` / `cf-ipcountry` |
| 15 | `region` | `cf.region` |
| 16 | `city` | `cf.city` |
| 17 | `timezone` | `cf.timezone` |
| 18 | `asn_org` | `cf.asOrganization` |
| 19 | `detail` | JSON string, always `{"site": "<site id>", …}`; MCP requests add `rpc`, `tool`, `client_name`, `client_version`, `session_id`, `trace_id`, `span_id`, `args_json` (PII-scrubbed), `result_count`, `zero_result`, `is_error`, `error_type`, `tool_latency_ms`; apply redirects add `job_slug`, `company`, `ats_host`, `target_host`, `target_url`; negotiated twins add `negotiated` |

`doubles`:

| # | Field | Contents |
|---|---|---|
| 0 (SQL `double1`) | `status` | HTTP status code |
| 1 (`double2`) | `content_length` | Response body bytes |
| 2 (`double3`) | `latency_ms` | Handler duration |
| 3 (`double4`) | `asn` | `cf.asn` |
| 4 (`double5`) | `latitude` | `cf.latitude` |
| 5 (`double6`) | `longitude` | `cf.longitude` |
| 6 (`double7`) | `client_tcp_rtt` | `cf.clientTcpRtt` |
| 7 (`double8`) | `conditional` | `1` when `If-None-Match` was sent |

Limits respected: 20 blobs (max 20), 8 doubles (max 20), 1 index, blob payload capped per field and below the 16 KB point limit.

## 4. Three audiences (derive downstream, never discard raw)

Always measure these **three audiences separately** (frame from `surendranb/four-sites-handoff` → README "How to Measure Traffic"):

1. **Humans** → Cloudflare **RUM** (`rumPageloadEventsAdaptiveGroups`): JS-executing browsers only. Do not treat raw `browser` UA rows in Analytics Engine as human traffic — datacenter scrapers and VPN bots spoof `Mozilla/5.0`.
2. **Agents acting on behalf of humans** → Analytics Engine rows whose UA/`detail.client_name` matches on-demand user-triggered fetchers (`ChatGPT-User`, `Claude-User`, `Perplexity-User`, `ExaUser`, `DuckAssistBot`, `MistralAI-User`, `Grok/xAI`, `Meta-ExternalFetcher`) and coding/agent harnesses (`Claude Code`, `OpenCode`, `Codex CLI`, `Cursor-GrokBot`, `Pi Agent`, `Hermes`, `FreeAPIScout`, `Muse-PersonalAgent`, `deepseek-harness`) plus **MCP clients**.
3. **Indexers (supply pipeline)** → Analytics Engine rows for AI search/RAG (`ShapBot`, `ExaSearchBot`, `OAI-SearchBot`, `KeenableBot`, `PerplexityBot`, `Amazonbot`, `LinkupBot`, `BraveBot`, `Claude-SearchBot`), traditional search (`Googlebot`, `Bingbot`, `Applebot`, `DuckDuckBot`, `YandexBot`, `Baiduspider`, `Sogou`), and training (`GPTBot`, `ClaudeBot`, `Reflectionbot`, `CCBot`, `Bytespider`, `Meta-ExternalAgent`).

### Client class and harness derivation

The raw record keeps the UA (blob 12) and MCP client info (blob 19), so derivation is repeatable:

- `audience` — `human` (browser UA; cross-check with RUM), `agent_for_human`, `indexer_ai_rag`, `indexer_search`, `indexer_training`, `other_automation`.
- `client_class` — `browser` | `agent` | `cli` | `bot`.
- `harness` — the specific label (`ChatGPT-User`, `Claude-User`, `ExaUser`, `MCP: <client_name>`, `OpenCode`, `GPTBot`, …).

Precedence (mirrored in `deriveClient()` in `functions/_telemetry.js` and in the rollup job):

1. `agent_for_human` matches first (so `Claude-User` and `ChatGPT-User` win over generic browser/agent tokens); then MCP (`detail.client_name` / `mcp` UA token).
2. `indexer_ai_rag` → `indexer_training` → `indexer_search`.
3. Other bot/headless/scanner markers → `other_automation` / `bot`.
4. CLI/script HTTP clients → `other_automation` / `cli`.
5. Browser UA tokens → `human` / `browser`.
6. Everything else → `other_automation` / `bot`.

The edge logger does not classify; derivation happens in the nightly job and in ad-hoc SQL. To tell harness X from harness Y, group raw rows by UA / `detail.client_name` / `detail.client_version` and compare pages, formats (`.md`, `.json`, `llms.txt`, API), depth, sequence and repeat cadence.

## 5. Storage

### 5.1 Analytics Engine (raw, 3-month retention — fixed)

Every dataset holds the raw per-request points described above. Free plan: 100k writes/day, 10k read queries/day, 3-month retention. Analytics Engine deletes data after 3 months, so the nightly job archives raw rows and builds rollups before they age out.

### 5.2 Nightly job — raw archive to R2 + rollups to D1

`scripts/telemetry_rollup.py` (identical in all five repos) runs daily from `.github/workflows/telemetry-rollup.yml` for the previous UTC day:

1. Queries the repo's Analytics Engine dataset for the day (`SELECT timestamp, blob1…blob20, double1…double8`).
2. **R2 archive (raw history):** writes the raw rows as gzip-compressed JSONL to `telemetry-raw/site=<site>/date=YYYY-MM-DD/raw.jsonl.gz` — one object per site per day (R2 free tier 10 GB; queryable later via R2 SQL or DuckDB). Skipped only when R2 credentials are absent.
3. **D1 rollups (long-term aggregates):** derives `audience`, `client_class` and `harness` from the raw UA/`detail` and upserts one row per
   `day × site × audience × client_class × harness × path × format × country` into Cloudflare D1 (`telemetry_daily`). Free tier 5 GB.

The job is read-only against Analytics Engine and never touches live site behaviour. Missing credentials make the relevant step a no-op with a notice (the workflow exits 0) — nothing else breaks.

Required GitHub Actions secrets (per repo): `CLOUDFLARE_ACCOUNT_ID`, `CLOUDFLARE_API_TOKEN` (Analytics Engine SQL read + D1 edit), `TELEMETRY_D1_DATABASE_ID`, and for the R2 archive step `R2_ACCOUNT_ID`, `R2_ACCESS_KEY_ID`, `R2_SECRET_ACCESS_KEY`, `R2_BUCKET`. One-time setup: `wrangler d1 create telemetry-rollups` and an R2 bucket `telemetry-raw` with an S3-API token.

### 5.3 D1 schema

```sql
CREATE TABLE IF NOT EXISTS telemetry_daily (
  day TEXT NOT NULL,            -- YYYY-MM-DD (UTC)
  site TEXT NOT NULL,
  audience TEXT NOT NULL,       -- human | agent_for_human | indexer_ai_rag | indexer_search | indexer_training | other_automation
  client_class TEXT NOT NULL,   -- browser | agent | cli | bot
  harness TEXT NOT NULL,
  path TEXT NOT NULL,
  format TEXT NOT NULL,         -- file_type
  country TEXT NOT NULL,
  hits INTEGER NOT NULL,
  updated_at TEXT NOT NULL,
  PRIMARY KEY (day, site, audience, client_class, harness, path, format, country)
);
```

## 6. Browser events (`web` surface — GA4 gtag, no third-party accounts)

Generated pages render `window.siteTrack(event, props)` which forwards to existing GA4 `gtag` only (Clarity and GA4 snippets stay as-is; no account-based third-party sink):

- `static/app.js` WebMCP tools call `siteTrack("tool_call", { tool_name })` (was `webmcp_tool_call`).
- Delegated click listener emits `outbound_click` with `target_host`, `page_path` for external `a[href]`.
- Newsletter form emits `subscribe` with `{ status: "success" }` after API confirmation.
- `fdejobsboard` role pages emit `apply_click` with `job_slug`, `company`, `ats_host`, `target_host`; MCP install copy emits `tool_call` with `tool_name: "mcp_copy_install"`.

Server-side GA4 hits keep their original payload shape (including `uip`, full `dl`, full `dr`) and use the canonical event names in `en` (`page_view`, `data_fetch`, `apply_click`, `mcp_initialize`, `mcp_tool_call`).

## 7. Pipeline events (OTLP)

`core/telemetry.py` is the only pipeline tracer. Every span carries run context from `start_trace` plus resource attributes: `service.name` (`<site>-engine`), `site` (site id above), `telemetry.standard` (`v1`), and span attribute `event=pipeline_run`. Flush failures return an error dict/bool and never raise.

## 8. Privacy and retention posture

- Capture is intentionally complete (owner decision): full URL + query string, full referer, raw UA, client IP, Cloudflare geo/ASN fields. This is what lets us infer geo and drop IPs later.
- Raw points live only inside the owner's Cloudflare account (Analytics Engine for 3 months, then the R2 archive).
- Rollups in D1 contain no IP, no raw URL query, no referer, no UA — only derived dimensions.
- MCP tool arguments are PII-scrubbed (`[email]`, `[phone]`) before being stored in `detail.args_json`.
- No secrets are ever logged; `core/telemetry.py` redacts api_key/auth/secret/password/bearer/token keywords, `?key=` values, bearer tokens, and database connection strings.

## 9. Answering the questions (SQL on the raw dataset)

| Question | Query shape |
|---|---|
| Humans vs agents vs indexers | `SELECT blob0 AS event, blob12 AS user_agent, SUM(_sample_interval) FROM <dataset> GROUP BY event, user_agent` → classify in the rollup job; human total = Cloudflare RUM |
| Harness X vs harness Y | `SELECT blob12 AS user_agent, blob6 AS format, blob2 AS path, SUM(_sample_interval) FROM <dataset> WHERE blob0='data_fetch' GROUP BY user_agent, format, path` |
| Page popularity | `SELECT blob2 AS path, COUNT(*) FROM <dataset> WHERE blob0='page_view' AND double1 < 400 GROUP BY path ORDER BY 2 DESC` |
| Tool / API / MCP usage | `blob0 IN ('mcp_tool_call','tool_call')`; APIs = `blob0='data_fetch' AND blob6='api'`; MCP detail in `blob19` |
| Outbound / provider clicks | `blob0='outbound_click'` (GA4 `web` surface) |
| Apply clicks | `blob0='apply_click'`, slug/company in `blob19` JSON |
| Data fetches | `blob0='data_fetch'` grouped by `blob6` (format) and `blob2` (path) |
| Newsletter conversions | `blob0='subscribe'` |
| Pipeline runs | OTLP spans with resource `event=pipeline_run`, or `core/telemetry.py` run logs |

## 10. Vendor / cost posture

**Stay entirely inside Cloudflare — no third-party analytics accounts.** Analytics Engine is the raw store, R2 the raw archive, D1 the rollup store, Cloudflare RUM the human baseline.

Capture capability is identical on the Workers Free and Workers Paid plans. Stay on the **free plan** while AE writes stay under ~100k/day (~3M/month), R2 usage under 10 GB, and D1 under 5 GB. Recommend the **$5 Workers Paid plan** only when AE writes approach the free cap, read queries approach 10k/day, or Workers Logs/Logpush are wanted (Paid lifts AE to 10M writes/month and 1M reads/month and adds Workers Logs).
