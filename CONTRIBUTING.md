# Contributing

Free-inference is a community-maintained catalog of free LLM inference options — for humans and agents.

## What makes a good PR

The catalog only ships what is **verifiably $0 today**. Every provider and model row carries a `verified` date; the automated 3-route engine (`python3 -m core.runner`) checks Open Feeds (Route 1), REST APIs & `llms.txt`/`.md` docs (Route 2), and headless Chrome via Antigravity (Route 3) nightly.

**Preferred PRs, in order:**

1. **Fix an error** — wrong RPM/context/cost/card requirement, dead model, broken URL. Best kind.
2. **Add a provider or model that is genuinely `$0` (card-free or explicitly flagged trial)** — include an official source URL or `llms.txt` endpoint in the PR description.
3. **Improve the data schema / engine / build** — schema is `https://freeinference.dev/data/schema.json`, single source of truth is `data/providers.json`, generator is `build.py` (stdlib only, keep it that way).

## How to contribute

1. Fork the repo, edit `data/providers.json` (find the provider, adjust the model rows).
2. **Add new providers in alphabetical order by `name` (case-insensitive).** Don't prepend or append for visibility — the catalog is sorted alphabetically so placement is fair and predictable.
3. Set `"verified": "YYYY-MM-DD"` to today and populate accurate `card_required` / `modality` / limits.
4. Run locally to confirm everything builds and passes contract gates:
   ```
   python3 tests/test_update_system.py && python3 build.py && python3 scripts/verify_matrix.py
   ```
5. Open a PR on a feature branch. In the description: what changed, and the URL/evidence you verified against.

## What gets merged

- Corrections with evidence: merged fast.
- Additions with a source link: reviewed; if the claim is unverifiable, flagged as inconclusive/stale.
- Anything that breaks schema validation or `verify_matrix.py`: blocked.

## What does NOT get merged

- Paywalled tiers with zero free quota or unflagged billing requirements.
- Deprecated/shut-down models (multi-run corroboration quarantines these automatically).
- PRs that insert a provider at the top/bottom to game visibility. Providers must be in alphabetical order by `name`.
- Sensitive data, keys, or personal info — the repo is public and scanned.

The maintainer runs the automated 3-route engine nightly; keep rows honestly dated and typed.