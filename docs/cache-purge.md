# Cloudflare cache purge

freeinference.dev has a Cloudflare Cache Rule (`Caching > Cache Rules`) with an Edge TTL
of 1 day so bot crawls are served from cache instead of invoking the Pages
Function on every request. Because of that TTL, every deploy must invalidate
the zone cache or the new build could be served stale for up to a day.

The nightly workflow (.github/workflows/nightly-probe.yml) runs
`scripts/purge_cache.py` right after the deploy. The script calls
`POST https://api.cloudflare.com/client/v4/zones/{zone_id}/purge_cache` with
`{"purge_everything": true}` and never fails the run: a missing token, or an API
error such as 401/403 when the token lacks the Cache Purge permission, prints a
`::warning::` line and exits 0.

## Token

Create a Cloudflare API token with **Zone > Cache Purge** permission for freeinference.dev
and store it as the `CLOUDFLARE_CACHE_PURGE_TOKEN` GitHub Actions secret:

```bash
gh secret set CLOUDFLARE_CACHE_PURGE_TOKEN -R surendranb/free-inference
```

If `CLOUDFLARE_CACHE_PURGE_TOKEN` is empty the script falls back to
`CLOUDFLARE_API_TOKEN`, which may not carry the Cache Purge permission.

## Zone

Zone id `36300227b87c863fe6fb6757dce21452` is built into `scripts/purge_cache.py` as the default, so
the token only needs Zone > Cache Purge (no Zone:Read). Override it with
`--zone-id` or the `CLOUDFLARE_ZONE_ID` repository variable; if no id is set
the script falls back to `GET /zones?name=freeinference.dev` with the same token.

## Manual run

```bash
CLOUDFLARE_CACHE_PURGE_TOKEN=... python3 scripts/purge_cache.py --domain freeinference.dev --zone-id 36300227b87c863fe6fb6757dce21452
```

## Deploy credential note

This repo deploys through the Cloudflare Pages git integration: the nightly
workflow pushes to `main` and triggers the Pages rebuild with the
`CLOUDFLARE_DEPLOY_HOOK` secret. There is no `CLOUDFLARE_API_TOKEN` secret, so
the purge needs its own `CLOUDFLARE_CACHE_PURGE_TOKEN` secret (the workflow
step pauses briefly after the deploy hook before purging, because the Pages
build runs asynchronously).
