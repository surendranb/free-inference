#!/usr/bin/env python3
"""Automated verification suite for the programmatic free-* matrix & authoritative projections on freeinference.dev.

Checks:
1. All free-* slices are built into dist/ with index.html and index.md.
2. Titles <= 75 chars, unique; canonical URLs, markdown alternates, og:image + summary_large_image present.
3. Every page has >= 1 verified model row and audio slices use audio API snippets (never /chat/completions).
4. Typed schema invariants in dist/data/providers.json match dist/data/schema.json and catalog_schema.py.
5. /v1/models only exposes active callable api_key models with base_url; /v1/chat/completions & skill.md models exist verbatim.
6. Zero broken internal links (404s) across homepage, newsletter, provider, and free-* HTML pages.
7. No truncated context tokens ("up to 1 context"), no pluralization typos ("1 free models"), concise <25KB llms.txt + llms-full.txt.

Two classes of finding:
- errors stop the run: the data, the agent-facing files, or a page is wrong or missing;
- warnings do not: the layout or wording drifted (a footer column, a long title).
  A layout rule must never block the night's verified data from being published.
"""
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DIST = ROOT / "dist"
sys.path.insert(0, str(ROOT))

from build import FREE_PAGES_CONFIG, ROWS, WEBSITE, DATA_VERSION, slug
from core.catalog_schema import CANONICAL_FREE_TYPES, MODEL_MODALITIES, PROVIDER_STATUSES

ALLOWED_MISSING_DIST = {"/api/subscribe"}


def _internal_target_exists(raw_url: str) -> bool:
    path = raw_url.split("#", 1)[0].split("?", 1)[0].strip()
    if not path.startswith("/") or path.startswith("//"):
        return True
    if path in ALLOWED_MISSING_DIST or path.startswith("/api/"):
        return True
    rel = path.lstrip("/")
    if not rel:
        return (DIST / "index.html").exists()
    candidate = DIST / rel
    if candidate.is_file():
        return True
    if (candidate / "index.html").is_file():
        return True
    return False


def _collect_broken_links(html_text: str, page_label: str) -> list[str]:
    errs = []
    for attr in ("href", "src"):
        for target in re.findall(rf'{attr}=["\'](/[^"\']*)["\']', html_text):
            if not _internal_target_exists(target):
                errs.append(f"{page_label}: broken internal {attr}='{target}'")
    return errs


