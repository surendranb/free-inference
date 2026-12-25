# Telemetry Standard v1

One instrumentation contract shared by all five directory sites. This file is **identical in every repo** (`docs/telemetry.md`); do not edit it in one repo without porting the exact same change to the other four.

| Site id | Domain | Edge binding | Analytics Engine dataset | Start of file |
|---|---|---|---|---|
| `free-inference` | freeinference.dev | `FI_EVENTS` | `freeinference_events` | `functions/[[path]].js` |
| `free-sandboxes` | freesandboxes.com | `FS_EVENTS` | `freesandboxes_events` | `functions/[[path]].js` |
| `free-dbs` | freedbs.dev | `FD_EVENTS` | `freedbs_events` | `functions/[[path]].js` |
| `free-traces` | freetraces.dev | `FT_EVENTS` | `freetraces_events` | `functions/[[path]].js` |
| `fdejobsboard` | fdejobsboard.com | `FDE_EVENTS` | `fdejobsboard_events` | `functions/[[path]].js`, `functions/mcp.js` |

Every event carries the same `site` value on product-analytics sinks so cross-site queries are `GROUP BY site`.

## 1. Surfaces

| Surface | Where it is emitted | Transport |
|---|---|---|
| `web` | Browser JS on generated pages (`window.siteTrack`) | GA4 gtag + PostHog client (when configured) |
| `edge` | Pages Function for HTML page requests and `/apply/*` redirects | Analytics Engine + PostHog server capture |
| `api` | Pages Function for programmatic data (`/v1/*`, `.md` twins, `llms.txt`, JSON, feeds, `skill.md`, `/api/subscribe`) | Analytics Engine + PostHog server capture |
| `mcp` | Remote MCP server (`fdejobsboard` `POST /mcp`) | Analytics Engine + PostHog server capture + GA4 |
| `pipeline` | Nightly/refresh Python pipelines (`core/telemetry.py` OTLP spans) | OTLP (Arize / local Phoenix) |

## 2. Canonical events

Only these event names are allowed. Everything else is a property.

| Event | Surfaces | When it fires | Required properties |
|---|---|---|---|
| `page_view` | `web`, `edge` | An HTML document is delivered successfully (`edge`, HTTP < 400) or a browser page loads (`web`) | `path` |
| `data_fetch` | `api` | A machine-readable resource is served: `/v1/*` API, markdown twin, `llms.txt`, `llms-full.txt`, `skill.md`, JSON feed/data, MCP card, feed XML | `path`, `file_type` |
| `tool_call` | `web` | A WebMCP browser tool is invoked, or an MCP install snippet is copied | `tool_name` |
| `outbound_click` | `web` | A visitor clicks any external provider / company link (host differs from site host) | `target_host`, `page_path` |
| `apply_click` | `web`, `edge` | `fdejobsboard`: the Apply CTA is clicked (`web`) or `/apply/<slug>` redirects to the ATS (`edge`) | `job_slug` |
| `subscribe` | `web`, `api` | Newsletter subscription succeeds (`api` = authoritative conversion; `web` = form-side confirmation) | `status` (`success`) |
| `mcp_initialize` | `mcp` | MCP `initialize` request is handled successfully | `client_family` |
| `mcp_tool_call` | `mcp` | MCP `tools/call` request is handled | `tool_name`, `result_count`, `is_error`, `latency_ms` |
| `pipeline_run` | `pipeline` | A nightly/refresh pipeline run executes (OTLP span context + resource) | `run_id`, `entry_point` |

Notes:
- `webmcp_tool_call` is renamed to `tool_call` (`surface: web`).
- `agent_asset_hit` and `apply_redirect` are renamed to `data_fetch` / `page_view` / `apply_click` according to the table.
- `$mcp_tool_call` and `mcp_copy_install` are renamed to `mcp_tool_call` and `tool_call`.
- Human vs agent traffic is answered by `client_class`: browser page loads come from `surface: web` `page_view`, agent/CLI/bot page reads from `surface: edge` `page_view` with `client_class != browser`.

## 3. Client classification

Exactly four `client_class` values: `browser`, `agent`, `cli`, `bot`.

Evaluation order (first match wins):

