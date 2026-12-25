# Telemetry Standard v1 — foundation

Canonical telemetry foundation for the five directory sites (`free-inference`, `free-sandboxes`, `free-dbs`, `free-traces`, `fdejobsboard`). This file lives in the foundation repo (`surendranb/telemetry-standard`, `docs/telemetry.md`) and is copied byte-identically into every site repo as `docs/telemetry.md`.

| Site id | Domain | Edge binding | Analytics Engine dataset |
|---|---|---|---|
| `free-inference` | freeinference.dev | `FI_EVENTS` | `freeinference_events` |
| `free-sandboxes` | freesandboxes.com | `FS_EVENTS` | `freesandboxes_events` |
| `free-dbs` | freedbs.dev | `FD_EVENTS` | `freedbs_events` |
| `free-traces` | freetraces.dev | `FT_EVENTS` | `freetraces_events` |
| `fdejobsboard` | fdejobsboard.com | `FDE_EVENTS` | `fdejobsboard_events` |

## 1. Principles

1. **One foundation, versioned.** One event envelope (`schema_version: 1`), one vocabulary, one classifier, one pipeline. Schemas live in `schema/envelope.schema.json`.
2. **Capture everything at the edge, drop nothing.** Every Pages Function writes raw request records (full URL + query string, full referer, raw UA, client IP, Cloudflare geo/ASN, headers, status, bytes, latency, MCP client info) through the vendored capture shim (`functions/_telemetry.js`, byte-identical in all five repos, sha256 `ba35f657…`).
3. **Derive, never discard.** The classifier is a pure function of raw fields and runs at derive time, so the entire history can be reclassified when rules improve.
4. **Bronze → Silver → Gold.** Bronze = raw captured records, kept in R2 with no expiry. Silver = normalized canonical envelopes with the classifier applied. Gold = rollups in D1. Every silver and gold artifact is recomputable from bronze.
5. **One pipeline, one place.** `pipeline/nightly.py` + `.github/workflows/telemetry-nightly.yml` in this repo is the only nightly job; it loops over all five sites. Site repos ship only the capture shim (+ vendored classifier copy for GA labels).

## 2. Canonical event envelope (`schema_version: 1`)

Every surface emits (or projects to) the same envelope: `schema/envelope.schema.json`.

| Field | Notes |
|---|---|
| `schema_version` | `1` |
| `event_id` | unique id (captured in `detail.event_id`, hex uuid) |
| `ts` | ISO-8601 UTC timestamp |
| `site`, `host` | site id and domain |
| `surface` | `web` \| `edge` \| `api` \| `mcp` \| `pipeline` |
| `event` | canonical event name (§3) |
| `actor` | `audience`, `client_class`, `client_family`, `harness`, `ua` (raw), `ip`, `asn`, `as_org`, `country`, `region`, `city`, `timezone`, `latitude`, `longitude` |
| `session_id` | deterministic anonymous session: `s_` + `sha256(ip + "\|" + ua + "\|" + UTC day)[:16]`; stable within a day, non-reversible |
| `page` | `route` (template, e.g. `/providers/:slug/`), `path` (full), `query` (full raw query string), `format` (`html`, `markdown`, `json`, `llms`, `skill`, `feed`, `api`, `mcp_card`, `guidance`, `other`) |
| `status` | HTTP status |
| `bytes` | response body bytes |
| `latency_ms` | handler duration |
| `referer` | full referer URL |
| `utm` | `source`, `medium`, `campaign`, `term`, `content` (parsed from the raw query string) |
| `mcp` | `server`, `rpc`, `tool`, `client_name`, `client_version`, `session_id`, `trace_id`, `span_id`, `args_json` (PII-scrubbed), `result_count`, `zero_result`, `is_error`, `error_type`, `tool_latency_ms` |
| `pipeline` | `run_id`, `stage`, `outcome`, `entry_point` |
| `detail` | any remaining site-specific fields |

**Canonical event names:** `page_view`, `data_fetch`, `apply_click`, `subscribe`, `mcp_initialize`, `mcp_tool_call`, `mcp_request`, `tool_call` (web), `outbound_click` (web), `pipeline_run`.

## 3. Vocabulary

