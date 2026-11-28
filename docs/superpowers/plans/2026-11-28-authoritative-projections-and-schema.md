# Authoritative Projections & Typed Schema Implementation Plan

**Linear:** [SUR-504](https://linear.app/surendran/issue/SUR-504/freeinferencedev-accuracy-structured-retrievable-typed-kernel-and)

**Goal:** Enforce the **Accuracy · Structured · Retrievable** architecture across both `core/` and `build.py` / `functions/` / `static/` so every human, SEO, social, CLI, and agent surface projects identical verified truth from `data/providers.json` with strict CI contract gates.

**Policy Decisions Ratified (SUR-504):**
1. Keep `Cerebras` with explicit `card_required: true` badges and honest homepage/#about copy.
2. Scope `/v1/models` strictly to callable `api_key` endpoints with valid `base_url` (and non-quarantined status), keeping all 50 providers / bundled tools across HTML, `/data/providers.json`, and `/llms*.txt`.
3. Persist multi-run deprecation corroboration (`deprecated_pending` warning banner at 1 run; `deprecated` quarantine at `>=2` consecutive runs; `stale` badge when `verified` lags `>14` days).

---

### Task 1: Shared Typed Schema & Normalization Kernel (`core/catalog_schema.py`)
- **Files:** Create `core/catalog_schema.py`, test in `tests/test_update_system.py`.
- **Exports:**
  - `CANONICAL_FREE_TYPES`: 5 canonical enum values matching `schema.json` + `CHIP`.
  - `MODEL_MODALITIES`: `("chat", "code", "reasoning", "vision", "stt", "tts", "image", "video", "embedding", "moderation")`.
  - `PROVIDER_STATUSES`: `("active", "stale", "deprecated_pending", "deprecated")`.
  - `normalize_free_type(raw, cost="", notes="") -> str`
  - `parse_context_tokens(ctx_str) -> Optional[int]` (ignores `MB`, `minutes`, `hours`, `seconds`, parses `1.0M`/`1M`/`128K`/`98.3K`/`64k free / 128k paid` accurately)
  - `format_context_short(tokens) -> str`
  - `infer_card_required(provider) -> bool` (handles `"no credit card"`, `"no-card"`, `"without requiring a credit card"`, `"without upfront payment"`, vs `"credit card required"` / `"card required"`)
  - `infer_model_modality(provider, model) -> str`
  - `enrich_catalog_types(catalog_data, today=None) -> dict` (normalizes `free_type`, sets `card_required`, `status`, `failure_streak`, `dead`, and per-model `modality` + `context_tokens`; removes deprecated top-level `secondary` cruft if unmaintained).

### Task 2: Engine Persistence, Corroboration & Intake Fixes (`core/verifier.py`, `core/runner.py`, `core/intake.py`, `scripts/expand_catalog_providers.py`, `scripts/generate_newsletter.py`, `scripts/alert_failure.py`)
- **Files:** Modify `core/verifier.py`, `core/intake.py`, `core/runner.py`, `scripts/generate_newsletter.py`, `scripts/alert_failure.py`, `CONTRIBUTING.md`.
- **Changes:**
  - Persist `failure_streak`, `status`, `status_reason`, `dead`, and `card_required` on `provider` inside `apply_write_gate()` (even when `models` are preserved on `deprecated` / `is_free_active=False`!).
  - Emit & preserve typed `modality`, `context_tokens`, and canonical `free_type` across `_dedup_and_merge_models()` and `VERIFIER_SCHEMA`.
  - Enforce schema/type invariants in `audit_catalog_quality()`.
  - Fix `SiliconFlow` intake/verification (`docs.siliconflow.com/llms.txt` / API models list) and target clean verification on flagged providers (`SiliconFlow`, `Mistral La Plateforme`, `InferX`, `Kimi For Coding`, `OpenCode Zen`, `AIHubMix`, `Speka`).
  - Fix `generate_newsletter.py` deterministic fallback away from stale SambaNova `GLM-5.3`, and update `CONTRIBUTING.md` + `scripts/alert_failure.py` away from deleted `probe.py`.

### Task 3: Single-Source Build & Social/Agent Projections (`build.py`)
- **Files:** Modify `build.py`.
- **Changes:**
  - Clean rebuild: reset `dist/` cleanly via `shutil.rmtree` before writing outputs (`0` orphan artifacts).
  - Generate `1200x630` branded `dist/og-image.png` using pure-stdlib raster PNG renderer + `og:image` / `twitter:image` / `twitter:card="summary_large_image"` on every HTML page (including `/newsletter/`).
  - Replace hardcoded `answer_block()`, homepage FAQ JSON-LD, meta descriptions, `SKILL.md`, and `v1/chat/completions` guidance with dynamically generated outputs from `ROWS`.
  - Fix `clean_ctx_token()` using `parse_context_tokens`/`format_context_short`, fix `card_answer` using `infer_card_required()`, and refine provider FAQ wording for `login`/`bundled` tools vs APIs.
  - Fix `build_free_page()` / `generate_slice_descriptions()` grammar & slice filters (`free-qwen-coder-api`, `free-muse-spark-api`, `free-long-context-api`, callable chat/code filters for `cursor`/`cline`/`claude-code`/`llm-api`, `free-keyless-api`). Dynamically resolve valid Quick Connect models + emit `/v1/audio/transcriptions` or `/v1/audio/speech` snippets for audio slices.
  - Split concise index `dist/llms.txt` (`<25 KB`, 3-route wording) + full corpus `dist/llms-full.txt`; remove `/CONTRIBUTING.md` 404 link; add staleness/deprecation banners across HTML/MD/`providers.json`/`v1/models`; scope `v1/models` to callable active `api_key` endpoints with derived `created`; fix `<noscript>` aggregated cells, balanced 4-column footer, `feed.xml` pluralization/diff metadata, `changelog.json`, canonical trailing slash `/`, `_headers` (`og-image.png`, `text/markdown`), and `newsletter/index.md` + footer.

### Task 4: Edge Function & Frontend Fixes (`functions/[[path]].js`, `static/app.js`, `static/style.css`)
- **Files:** Modify `functions/[[path]].js`, `static/app.js`, `static/style.css`.
- **Changes:**
  - Delete hardcoded `CHAT_GUIDANCE` in `functions/[[path]].js` and serve `/v1/chat/completions` directly from `context.env.ASSETS.fetch(...)`.
  - Extend `Accept: text/markdown` negotiation to all `/free-*/` and `/newsletter/` routes while preserving `X-Data-Version` / `X-Last-Verified` headers.
  - Fix WebMCP `1M` / `1.0M` context parsing in `static/app.js` and display `card_required`, `stale`, and `deprecated_pending` advisories cleanly.
  - Fix `static/style.css`: crisp pill background behind `.prow.active .prow-logo`, responsive mobile header wrapping + visible `.meta` link row, table scroll hint on narrow screens, and replace duplicate placeholder SVG logos where authentic or ensure clean contrast.

### Task 5: Contract & Verification Gates (`scripts/verify_matrix.py`, `tests/test_update_system.py`) + End-to-End Ship
- Expand `verify_matrix.py` to fail on any `schema.json` mismatch, 404 internal link, missing `og:image`, stale/unverified snippet/SKILL/CHAT_GUIDANCE model, corrupted context/meta copy, or footer mismatch.
- Expand `tests/test_update_system.py` with unit tests for `catalog_schema.py`, multi-run deprecation corroboration, context token parsing, slice filters, and clean `dist/` builds.
- Run targeted live verification on dirty providers, rebuild `dist/`, pass all checks, open/merge PR, verify live CI + production `https://freeinference.dev`, and close `SUR-504` with RCA.