def verify_matrix():
    print(f"--> Verifying authoritative projections & free-* matrix ({len(FREE_PAGES_CONFIG)} slices)...")
    errors = []
    warnings = []  # presentation drift: reported, never blocking

    # 0. Core files & binary social card
    og_path = DIST / "og-image.png"
    if not og_path.is_file() or not og_path.read_bytes().startswith(b"\x89PNG\r\n\x1a\n"):
        errors.append("Missing or invalid dist/og-image.png")

    sitemap = (DIST / "sitemap.xml").read_text()
    llmstxt = (DIST / "llms.txt").read_text()
    llms_full = (DIST / "llms-full.txt").read_text()
    index_md = (DIST / "index.md").read_text()

    if len(llmstxt.encode("utf-8")) > 25600:
        warnings.append(f"dist/llms.txt exceeds 25KB budget ({len(llmstxt.encode('utf-8'))} bytes)")
    if "/llms-full.txt" not in llmstxt or not llms_full.strip():
        errors.append("dist/llms-full.txt missing or not linked from llms.txt")
    if f"{WEBSITE}/CONTRIBUTING.md" in index_md:
        errors.append("dist/index.md contains broken /CONTRIBUTING.md 404 link")

    # 1. Validate providers.json vs schema.json & catalog_schema
    pdata = json.loads((DIST / "data" / "providers.json").read_text())
    sdata = json.loads((DIST / "data" / "schema.json").read_text())
    schema_ft = sdata["properties"]["providers"]["items"]["properties"]["free_type"]["enum"]
    if list(schema_ft) != list(CANONICAL_FREE_TYPES):
        errors.append(f"schema.json free_type enum drift: {schema_ft}")

    active_models_by_prov = {}
    for p in pdata.get("providers", []):
        if p.get("free_type") not in CANONICAL_FREE_TYPES:
            errors.append(f"{p['name']}: non-canonical free_type {p.get('free_type')!r}")
        if not isinstance(p.get("card_required"), bool):
            errors.append(f"{p['name']}: card_required missing/non-bool")
        if p.get("status") not in PROVIDER_STATUSES:
            errors.append(f"{p['name']}: invalid status {p.get('status')!r}")
        for m in p.get("models", []):
            if m.get("modality") not in MODEL_MODALITIES:
                errors.append(f"{p['name']}/{m.get('name')}: invalid modality {m.get('modality')!r}")
            ct = m.get("context_tokens")
            if ct is not None and (not isinstance(ct, int) or isinstance(ct, bool) or ct <= 0):
                errors.append(f"{p['name']}/{m.get('name')}: invalid context_tokens {ct!r}")
        if not p.get("dead") and p.get("status") != "deprecated":
            active_models_by_prov[p["name"]] = {
                "base_url": p.get("base_url", ""),
                "access_method": p.get("access_method", ""),
                "models": {m["name"] for m in p.get("models", [])},
            }

    if not active_models_by_prov or not any(
        p["name"] == "Cerebras" and p["card_required"] is True for p in pdata["providers"]
    ):
        errors.append("Cerebras must exist with card_required=True")

    # 2. Validate /v1/models & /v1/chat/completions & SKILL.md
    v1_models = json.loads((DIST / "v1" / "models").read_text())
    for entry in v1_models.get("data", []):
        ft = entry.get("free_tier", {})
        if ft.get("access_method") != "api_key" or not ft.get("base_url"):
            errors.append(f"/v1/models entry {entry.get('id')!r} ({ft.get('provider')}) is not a callable api_key endpoint")
        if ft.get("status") == "deprecated":
            errors.append(f"/v1/models entry {entry.get('id')!r} belongs to deprecated provider")
        if entry.get("created") == 1730000000:
            errors.append(f"/v1/models entry {entry.get('id')!r} uses legacy hardcoded created timestamp")

    chat_guidance = json.loads((DIST / "v1" / "chat" / "completions").read_text())
    for dp in chat_guidance.get("quick_drop_in_providers", []):
        prov_info = active_models_by_prov.get(dp.get("provider"))
        if not prov_info or dp.get("recommended_model") not in prov_info["models"]:
            errors.append(f"/v1/chat/completions stale drop-in: {dp.get('provider')} / {dp.get('recommended_model')}")
        if prov_info and dp.get("base_url") != prov_info["base_url"]:
            errors.append(f"/v1/chat/completions base_url mismatch for {dp.get('provider')}")

    skill_md = (DIST / "skill.md").read_text()
    if skill_md != (DIST / "skills" / "free-inference" / "SKILL.md").read_text():
        errors.append("dist/skill.md and dist/skills/free-inference/SKILL.md diverged")
    all_active_model_names = {m for info in active_models_by_prov.values() for m in info["models"]}
    for line in skill_md.splitlines():
        if "- Top Models:" in line:
            for model_ref in re.findall(r"`([^`]+)`", line):
                if model_ref not in all_active_model_names:
                    errors.append(f"skill.md references non-catalog model `{model_ref}`")
    m_py_model = re.search(r'client\.chat\.completions\.create\(\s*model="([^"]+)"', skill_md)
    if not m_py_model or m_py_model.group(1) not in all_active_model_names:
        errors.append("skill.md Drop-in Python example model not found in active catalog")

    # 3. Validate all free-* slices
    titles = set()
    summary = []

    for s, cfg in sorted(FREE_PAGES_CONFIG.items()):
        html_path = DIST / s / "index.html"
        md_path = DIST / s / "index.md"

        if not html_path.exists():
            errors.append(f"Missing {html_path}")
            continue
        if not md_path.exists():
            errors.append(f"Missing {md_path}")
            continue

        html_content = html_path.read_text()
        md_content = md_path.read_text()

        m_title = re.search(r"<title>(.*?)</title>", html_content)
        if not m_title:
            errors.append(f"{s}: missing <title>")
        else:
            t = m_title.group(1)
            if len(t) > 75:
                warnings.append(f"{s}: title too long ({len(t)} chars > 75)")
            if t in titles:
                errors.append(f"{s}: duplicate title '{t}'")
            titles.add(t)

        if f'<link rel="canonical" href="{WEBSITE}/{s}/">' not in html_content:
            errors.append(f"{s}: canonical link missing or invalid")
        if f'<link rel="alternate" type="text/markdown" href="{WEBSITE}/{s}/index.md">' not in html_content:
            errors.append(f"{s}: markdown alternate link missing")
        if f'<meta property="og:image" content="{WEBSITE}/og-image.png">' not in html_content:
            errors.append(f"{s}: og:image missing")
        if '<meta name="twitter:card" content="summary_large_image">' not in html_content:
            errors.append(f"{s}: twitter:card summary_large_image missing")
        if '<section class="answer">' not in html_content:
            errors.append(f"{s}: missing answer section")

        # Snippet endpoint appropriateness
        if s in ("free-stt-api", "free-whisper-api", "free-audio-api") and "/audio/transcriptions" not in html_content:
            errors.append(f"{s}: audio STT snippet must use /audio/transcriptions")
        if s == "free-tts-api" and "/audio/speech" not in html_content:
            errors.append(f"{s}: audio TTS snippet must use /audio/speech")

        # Typo / grammar guards
        if re.search(r"\b1 free [a-zA-Z0-9 .()-]*models\b", html_content):
            warnings.append(f"{s}: pluralization typo ('1 free ... models')")

        m_tbody = re.search(r"<tbody>(.*?)</tbody>", html_content, re.DOTALL)
        if not m_tbody:
            errors.append(f"{s}: missing <tbody>")
            row_count = 0
        else:
            row_count = m_tbody.group(1).count("<tr>")
            if row_count == 0:
                errors.append(f"{s}: 0 model rows in table")

        page_url = f"{WEBSITE}/{s}/"
        if page_url not in sitemap:
            errors.append(f"{s}: not found in sitemap.xml")
        if page_url not in llmstxt:
            errors.append(f"{s}: not found in llms.txt")
        if not md_content.startswith(f"# {cfg['h1']}"):
            errors.append(f"{s}: index.md missing matching H1")

        errors.extend(_collect_broken_links(html_content, s))
        status_str = f"{row_count} (fallback)" if "upstream-notice" in html_content else row_count
        summary.append((s, status_str, len(m_title.group(1)) if m_title else 0))

    # 4. Homepage, newsletter, & all provider pages
    index_html = (DIST / "index.html").read_text()
    if "Free Inference You Can Build With" not in index_html:
        errors.append("Homepage H1 altered or missing")
    if f'name="data-version" content="{DATA_VERSION}"' not in index_html:
        errors.append("Homepage data-version missing")
    if f'<meta property="og:image" content="{WEBSITE}/og-image.png">' not in index_html:
        errors.append("Homepage og:image missing")
    if index_html.count('href="/providers/') < len(ROWS):
        errors.append("Homepage footer provider links incomplete")
    if "Newly Added" in index_html:
        warnings.append("Homepage footer shows a 5th 'Newly Added' column: assign the new providers to a footer group in build.py")
    if "Google AI Studio, Groq, OpenRouter, Cerebras, and SambaNova Cloud all provide free API keys without requiring credit card" in index_html:
        errors.append("Homepage FAQ falsely states Cerebras requires no credit card")
    errors.extend(_collect_broken_links(index_html, "index.html"))

    news_html = (DIST / "newsletter" / "index.html").read_text()
    if not (DIST / "newsletter" / "index.md").is_file():
        errors.append("Missing dist/newsletter/index.md")
    if f'<meta property="og:image" content="{WEBSITE}/og-image.png">' not in news_html:
        errors.append("Newsletter page missing og:image")
    if 'aria-label="Directory by Capability"' not in news_html:
        errors.append("Newsletter page missing shared footer")
    errors.extend(_collect_broken_links(news_html, "newsletter/index.html"))

    for p in ROWS:
        ps = slug(p["name"])
        p_html = (DIST / "providers" / ps / "index.html").read_text()
        if f'<meta property="og:image" content="{WEBSITE}/og-image.png">' not in p_html:
            errors.append(f"providers/{ps}: missing og:image")
        if re.search(r"\bup to \d{1,3} context\b", p_html):
            errors.append(f"providers/{ps}: truncated context token in copy")
        if re.search(r"\b1 free models\b", p_html):
            warnings.append(f"providers/{ps}: pluralization typo ('1 free models')")
        errors.extend(_collect_broken_links(p_html, f"providers/{ps}"))

    # Output report
    print(f"\n{'SLUG':<30} {'MODELS':<16} {'TITLE LEN':<10}")
    print("-" * 58)
    for s, count, tlen in summary:
        print(f"{s:<30} {str(count):<16} {tlen:<10}")
    print("-" * 58)

    if warnings:
        print(f"\n{len(warnings)} presentation warning(s) (not blocking):")
        for w in warnings:
            print(f"::warning::{w}")

    if errors:
        print(f"\nFAILED: {len(errors)} error(s) detected:")
        for err in errors:
            print(f"  - {err}")
        sys.exit(1)

    print(f"\nSUCCESS: All {len(FREE_PAGES_CONFIG)} slices & {len(ROWS)} providers verified with zero errors!")


if __name__ == "__main__":
    verify_matrix()