1. **`bot`** — crawler, search, scanner, monitor, or headless marker: `/bot|crawl|spider|slurp|headless|scrape|monitor|checker|scanner|shodan|censys|facebookexternalhit|discordbot|slackbot|preview|archiver|fetcher/i`. This intentionally captures `gptbot`, `claudebot`, `claude-searchbot`, `perplexitybot`, `oai-searchbot`, `googlebot`, `bingbot`, `bytespider`, `ccbot`.
2. **`agent`** — LLM assistant or agent harness marker: `claude|anthropic` → `claude`; `chatgpt|openai|gpt-` → `openai`; `perplexity` → `perplexity`; `gemini|antigravity|google-extended` → `gemini`; `cursor` → `cursor`; `cline|roo-code` → `cline`; `windsurf` → `windsurf`; `opencode` → `opencode`; `codex` → `codex`; `copilot` → `copilot`; `langchain` → `langchain`; `llamaindex` → `llamaindex`; `mcp|modelcontextprotocol` → `mcp`; other → `agent-other`.
3. **`cli`** — command-line/script HTTP client: `curl` → `curl`; `wget` → `wget`; `httpie|http/` → `httpie`; `python|requests|httpx|urllib|aiohttp` → `python`; `node|undici|axios|bun|deno` → `node`; `go-http-client` → `go`; `java/|okhttp` → `java`; `ruby|php` → `other-cli`.
4. **`browser`** — rendering browser: `edg/` → `edge`; `chrome|crios|chromium` → `chrome`; `firefox|fxios` → `firefox`; `safari` → `safari`; other → `browser-other`.
5. **`bot`** — anything else, including empty/missing UA (`client_family: other-bot`).

`client_family` is the low-cardinality value named above (or `googlebot` / `bingbot` / `crawler` / `scanner` / `other-bot` for bots). MCP `clientInfo.name` may refine `client_family` for `surface: mcp`.

No other client classes are permitted. Do not invent `script`, `crawler`, `assistant`, `agent_or_script`, `agent_harness`, `unclassified`, `other`, or vendor-named classes.

## 4. Allowed properties

| Property | Type | Notes |
|---|---|---|
| `site` | string | One of the five site ids. Always set by the sink. |
| `surface` | enum | `web`, `edge`, `api`, `mcp`, `pipeline`. |
| `event` | enum | Canonical event name from §2. |
| `path` | string | Pathname only. Never a query string. Max 512 chars. |
| `method` | string | HTTP method (`GET`, `POST`, …). |
| `file_type` | enum | `html`, `markdown`, `json`, `llms`, `skill`, `feed`, `api`, `mcp_card`, `guidance`, `other`. |
| `client_class` | enum | `browser`, `agent`, `cli`, `bot`. |
| `client_family` | string | Low-cardinality family from §3. |
| `status` | int | HTTP status code. |
| `content_length` | int | Response bytes, `0` when unknown. |
| `latency_ms` | int | Handler duration, `0` when not measured. |
| `referer_host` | string | Hostname only, never the full URL or its query. |
| `country` | string | Two-letter country code (`cf.country`). |
| `asn_org` | string | Network organization (`cf.asOrganization`). |
| `asn` | int | AS number. |
| `utm_source` | string | The only query parameter ever captured, allowlisted by name, truncated to 64 chars. |
| `tool_name` | string | Tool name for `tool_call` / `mcp_tool_call`. |
| `job_slug` | string | `fdejobsboard` role slug. |
| `company` | string | `fdejobsboard` company name. |
| `ats_host` | string | `fdejobsboard` ATS target host. |
| `target_host` | string | External link host for `outbound_click` / `apply_click`. |
| `page_path` | string | Source page pathname for `web` events. |
| `result_count` | int | Rows returned by an MCP tool call. |
| `is_error` | bool | MCP tool call or subscribe failure flag. |
| `zero_result` | bool | MCP tool call returned zero rows. |
| `error_type` | string | Low-cardinality error tag (`invalid_slug`, `not_found`, `internal_error`, …). |
| `session_id` | string | Anonymous MCP session id (`mcp-session-id`), never a person id. |
| `run_id` | string | Pipeline run identifier. |
| `entry_point` | string | `nightly_ci`, `cli`, `workflow_dispatch`, … |