- **Audience** (`actor.audience`): `human` | `assistant` (agent acting on behalf of a human, including MCP clients) | `indexer` | `internal` | `unknown` (fallback for unattributable CLI/script traffic).
- **Client class** (`actor.client_class`): `browser` | `agent` | `cli` | `bot`.
- **Client family** (`actor.client_family`): vendor/engine family (`openai`, `anthropic`, `google`, `exa`, `perplexity`, `mistral`, `xai`, `mcp`, `chrome`, `cli`, `internal`, `other`, …).
- **Harness** (`actor.harness`): specific product/agent label (`ChatGPT-User`, `Claude-User`, `ExaUser`, `Perplexity-User`, `MistralAI-User`, `DuckAssistBot`, `Claude Code`, `OpenCode`, `Codex CLI`, `MCP: <client_name>`, `GPTBot`, `ClaudeBot`, `OAI-SearchBot`, `PerplexityBot`, `ShapBot`, `ExaSearchBot`, `Googlebot`, `Bingbot`, `Browser`, `curl`, `python`, …) — this is what separates harness X from harness Y.

## 4. One classifier (`lib/classifier.py` + `lib/classifier.js`)

Single source of truth, mirrored 1:1 in Python and JS and verified against `fixtures/classifier_golden.json` (real UA strings: ChatGPT-User, Claude-User, ExaUser, Perplexity-User, MistralAI-User, DuckAssistBot, Claude Code, OpenCode, Codex CLI, GPTBot, ClaudeBot, Claude-SearchBot, OAI-SearchBot, PerplexityBot, ShapBot, ExaSearchBot, Googlebot, Bingbot, browsers, curl, python, internal engines). The JS copy is vendored into each site as `functions/_classifier.js` (byte-identical, sha256 `8d31302f…`) only so the capture shim can label GA4 server hits; classification for analytics always comes from the pipeline.

Evaluation order (pure function of `ua`, `client_name`, `ip`, `host`):

1. **internal** — UA markers (`freeinference-engine`, `freesandboxes-engine`, `freedbs-engine`, `freetraces-engine`, `fdejobsboard-engine`, `github-actions`, `gh-action`) or private/loopback IP.
2. **assistant** — explicit user-triggered fetchers and agent harnesses (`ChatGPT-User`, `Claude-User`, `Perplexity-User`, `ExaUser`, `DuckAssistBot`, `MistralAI-User`, `Meta-ExternalFetcher`, `Grok/xAI`, `Claude Code`, `OpenCode`, `Codex CLI`, `Cursor-GrokBot`, `Pi Agent`, `Hermes`, `FreeAPIScout`, `Muse-PersonalAgent`, `deepseek-harness`), then MCP (clientInfo name present, or `mcp` / `modelcontextprotocol` in UA).
3. **indexer** — AI search/RAG (`OAI-SearchBot`, `PerplexityBot`, `ExaSearchBot`, `KeenableBot`, `Claude-SearchBot`, `LinkupBot`, `ShapBot`, `YouBot`, `Amazonbot`, `BraveBot`, `DuckAssistBot`), training (`GPTBot`, `ClaudeBot`, `CCBot`, `Bytespider`, `Google-Extended`, `Reflectionbot`, `Meta-ExternalAgent`, `Diffbot`), traditional search (`Googlebot`, `GoogleOther`, `Bingbot`, `Applebot`, `YandexBot`, `DuckDuckBot`, `Baiduspider`, `PetalBot`, `Sogou`), then generic bot/headless/scanner markers.
4. **assistant** — generic assistant tokens (`chatgpt`, `openai`, `claude`, `anthropic`, `gemini`, `cursor`, `codex`, `copilot`, `langchain`, `llamaindex`, …).
5. **unknown / cli** — scripted HTTP clients (`curl`, `wget`, `python`, `httpx`, `node-fetch`, `undici`, `axios`, `go-http-client`, …).
6. **human / browser** — browser UA tokens; **unknown/bot** for anything unmatched.

Humans are counted authoritatively from Cloudflare RUM (`rumPageloadEventsAdaptiveGroups`, JS-running browsers); AE `human` rows are a cross-check, never the human total.

## 5. Capture shim (`functions/_telemetry.js`, bronze)

Vendored byte-identically in all five site repos; all Pages Functions (`[[path]].js`, `mcp.js`, `api/subscribe.js`) call `emitRequestEvent(context, { site, binding, event, surface, fileType, detail, res, latencyMs })`. It writes one Analytics Engine point per non-static request: 20 blobs + 8 doubles + 1 index (`index1 = event`).

Blobs: `0 event, 1 surface, 2 path, 3 query, 4 url, 5 method, 6 file_type, 7 content_type, 8 accept, 9 accept_language, 10 sec_fetch, 11 referer, 12 user_agent, 13 ip, 14 country, 15 region, 16 city, 17 timezone, 18 asn_org, 19 detail` (detail JSON always carries `schema_version`, `event_id`, `ts`, `site`, `cf_ray`, plus MCP/apply-specific fields).

