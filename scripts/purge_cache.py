#!/usr/bin/env python3
"""Purge the Cloudflare cache for freeinference.dev after a deploy.

The zone has a Cache Rule with a 1-day Edge TTL, so a fresh deploy would be
served stale for up to a day unless the zone cache is invalidated. The nightly
workflow runs this after the deploy; run it by hand with:

    CLOUDFLARE_CACHE_PURGE_TOKEN=... python3 scripts/purge_cache.py

Token: CLOUDFLARE_CACHE_PURGE_TOKEN, falling back to CLOUDFLARE_API_TOKEN.
Zone:  --zone-id, else $CLOUDFLARE_ZONE_ID, else the default below, else looked
       up from --domain via GET /zones?name=<domain>.
The script never fails the caller: a missing token or API error prints a
warning and exits 0.
"""

from __future__ import annotations

import argparse
import json
import os
import sys
import urllib.error
import urllib.parse
import urllib.request

API_BASE = "https://api.cloudflare.com/client/v4"
DEFAULT_DOMAIN = "freeinference.dev"
DEFAULT_ZONE_ID = "36300227b87c863fe6fb6757dce21452"


def warn(message: str) -> None:
    print(f"::warning::{message}")


def api_request(url: str, token: str, payload: dict | None = None) -> dict:
    data = json.dumps(payload).encode() if payload is not None else None
    req = urllib.request.Request(
        url,
        data=data,
        method="POST" if data is not None else "GET",
        headers={
            "Authorization": f"Bearer {token}",
            "Content-Type": "application/json",
        },
    )
    try:
        with urllib.request.urlopen(req, timeout=30) as resp:
            return json.loads(resp.read().decode() or "{}")
    except urllib.error.HTTPError as exc:
        body = exc.read().decode(errors="replace")
        try:
            return json.loads(body)
        except ValueError:
            return {"success": False, "errors": [{"message": f"HTTP {exc.code}: {body[:300]}"}]}
    except Exception as exc:  # network errors, timeouts, bad JSON
        return {"success": False, "errors": [{"message": str(exc)}]}


def resolve_zone_id(domain: str, token: str) -> str | None:
    url = f"{API_BASE}/zones?name={urllib.parse.quote(domain)}"
    result = api_request(url, token)
    zones = result.get("result") or []
    if result.get("success") and zones and zones[0].get("id"):
        return str(zones[0]["id"])
    warn(f"Cloudflare cache purge: could not resolve zone id for {domain}: {json.dumps(result)[:400]}")
    return None


def main() -> int:
    parser = argparse.ArgumentParser(description="Purge the Cloudflare zone cache.")
    parser.add_argument("--domain", default=DEFAULT_DOMAIN, help="Zone domain name.")
    parser.add_argument(
        "--zone-id",
        default=os.environ.get("CLOUDFLARE_ZONE_ID") or DEFAULT_ZONE_ID,
        help="Cloudflare zone id (defaults to $CLOUDFLARE_ZONE_ID or the built-in default).",
    )
    parser.add_argument("--token", default=None, help="API token (defaults to environment).")
    args = parser.parse_args()

    token = (args.token or os.environ.get("CLOUDFLARE_CACHE_PURGE_TOKEN") or "").strip()
    if not token:
        token = (os.environ.get("CLOUDFLARE_API_TOKEN") or "").strip()
    if not token:
        warn("Cloudflare cache purge skipped: CLOUDFLARE_CACHE_PURGE_TOKEN (or CLOUDFLARE_API_TOKEN) is not set.")
        return 0

    zone_id = (args.zone_id or "").strip() or resolve_zone_id(args.domain, token)
    if not zone_id:
        return 0

    result = api_request(
        f"{API_BASE}/zones/{zone_id}/purge_cache",
        token,
        {"purge_everything": True},
    )
    if result.get("success"):
        print(f"Cloudflare cache purged for {args.domain} (zone {zone_id}): {json.dumps(result)}")
    else:
        warn(
            f"Cloudflare cache purge failed for {args.domain} (zone {zone_id}); continuing. "
            f"Response: {json.dumps(result)[:500]}"
        )
    return 0


if __name__ == "__main__":
    sys.exit(main())