## 5. Analytics Engine record layout

Every edge/api/mcp row uses the same positional schema. Binding name per site is in §Sites. 18 blobs, 4 doubles, one index.

`indexes`: `[client_class]`

`blobs`:

| # | Field | Max |
|---|---|---|
| 0 | `event` | 32 |
| 1 | `surface` (`edge` \| `api` \| `mcp`) | 8 |
| 2 | `path` | 512 |
| 3 | `method` | 8 |
| 4 | `file_type` | 16 |
| 5 | `client_class` | 8 |
| 6 | `client_family` | 32 |
| 7 | `user_agent` | 256 |
| 8 | `referer_host` | 255 |
| 9 | `accept` | 128 |
| 10 | `country` | 2 |
| 11 | `asn_org` | 128 |
| 12 | `colo` | 16 |
| 13 | `content_type` | 128 |
| 14 | `utm_source` | 64 |
| 15 | `detail` (MCP rpc `tools/call:search_jobs`, `apply:<job_slug>`, `page:<path>`, else `""`) | 128 |
| 16 | `tool_name` | 64 |
| 17 | `session_id` | 64 |

`doubles`: `[status, content_length, asn, latency_ms]`

Do not add or reorder fields without bumping the standard: all five datasets must remain queryable with one SQL statement.

## 6. Browser events

Generated pages render a single helper before any app script:

```js
window.siteTrack = function (event, props) {
  props = Object.assign({ site: SITE, surface: "web" }, props || {});
  if (typeof window.gtag === "function") window.gtag("event", event, props);
  if (window.posthog && typeof window.posthog.capture === "function") window.posthog.capture(event, props);
};
```

- `static/app.js` WebMCP tools call `window.siteTrack("tool_call", { tool_name: ... })` (falls back to `gtag`).
- A delegated click listener emits `outbound_click` for `a[href]` whose host differs from `location.host` (ignores `mailto:`, `javascript:`, and same-host links, including `/apply/<slug>`), with `target_host` and `page_path`.
- The newsletter form emits `subscribe` with `{ status: "success" }` after the API confirms.
- `fdejobsboard` role pages emit `apply_click` on the Apply CTA with `job_slug`, `company`, `ats_host`, `target_host`.
- When `posthog_project_key` is present in the site's build data (or `POSTHOG_PROJECT_KEY` for `fdejobsboard`), the build also injects the PostHog client snippet (`api_host` from `posthog_host`, default `https://us.i.posthog.com`, `capture_pageview: true`, `person_profiles: "identified_only"`). With no key, nothing extra is rendered: a no-op.

GA4 `page_view` is the automatic gtag page load; no duplicate manual `page_view` is sent from JS.

## 7. Server-side PostHog (optional sink, no-op without key)

Every Pages Function checks these env vars:

| Variable | Required | Purpose |
|---|---|---|
| `POSTHOG_API_KEY` | to enable | Project API key (`phc_…`). Missing/empty → capture is a no-op. |
| `POSTHOG_HOST` | no | Default `https://us.i.posthog.com`. |
| `POSTHOG_ENABLED` | no | Set to `false` to kill server capture without removing the key. |

Capture shape (`POST {host}/capture/`):

```json
{
  "api_key": "phc_…",
  "event": "page_view",
  "distinct_id": "edge_<fnv1a(ip|ua)>",
  "properties": { "site": "free-inference", "surface": "edge", "$process_person_profile": false, "$lib": "free-inference-edge" },
  "timestamp": "2026-01-01T00:00:00.000Z"
}
```

Canonical properties are attached per event. `distinct_id` is a non-reversible hash; no raw IP is sent. Every capture is scheduled through `context.waitUntil` and wrapped so a failure never affects the response.

GA4 server-side hits keep using the canonical event name in `en` (`page_view`, `data_fetch`, `apply_click`, `mcp_initialize`, `mcp_tool_call`) and never include raw IP (`uip`/`x-forwarded-for`) or query strings (`dl` is origin + pathname).

## 8. Pipeline events (OTLP)

`core/telemetry.py` is the only pipeline tracer. Every span carries the run context from `start_trace` plus resource attributes:

- `service.name` — `<site>-engine`
- `site` — site id from the table above
- `telemetry.standard` — `v1`
- `event` — `pipeline_run`

Spans are non-blocking: a failed flush returns `{"status": "error"}` and never raises. Secret keys and connection strings are redacted before export (§9).

## 9. Privacy rules

- **No PII**: no email addresses, names, full user agents used as identity, or free-form user input. MCP tool-call arguments are scrubbed (`[email]`, `[phone]`) and truncated to 512 bytes; query strings are never logged except `utm_source`.
- **No raw IPs**: IPs are only ever hashed (`fnv1a(ip|ua)`) to form `distinct_id`/`cid`. GA4 server hits omit `uip` and `x-forwarded-for`.
- **No query strings with tokens**: only `utm_source` is read; `dl`/`path` contain the pathname only.
- **No full referers**: only `referer_host` (hostname).
- **Cookies/localStorage**: client `posthog` uses `person_profiles: "identified_only"` and no identify calls are made.
- **Secret redaction** (`core/telemetry.py`): drops keys matching api_key/auth/secret/password/bearer/token, redacts `?key=` values, bearer tokens, and database connection strings.
- **Failure isolation**: every logging path is wrapped in `try/catch` (or `Promise.resolve().then().catch`) and never blocks or alters a response.

## 10. Answering the products questions

| Question | Query |
|---|---|
| Human vs agent traffic | `SELECT client_class, SUM(_sample_interval) FROM <dataset> WHERE blob0='page_view' GROUP BY client_class` (add PostHog breakdown by `surface`) |
| Page popularity | `SELECT blob2 AS path, blob5 AS client_class, SUM(_sample_interval) FROM <dataset> WHERE blob0='page_view' GROUP BY path, client_class ORDER BY 3 DESC` |
| Tool / API / MCP usage | `blob0='mcp_tool_call'` or `'tool_call'` grouped by `blob16` (tool_name) and `blob6` (client_family); APIs are `blob0='data_fetch' AND blob4='api'` |
| Outbound / provider clicks | `blob0='outbound_click'` grouped by `target_host` (PostHog `surface=web`) |
| Apply clicks | `blob0='apply_click'` grouped by `blob15` (detail = `apply:<job_slug>`) and `blob1` (edge vs web) |
| Data fetches | `blob0='data_fetch'` grouped by `blob4` (file_type) and `blob2` (path) |
| Newsletter conversions | `blob0='subscribe' AND blob5='api'` (authoritative), cross-check with `surface=web` `subscribe` |
| Pipeline runs | OTLP spans with resource `event=pipeline_run`, grouped by `site`, `service.name`, status |

## 11. Vendor decision (2026-12-25)

**Recommendation: PostHog Cloud as the product-analytics sink**, with Cloudflare Analytics Engine kept as the raw edge fallback during migration.

- PostHog gives one cross-site event store with funnels, retention, breakdowns, session replay (can replace Clarity), and LLM/MCP analytics (already proven on `fdejobsboard`). Free tier (1M events/month) covers the combined traffic of these static sites.
- Analytics Engine stays useful for raw edge traffic with zero client JS, but it has no UI, no funnels/retention, and queries must be written by hand via the SQL API; keeping it as the sole sink would mean building a metrics layer (out of scope).
- One PostHog project with a `site` property on every event keeps cross-site comparisons trivial; both client and server use the same project API key (`phc_…`).

Owner action to turn PostHog on (nothing changes until the keys are pasted):
1. Create one PostHog Cloud project (US) and copy its project API key (`phc_…`).
2. Per site, set Cloudflare Pages env vars: `POSTHOG_API_KEY=<phc_…>` (and optionally `POSTHOG_HOST`), then redeploy.
3. Per site, add the same key for the browser snippet: `data/providers.json` → `"posthog_project_key": "<phc_…>"` in `free-inference`, `free-sandboxes`, `free-dbs`, `free-traces`; `scripts/build.py` → `POSTHOG_PROJECT_KEY = "<phc_…>"` in `fdejobsboard`, then rebuild.
4. `fdejobsboard` already reads `POSTHOG_API_KEY` in Pages env and GitHub Actions; reuse the same key.