Doubles: `1 status, 2 content_length, 3 latency_ms, 4 asn, 5 latitude, 6 longitude, 7 client_tcp_rtt, 8 conditional`.

**Raw JSON blob (`detail.raw`)** — in addition to the indexed columns, every record carries one raw JSON object with everything the runtime can see, bounded to AE's 16 KB point budget:

- `cf` — the entire `request.cf` object as JSON (`colo`, `httpProtocol`, `tlsVersion`, `tlsCipher`, `tlsClientAuth`, `clientAcceptEncoding`, `clientTcpRtt`, `clientQuicRtt`, `regionCode`, `postalCode`, `metroCode`, `continent`, `isEUCountry`, `verifiedBotCategory`, `botManagement` incl. `score`, `verifiedBot`, `signedAgent`, `staticResource`, `ja3Hash`, `ja4`, `detectionIds`, plus any future field Cloudflare adds) — captured wholesale, not hand-picked.
- `headers` — every request header verbatim (`sec-ch-ua*`, `sec-gpc`, `dnt`, `priority`, `cache-control`, `pragma`, `if-none-match`, `if-modified-since`, `range`, `x-requested-with`, `cf-ray`, `cf-visitor`, `x-forwarded-for`, `cf-connecting-ip`, `mcp-protocol-version`, `mcp-session-id`, …). `cookie` is recorded as `[present]` with cookie names in `x-cookie-names` (values never logged); `authorization`/`proxy-authorization` are recorded as `[present]` only.
- `response` — status, all response headers (cache-control, location, vary, cf-cache-status, content-type, …), `bytes`, `latency_ms`.
- `cf_ray` — CF-RAY is also written at the top of `detail` as the join key across layers.
- If the raw JSON would exceed the budget, only the largest header values are progressively truncated (structure retained; falls back to `{truncated, preview}` only in the extreme).

The shim never throws: missing or failing bindings are a no-op; responses are never altered. 404s are captured. Browser `web` events use GA4 via `window.siteTrack` (`tool_call`, `outbound_click`, `subscribe`, `apply_click`); server-side GA4 payload keeps its original fields (`uip`, full `dl`, full `dr`) with canonical `en` names. No third-party analytics accounts.

## 6. Pipeline (`pipeline/nightly.py` — the only nightly job)

Runs daily from `.github/workflows/telemetry-nightly.yml` for the previous UTC day, looping over all five sites:

1. **Bronze** — query each site's Analytics Engine dataset (`timestamp, index1, blob1…blob20, double1…double8, _sample_interval`) and write the exact rows to R2: `bronze/site=<site>/date=YYYY-MM-DD/raw.jsonl.gz`. No expiry.
2. **Silver** — project bronze rows into canonical envelopes (`lib/envelope.py`) with the classifier applied at derive time; write to R2: `silver/site=<site>/date=YYYY-MM-DD/events.jsonl.gz`.
3. **Gold** — aggregate silver envelopes into D1 `telemetry_gold_daily` (`day × site × event × audience × client_class × client_family × harness × route × format × country`).

Missing credentials turn the relevant step into a notice + no-op. Replaying any day over bronze reproduces silver and gold with whatever classifier is current.

Required GitHub secrets (on `surendranb/telemetry-standard`): `CLOUDFLARE_ACCOUNT_ID`, `CLOUDFLARE_API_TOKEN` (AE SQL read + D1 edit), `TELEMETRY_D1_DATABASE_ID`, `R2_ACCOUNT_ID`, `R2_ACCESS_KEY_ID`, `R2_SECRET_ACCESS_KEY`, `R2_BUCKET`.

## 7. Conformance

- `tests/test_classifier_golden.py` — Python and JS classifiers must match every fixture and expectation.
- `tests/test_envelope_roundtrip.py` — one raw request → envelope validates against `schema/envelope.schema.json` → silver JSONL → gold row; deterministic session; byte-identical bronze replay.
- Each site repo's `tests/test_telemetry_contract.py` — shim file hash, raw-field capture (query/url/referer/UA/IP/geo), 20/8 layout, missing/failing binding safety, pipeline OTLP standardization.

## 8. Cost / quota posture

Quotas and storage cost are not a design constraint — buy capacity if needed. For reference: the free plan covers ~100k AE writes/day, 10k read queries/day, 3-month AE retention (raw history lives in R2 indefinitely), R2 free tier 10 GB, D1 free tier 5 GB. Flag a Workers Paid upgrade ($5/mo: AE 10M writes/month, 1M reads/month, Workers Logs/Logpush) separately when AE writes consistently approach the free cap or log-level export is wanted.
