#!/usr/bin/env python3
"""Build Free Inference site artifacts from data/providers.json (single source of truth).

Outputs into dist/ (gitignored; deployed by Cloudflare Pages on push):
  dist/index.html           — two-pane catalog (sidebar providers | models panel), no-JS fallback
  dist/llms.txt             — agent-readable summary (llmstxt.org)
  dist/data/providers.json  — machine data
  dist/data/schema.json     — JSON Schema for providers.json (agents validate before trusting)
  dist/robots.txt           — allow all crawlers
"""
import hashlib
import html
import json
import re
import shutil
import struct
import zlib
from datetime import date, datetime, timezone
from pathlib import Path

from core.catalog_schema import (CANONICAL_FREE_TYPES, CHAT_CAPABLE_MODALITIES,
                                  MODEL_MODALITIES, PROVIDER_STATUSES,
                                  enrich_catalog_types, format_context_short,
                                  infer_card_required, parse_context_tokens)

ROOT = Path(__file__).parent
DATA = json.loads((ROOT / "data" / "providers.json").read_text())
enrich_catalog_types(DATA)  # backfill typed fields before any build function reads ROWS

COLS = DATA["columns"]
ROWS = DATA["providers"]
VERIFIED = DATA["verified"]

# Single source of truth for provider.verified_method: build_schema publishes
# this list, main() rejects any row outside it.
VERIFIED_METHODS = ("live-probe", "api", "docs")


def max_verified(rows=None):
    # ponytail: freshness derived from the per-provider/model max — nightly probe keeps rows fresh; top-level "verified" is manual and goes stale
    vals = [v for p in (rows if rows is not None else ROWS)
            for v in [p.get("verified", ""), *(m.get("verified", "") for m in p["models"])] if v]
    return max(vals, default=VERIFIED)


VERIFIED_MAX = max_verified()
VERIFIED_HUMAN = date.fromisoformat(VERIFIED_MAX).strftime("%d %b %Y")
YEAR = datetime.now(timezone.utc).year  # titles roll over at New Year; never freeze a literal year
DATA["verified"] = VERIFIED_MAX
DATA_VERSION = hashlib.sha256(
    json.dumps(ROWS, sort_keys=True, ensure_ascii=False).encode()
).hexdigest()[:12]


def count_noun(n, noun):
    return f"{n} {noun if n == 1 else noun + 's'}"


def is_stale_provider(p):
    v = p.get("verified", "")
    if not v or not re.match(r"^\d{4}-\d{2}-\d{2}$", v):
        return False
    return (date.fromisoformat(VERIFIED_MAX) - date.fromisoformat(v)).days > 14


def provider_status_text(p):
    if p.get("dead") or p.get("status") == "deprecated":
        return f"Deprecated / Paywalled: {p.get('status_reason') or 'Upstream free tier discontinued across multiple checks.'}"
    if p.get("status") == "deprecated_pending":
        return f"Flagged for review: {p.get('status_reason') or 'Recent verification flagged potential suspension or paywall — verify before relying on it.'}"
    if is_stale_provider(p):
        return f"Stale verification ({p['verified']}): unconfirmed in recent runs — verify upstream limits directly."
    return ""


def provider_max_context(p):
    toks = [m.get("context_tokens") or parse_context_tokens(m.get("context", "")) for m in p.get("models", [])]
    toks = [t for t in toks if t]
    return format_context_short(max(toks)) if toks else ""


def provider_limits_summary(p):
    for m in p.get("models", []):
        parts = []
        for lbl, key in (("RPM", "rpm"), ("RPD", "rpd"), ("TPM", "tpm")):
            val = str(m.get(key, "")).strip()
            if val and val not in ("—", "Unknown", "Not published", "Not specified"):
                short = val.split("(")[0].split(";")[0].strip()[:24]
                if short:
                    parts.append(f"{short} {lbl}")
        if parts:
            return " · ".join(parts[:3])
    return p.get("free_type", "Rate-limited free")
TITLE = DATA["title"]
TAGLINE = DATA["tagline"]
AGENT_WARNING = ("Access varies per entry (`api_key`, `login`, or `bundled`) — a key does not work "
                 "for every provider; read the access field before assuming one.")
WEBSITE = DATA.get("website", "")
REPO = DATA.get("repo", "")

PLAUSIBLE = """<!-- Plausible Analytics -->
<script defer data-domain=\"freeinference.dev\" src=\"https://plausible.io/js/script.js\"></script>"""

CLARITY = """<!-- Microsoft Clarity -->
<script type="text/javascript">
    (function(c,l,a,r,i,t,y){
        c[a]=c[a]||function(){(c[a].q=c[a].q||[]).push(arguments)};
        t=l.createElement(r);t.async=1;t.src="https://www.clarity.ms/tag/"+i;
        y=l.getElementsByTagName(r)[0];y.parentNode.insertBefore(t,y);
    })(window, document, "clarity", "script", "yz5j1y2n6n");
</script>"""

TURNSTILE_SITE_KEY = "0x4AAAAAAF4X6Cad5QW5V0Bs"

TURNSTILE_SCRIPT = """<!-- Cloudflare Turnstile -->
<script src="https://challenges.cloudflare.com/turnstile/v0/api.js" async defer></script>"""


# --- Telemetry Standard v1 (docs/telemetry.md) — keep identical across all five sites. ---
TELEMETRY_SITE_ID = "free-inference"
TELEMETRY_JS = """<script>
(function(){
  var SITE="free-inference";
  window.siteTrack=function(event,props){
    props=Object.assign({site:SITE,surface:"web"},props||{});
    try{if(typeof window.gtag==="function")window.gtag("event",event,props);}catch(e){}
  };
  document.addEventListener("click",function(e){
    try{
      var a=e.target&&e.target.closest?e.target.closest("a[href]"):null;
      if(!a)return;
      var u=new URL(a.href,location.href);
      if(u.protocol!=="http:"&&u.protocol!=="https:")return;
      if(u.host===location.host)return;
      window.siteTrack("outbound_click",{target_host:u.host,page_path:location.pathname});
    }catch(x){}
  },true);
})();
</script>"""


def telemetry_js() -> str:
    return TELEMETRY_JS.replace("free-inference", TELEMETRY_SITE_ID)

# --- end Telemetry Standard v1 ---


def gtag():
    # GA4 when configured, plus the canonical siteTrack helper (and PostHog when a project key is set)
    ga_id = str(DATA.get("ga_measurement_id") or "").strip()
    parts = []
    if ga_id:
        parts.append(
            f'<script async src="https://www.googletagmanager.com/gtag/js?id={html.escape(ga_id)}"></script>\n'
            f'<script>window.dataLayer=window.dataLayer||[];function gtag(){{dataLayer.push(arguments)}};'
            f"gtag('js',new Date());gtag('config','{html.escape(ga_id)}');</script>"
        )
    parts.append(telemetry_js())
    return "\n".join(parts)


FAVICON_TAGS = """<link rel="icon" type="image/svg+xml" href="/favicon.svg">
<link rel="alternate icon" href="/favicon.ico">
<link rel="apple-touch-icon" href="/apple-touch-icon.png">
<link rel="alternate" type="application/atom+xml" title="Free Inference Changelog Feed" href="/feed.xml">"""

KEY = {"Provider": "name", "Free tier": "free_type", "Free models": "models", "RPM": "rpm",
       "TPM": "tpm", "RPD": "rpd", "Day tokens": "tpd", "Context": "context",
       "Timeout": "timeout", "Notes": "notes"}

CHIP = {"Rate-limited free": "chip-free", "Promo free (limited time)": "chip-promo",
        "Trial credits": "chip-trial", "Rate-limited free (Free Trial)": "chip-trial",
        "Rate-limited free (Experiment)": "chip-trial"}


def cell(provider, col):
    k = KEY[col]
    v = provider.get(k)
    if col == "Free models" and isinstance(v, list):
        names = [m["name"] for m in v[:5]]
        return ", ".join(names) + (f" (+{len(v) - 5} more)" if len(v) > 5 else "")
    if v not in (None, ""):
        return str(v)
    models = provider.get("models", [])
    if col == "Context":
        ctx = provider_max_context(provider)
        if ctx:
            return f"Up to {ctx}"
    if k in ("rpm", "tpm", "rpd", "tpd", "context"):
        vals = []
        for m in models:
            mv = str(m.get(k, "")).strip()
            if mv and mv not in ("—", "Unknown", "Not published", "Not specified") and mv not in vals:
                vals.append(mv)
                if len(vals) == 2:
                    break
        if vals:
            return ", ".join(vals) + (" (varies)" if len(vals) > 1 else "")
    return "—"


def row_md(p):
    return "| " + " | ".join(cell(p, c).replace("|", "\\|") for c in COLS) + " |"


def definitions():
    return {
        "RPM": "Requests per minute — API calls in any 60-second window.",
        "TPM": "Tokens per minute — input + output tokens across all calls in a minute.",
        "RPD": "Requests per day — hard daily cap, resets on the provider's clock.",
        "Day tokens": "Daily or periodic token/compute quota (some providers meter a token pool per day, month, or one-time credits instead).",
        "Timeout": "Max request duration before the provider kills the connection.",
        "Context": "Maximum context window available on the free tier.",
    }


def build_readme():
    total = sum(len(p["models"]) for p in ROWS)
    head = f"""# {TITLE}

{TAGLINE}

> **{VERIFIED_MAX}** · {count_noun(len(ROWS), 'provider')} · {count_noun(total, 'model')}
> Interactive site: {WEBSITE} · Agent summary: {WEBSITE}/llms.txt · Machine data: {WEBSITE}/data/providers.json (validate against {WEBSITE}/data/schema.json)

### Quick Navigation & Machine Access

- 🤖 **Agent Skill (`SKILL.md`)**: [{WEBSITE}/skill.md]({WEBSITE}/skill.md) (install: `curl -fsSL {WEBSITE}/skill.md -o ~/.agents/skills/free-inference/SKILL.md`)
- 📋 **OpenAI Catalog Endpoint**: `GET {WEBSITE}/v1/models`
- 📡 **Changelog RSS/Atom Feed**: [{WEBSITE}/feed.xml]({WEBSITE}/feed.xml)
- 📬 **Weekly Dispatch (Newsletter)**: [{WEBSITE}/newsletter/]({WEBSITE}/newsletter/)
- 💳 **No Credit Card or Subscription**: [{WEBSITE}/free-llm-api-no-credit-card/]({WEBSITE}/free-llm-api-no-credit-card/)
- ⚡ **OpenAI-Compatible Drop-in Endpoints**: [{WEBSITE}/free-openai-compatible-api/]({WEBSITE}/free-openai-compatible-api/)
- 🎯 **Decision Models (System One / Decisions API)**: [{WEBSITE}/free-decision-models/]({WEBSITE}/free-decision-models/)
- 🛠 **Free Coding & Cursor / Cline Keys**: [{WEBSITE}/free-coding-api/]({WEBSITE}/free-coding-api/) · [{WEBSITE}/free-cursor-api/]({WEBSITE}/free-cursor-api/)
- 🧠 **Top Model Guides**: [DeepSeek V3.2]({WEBSITE}/free-deepseek-api/) · [Llama 3.3 70B]({WEBSITE}/free-llama-api/) · [Qwen 3.8]({WEBSITE}/free-qwen-api/) · [Gemini 3.5 Flash-Lite]({WEBSITE}/free-gemini-api/) · [GLM-5 / 4.7]({WEBSITE}/free-glm-api/)

## Providers

| Provider | Access | Free tier | Notable models | Notes |
| --- | --- | --- | --- | --- |
"""
    prov_rows = []
    for p in ROWS:
        name = f"[{p['name']}]({p['url']})"
        models = ", ".join(m["name"] for m in p["models"][:6])
        if len(p["models"]) > 6:
            models += f", +{len(p['models']) - 6} more"
        prov_rows.append(f"| {name} | {p.get('access_method', '—')} | {p['free_type']} | {models} | {p.get('notes', '—')} |")
    head += "\n".join(prov_rows) + "\n\n"

    sections = ["## Models (per provider)\n"]
    for p in ROWS:
        sections.append(f"### {p['name']}")
        sections.append("")
        sections.append("| Model | Cost | Context | RPM | TPM | RPD | Day tokens | Verified |")
        sections.append("| --- | --- | --- | --- | --- | --- | --- | --- |")
        for m in p["models"]:
            sections.append("| " + " | ".join(
                html.escape(str(m[k])) for k in ("name", "cost", "context", "rpm", "tpm", "rpd", "tpd", "verified")
            ) + " |")
        sections.append("")

    tail = f"""## Definitions

| Term | Meaning |
| --- | --- |
"""
    tail += "\n".join(f"| {k} | {v} |" for k, v in definitions().items()) + "\n\n"
    tail += f"""## What counts as free

- **API-accessible** — an endpoint callable from a harness, agent, or CLI (key or keyless). Web-chat-only free tiers (ChatGPT, Claude.ai, Gemini app, deepseek.com, Grok, Copilot) are excluded on purpose.
- **Strictly $0** — most providers require no credit card; tiers that require card verification (for example, Cerebras) are explicitly flagged (`card_required: true`). Expiring trial credits are flagged rather than presented as standing free tiers.
- Shapes: rate-limited free (forever, throttled), promo free (limited time), trial credits (one-time or recurring grants).

## Caveats

Limits change without notice and vary per model, account age, region, peak hours. Treat this as a map, not a contract — verify before you architect on it.

## Maintain this catalog

Edit [`data/providers.json`](data/providers.json) (single source of truth), run `python3 build.py` to regenerate this README plus the site, open a PR with a primary-source link and verification date. Unverifiable rows are rejected. See [CONTRIBUTING.md](CONTRIBUTING.md).
"""
    return head + "\n".join(sections) + tail


def build_llms():
    site = WEBSITE.rstrip("/")
    total_models = sum(len(p["models"]) for p in ROWS)
    callable_models = sum(
        len(p["models"]) for p in ROWS
        if p.get("access_method") == "api_key" and p.get("base_url")
        and not p.get("dead") and p.get("status") != "deprecated"
    )
    lines = [
        f"# {TITLE}",
        "",
        f"> {TAGLINE}",
        "",
        AGENT_WARNING,
        "",
        f"Last verified: {VERIFIED_MAX} · {count_noun(len(ROWS), 'provider')} · {count_noun(total_models, 'model')} ({count_noun(callable_models, 'callable API endpoint')}).",
        f"Data version: {DATA_VERSION} (changes only when catalog content changes).",
        "3-route verification engine: `live-probe` = verified nightly via provider open JSON/pricing feeds or `/models` API; `api` = checked against machine-readable endpoint; `docs` = verified via provider `llms.txt`/Markdown docs or headless Chrome browser agent (`stale` flagged after 14 days).",
        "",
        "## Agent & Machine Interfaces",
        "",
        f"- [HTML + WebMCP]({site}/) — interactive catalog with browser-native WebMCP tools (`search_models`, `get_provider`, `list_providers`, `compare_models`)",
        f"- [OpenAI Catalog API](/v1/models) — `{site}/v1/models` ({count_noun(callable_models, 'active callable model')}; JSON Schema compliant)",
        f"- [Full LLM Corpus]({site}/llms-full.txt) — every model, context window, and rate limit across all {count_noun(len(ROWS), 'provider')}",
        f"- [Markdown Directory]({site}/index.md) — entire catalog as Markdown tables",
        f"- [JSON Dataset]({site}/data/providers.json) — full single source of truth ({site}/data/schema.json for JSON Schema)",
        f"- [Antigravity Skill (`SKILL.md`)]({site}/skill.md) — ready-to-install agent skill (`{site}/skills/free-inference/SKILL.md`)",
        f"- [Changelog Feed]({site}/feed.xml) · [Weekly Dispatch]({site}/newsletter/)",
        "",
        "## Providers",
        "",
    ]
    for p in ROWS:
        s = slug(p["name"])
        card_note = "card required" if p.get("card_required") else "no card"
        status_note = ""
        if p.get("dead") or p.get("status") == "deprecated":
            status_note = " · DEPRECATED"
        elif p.get("status") == "deprecated_pending":
            status_note = " · REVIEW"
        elif is_stale_provider(p):
            status_note = " · STALE"
        ctx = provider_max_context(p)
        ctx_str = f" · up to {ctx}" if ctx else ""
        base_str = f" · `{p['base_url']}`" if p.get("base_url") else ""
        lines.append(
            f"- [{p['name']}]({site}/providers/{s}/): {p.get('access_method', '—')} · {p['free_type']} · {card_note}"
            f"{ctx_str} · {count_noun(len(p['models']), 'model')} · verified {p['verified']}{status_note}{base_str}"
            f" ([json]({site}/data/{s}.json), [md]({site}/providers/{s}/index.md))"
        )
    lines += [
        "",
        "## Free API Guides & Slices",
        "",
    ]
    lines += [f"- [{cfg['h1']}]({site}/{s}/) ([md]({site}/{s}/index.md))" for s, cfg in sorted(FREE_PAGES_CONFIG.items())]
    lines += [
        "",
        "## Definitions",
        "",
        *[f"- {k}: {v}" for k, v in definitions().items()],
        "",
        "## Caveats",
        "",
        "Limits change without notice and vary per model, account age, region, and peak hours. "
        "See `/llms-full.txt` or `/data/<slug>.json` for full per-model quota matrices.",
    ]
    return "\n".join(lines) + "\n"


def build_llms_full():
    site = WEBSITE.rstrip("/")
    total_models = sum(len(p["models"]) for p in ROWS)
    lines = [
        f"# {TITLE} — Full Corpus",
        "",
        f"> {TAGLINE}",
        "",
        AGENT_WARNING,
        "",
        f"Last verified: {VERIFIED_MAX} · {count_noun(len(ROWS), 'provider')} · {count_noun(total_models, 'model')}.",
        f"Data version: {DATA_VERSION}. Concise index: {site}/llms.txt · Machine endpoint: {site}/v1/models",
        "",
        "## Providers & Per-Model Quotas",
        "",
    ]
    for p in ROWS:
        s = slug(p["name"])
        card_note = "card required" if p.get("card_required") else "no card"
        status_note = provider_status_text(p)
        lines.append(
            f"- [{p['name']}]({site}/providers/{s}/) ({p['url']}): access {p.get('access_method', '—')} · "
            f"{p['free_type']} · {card_note} · {p['verified_method']} · verified {p['verified']}"
            + (f" · base_url {p['base_url']}" if p.get("base_url") else "")
        )
        if status_note:
            lines.append(f"  - Advisory: {status_note}")
        for m in p["models"]:
            lines.append(
                f"  - {m['name']} ({m.get('modality', 'chat')}): cost {m['cost']} · context {m['context']} · "
                f"RPM {m['rpm']} · TPM {m['tpm']} · RPD {m['rpd']} · day tokens {m['tpd']} · verified {m['verified']}"
            )
    lines += [
        "",
        "## Free API Guides & Slices",
        "",
    ]
    lines += [f"- [{cfg['h1']}]({site}/{s}/) · [markdown]({site}/{s}/index.md)" for s, cfg in sorted(FREE_PAGES_CONFIG.items())]
    lines += [
        "",
        "## Definitions",
        "",
        *[f"- {k}: {v}" for k, v in definitions().items()],
        "",
        "## Caveats",
        "",
        "Limits change without notice and vary per model, account age, region, and peak hours. "
        "Treat this data as a map, not a contract — verify before you architect on it.",
    ]
    return "\n".join(lines) + "\n"


def build_schema():
    return {
        "$schema": "https://json-schema.org/draft/2020-12/schema",
        "title": TITLE,
        "type": "object",
        "required": ["title", "verified", "website", "columns", "providers"],
        "properties": {
            "title": {"type": "string"},
            "tagline": {"type": "string"},
            "verified": {"type": "string", "description": "ISO date of last verification"},
            "data_version": {"type": "string", "description": "Content fingerprint; changes only when catalog content changes"},
            "website": {"type": "string", "format": "uri"},
            "repo": {"type": "string"},
            "columns": {"type": "array", "items": {"type": "string"}},
            "providers": {
                "type": "array",
                "items": {
                    "type": "object",
                    "required": ["name", "url", "free_type", "verified", "models"],
                    "properties": {
                        "name": {"type": "string"},
                        "url": {"type": "string", "format": "uri"},
                        "free_type": {
                            "type": "string",
                            "enum": list(CANONICAL_FREE_TYPES),
                        },
                        "notes": {"type": "string"},
                        "timeout": {"type": "string"},
                        "access_method": {"type": "string", "enum": ["api_key", "login", "bundled"]},
                        "artifact": {"type": "string"},
                        "base_url": {"type": "string"},
                        "verified": {"type": "string"},
                        "verified_method": {"type": "string", "enum": list(VERIFIED_METHODS)},
                        "channel": {"type": "string", "enum": ["api", "feed", "web"]},
                        "card_required": {"type": "boolean", "description": "Whether a credit card is required to activate the free tier"},
                        "status": {"type": "string", "enum": list(PROVIDER_STATUSES)},
                        "failure_streak": {"type": "integer", "minimum": 0},
                        "unverified_streak": {"type": "integer", "minimum": 0, "description": "Consecutive nights the engine could not verify this provider"},
                        "models": {
                            "type": "array",
                            "items": {
                                "type": "object",
                                "required": ["name", "cost", "context", "rpm", "tpm", "rpd", "tpd", "verified"],
                                "properties": {
                                    "name": {"type": "string"},
                                    "cost": {"type": "string"},
                                    "context": {"type": "string"},
                                    "rpm": {"type": "string"},
                                    "tpm": {"type": "string"},
                                    "rpd": {"type": "string"},
                                    "tpd": {"type": "string"},
                                    "verified": {"type": "string"},
                                    "modality": {"type": "string", "enum": list(MODEL_MODALITIES)},
                                    "context_tokens": {"type": ["integer", "null"], "description": "Parsed token count for context window, null for non-token limits"},
                                },
                            },
                        },
                    },
                },
            },
        },
    }



NEWSLETTER_FORM_SNIPPET = f"""<form class="newsletter-form" onsubmit="event.preventDefault();var f=this,b=f.querySelector('button'),i=f.querySelector('input[type=email]'),hp=f.querySelector('input[name=b_name]'),m=f.querySelector('.newsletter-msg');var token='';if(typeof turnstile!=='undefined'){{try{{token=turnstile.getResponse()||'';}}catch(e){{}}}}if(!token){{var ti=f.querySelector('[name=cf-turnstile-response]');if(ti)token=ti.value||'';}}if(!token){{m.textContent='Please complete the security check.';m.style.color='#991b1b';return;}}b.disabled=true;b.textContent='Subscribing...';fetch('/api/subscribe',{{method:'POST',headers:{{'Content-Type':'application/json'}},body:JSON.stringify({{email:i.value,turnstileToken:token,b_name:hp?hp.value:''}})}}).then(function(r){{return r.json()}}).then(function(d){{if(d.success){{b.textContent='Subscribed!';i.disabled=true;m.textContent='You are on the list. Issues drop Mondays at 09:00 IST.';m.style.color='#166534';if(window.siteTrack)window.siteTrack('subscribe',{{status:'success',surface:'web'}});}}else{{b.disabled=false;b.textContent='Subscribe';m.textContent=d.error||'Failed to subscribe';m.style.color='#991b1b';if(typeof turnstile!=='undefined'){{try{{turnstile.reset()}}catch(e){{}}}}}}}}).catch(function(){{b.disabled=false;b.textContent='Subscribe';m.textContent='Network error. Please try again.';m.style.color='#991b1b';}});"><div style="position:absolute;left:-9999px;opacity:0;pointer-events:none;" aria-hidden="true"><input type="text" name="b_name" tabindex="-1" autocomplete="off"></div><div class="newsletter-form-row"><input type="email" name="email" placeholder="you@domain.com" required aria-label="Your email address"><button type="submit">Subscribe</button></div><div class="cf-turnstile" data-sitekey="{TURNSTILE_SITE_KEY}" data-theme="light" data-size="flexible" style="margin-top:6px;"></div><div class="newsletter-msg"></div></form>"""


FOOTER_PROVIDER_GROUPS = [
    ("AI Labs & Clouds", [
        "google-ai-studio--gemini-api", "mistral-la-plateforme", "nvidia-nim--build-nvidia-com",
        "cohere", "sambanova-cloud", "cloudflare-workers-ai", "deepseek-platform",
        "z-ai--zhipu", "liquid-ai", "dots-studio", "braintrust", "system-duo",
        "alibaba-dashscope--bailian", "modelscope", "amd-developer-cloud", "scnet",
    ]),
    ("Inference Gateways", [
        "openrouter", "groq", "cerebras", "deepinfra", "opencode-zen",
        "siliconflow", "requesty", "kilo-gateway", "nous-portal", "ovhcloud-ai-endpoints",
        "synap-by-linkrra", "speka", "inferx", "aihubmix", "opencsg", "omni-hub-ai",
    ]),
    ("Coding Agents & IDEs", [
        "github-copilot--free", "cursor--hobby", "windsurf", "devin--free", "kiro--aws",
        "trae--bytedance", "bolt-new", "lovable", "v0--vercel", "replit--starter", "qoder",
        "kimi-for-coding--moonshot-ai",
    ]),
    ("Audio, Sandboxes & Builders", [
        "deepgram", "assemblyai", "google-colab", "kaggle-notebooks",
        "hugging-face-spaces", "antigravity-cli--google", "figma--starter", "canva--free", "framer--free",
    ]),
]

FOOTER_CAPABILITY_GROUPS = [
    ("Tasks & Modalities", [
        ("free-coding-api", "Coding & Code Gen"),
        ("free-audio-api", "Audio & Voice APIs"),
        ("free-stt-api", "Speech-to-Text (STT)"),
        ("free-tts-api", "Text-to-Speech (TTS)"),
        ("free-whisper-api", "Hosted Whisper Models"),
        ("free-vision-api", "Vision & Multimodal"),
        ("free-reasoning-api", "Reasoning & Chain-of-Thought"),
        ("free-decision-models", "Decision Models (System One)"),
        ("free-long-context-api", "Long Context (128K–1M)"),
    ]),
    ("Access & Setup", [
        ("free-inference-providers", "AI Inference Providers"),
        ("free-inference-api", "Free Inference APIs"),
        ("free-llm-api", "Complete $0 Directory"),
        ("free-llm-api-no-credit-card", "No Credit Card Required"),
        ("free-openai-compatible-api", "OpenAI-Compatible Base URLs"),
        ("free-keyless-api", "Keyless / Anonymous APIs"),
        ("free-trial-credits", "Free Trial Credits ($5–$200)"),
        ("free-cursor-api", "Free Keys for Cursor"),
        ("free-cline-api", "Free Endpoints for Cline"),
        ("free-claude-code-api", "Free Keys for Claude Code"),
    ]),
    ("Flagship Models", [
        ("free-deepseek-v3-api", "DeepSeek-V3"),
        ("free-qwen-coder-api", "Qwen 2.5 Coder"),
        ("free-llama-3-3-70b-api", "Llama 3.3 70B"),
        ("free-gemini-flash-api", "Gemini Flash"),
        ("free-codestral-api", "Mistral Codestral"),
        ("free-glm-4-flash-api", "GLM-4 Flash"),
        ("free-liquid-api", "Liquid LFM"),
        ("free-poolside-api", "Poolside"),
        ("free-inkling-api", "Inkling"),
    ]),
    ("Model Families", [
        ("free-deepseek-api", "DeepSeek (V3/R1)"),
        ("free-llama-api", "Meta Llama"),
        ("free-qwen-api", "Alibaba Qwen"),
        ("free-gemini-api", "Google Gemini"),
        ("free-mistral-api", "Mistral AI"),
        ("free-gemma-api", "Google Gemma"),
        ("free-glm-api", "Zhipu GLM"),
        ("free-nemotron-api", "NVIDIA Nemotron"),
        ("free-cohere-api", "Cohere Command"),
        ("free-muse-spark-api", "Muse Spark"),
    ]),
]

# Backwards compatibility alias
FOOTER_GROUPS = FOOTER_PROVIDER_GROUPS


def footer_nav(verified, include_newsletter=True):
    by_slug = {slug(p["name"]): p for p in ROWS}
    total_models = sum(len(p["models"]) for p in ROWS)

    # 1. Capability Taxonomy (35 slices across 4 columns)
    cap_cols = []
    for label, items in FOOTER_CAPABILITY_GROUPS:
        li_items = "".join(f'<li><a href="/{s}/">{html.escape(title)}</a></li>' for s, title in items)
        cap_cols.append(f'<div class="fcol"><h3>{html.escape(label)}</h3><ul>{li_items}</ul></div>')

    # 2. Complete Provider Taxonomy (41 providers across 4 columns)
    grouped = set()
    prov_cols = []
    for label, slugs in FOOTER_PROVIDER_GROUPS:
        items = []
        for s in slugs:
            p = by_slug.get(s)
            if p:
                grouped.add(s)
                items.append(f'<li><a href="/providers/{s}/">{html.escape(p["name"])}</a></li>')
        if items:
            prov_cols.append(f'<div class="fcol"><h3>{html.escape(label)}</h3><ul>{"".join(items)}</ul></div>')

    # Dynamic fallback: if future providers are added without taxonomy updates, list under Newly Added
    leftovers = [s for s in by_slug if s not in grouped]
    if leftovers:
        items = "".join(f'<li><a href="/providers/{s}/">{html.escape(by_slug[s]["name"])}</a></li>' for s in leftovers)
        prov_cols.append(f'<div class="fcol"><h3>Newly Added</h3><ul>{items}</ul></div>')

    newsletter_html = f"""<section class="newsletter-box">
  <h3>⚡ Free Inference Weekly</h3>
  <p>Curated $0 LLM quotas, newly verified models, and breaking changes drafted every Monday by the Antigravity Agent. Zero spam, unsubscribe in 1 click.</p>
  {NEWSLETTER_FORM_SNIPPET}
</section>""" if include_newsletter else ""

    return f"""{newsletter_html}
<div class="fsection">
  <div class="fheader">
    <h2>Directory by Capability</h2>
    <p>Browse verified $0 inference by modality, access requirement, and model family.</p>
  </div>
  <nav class="fgrid" aria-label="Directory by Capability">
    {"".join(cap_cols)}
  </nav>
</div>

<div class="fsection">
  <div class="fheader">
    <h2>All Verified Providers ({len(ROWS)})</h2>
    <p>Direct access methods: API keys, IDE bundles, and cloud developer sandboxes.</p>
  </div>
  <nav class="fgrid" aria-label="All Verified Providers">
    {"".join(prov_cols)}
  </nav>
</div>

<div class="fbottom">
  <div class="fbottom-links">
    <span class="fbottom-title">Machine & Agent Interfaces:</span>
    <a href="/v1/models">OpenAI API (/v1/models)</a> ·
    <a href="/skill.md">Antigravity Skill (skill.md)</a> ·
    <a href="/llms.txt">Agent Context (llms.txt)</a> ·
    <a href="/llms-full.txt">Full Corpus (llms-full.txt)</a> ·
    <a href="/data/providers.json">JSON Dataset</a> ·
    <a href="/data/schema.json">JSON Schema</a> ·
    <a href="/feed.xml">RSS Feed</a> ·
    <a href="/newsletter/">Weekly Dispatch</a> ·
    <a href="/index.md">Raw Markdown</a> ·
    <a href="/sitemap.xml">Sitemap</a>
  </div>
  <p class="fmeta">{count_noun(len(ROWS), "provider")} · {count_noun(total_models, "model")} · verified {html.escape(verified)}. Limits change without notice — this is an autonomous map, not a contract.</p>
</div>"""


def answer_block():
    total_models = sum(len(p["models"]) for p in ROWS)
    featured_names = [
        "Google AI Studio (Gemini API)",
        "Groq",
        "OpenRouter",
        "NVIDIA NIM (build.nvidia.com)",
        "Cerebras",
    ]
    by_name = {p["name"]: p for p in ROWS if not p.get("dead") and p.get("status") != "deprecated"}
    featured = [by_name[n] for n in featured_names if n in by_name]
    if len(featured) < 5:
        extra = [
            p for p in sorted(by_name.values(), key=lambda r: len(r["models"]), reverse=True)
            if p not in featured and p.get("access_method") == "api_key"
        ]
        featured.extend(extra[: 5 - len(featured)])

    rows_html = []
    for p in featured:
        pslug = slug(p["name"])
        short_name = p["name"].split(" (")[0]
        m_list = [m["name"].replace(":free", "") for m in p["models"][:2]]
        top_str = ", ".join(m_list)
        if len(p["models"]) > 2:
            top_str += f" (+{len(p['models']) - 2} more)"
        limits = provider_limits_summary(p)
        ctx = provider_max_context(p) or "Varies"
        card_str = "Yes (required)" if p.get("card_required") else "No"
        rows_html.append(
            f"""        <tr>
          <td><a href="/providers/{pslug}/"><strong>{html.escape(short_name)}</strong></a></td>
          <td>{html.escape(top_str)}</td>
          <td>{html.escape(limits)}</td>
          <td>{html.escape(ctx)}</td>
          <td>{card_str}</td>
        </tr>"""
        )

    return f"""<section class="answer">
  <h2>Top Free AI Inference Providers & APIs ({YEAR})</h2>
  <p><strong>Free AI inference</strong> enables developers to query production LLMs at $0 cost via OpenAI-compatible REST APIs or developer consoles (most without credit cards; card-verified tiers such as Cerebras are explicitly badged). Top verified providers deliver direct API access or multi-model routing for agentic workflows:</p>
  <div class="table-wrap">
    <table class="answer-table">
      <thead>
        <tr>
          <th>Provider</th>
          <th>Top Models</th>
          <th>Free Limits</th>
          <th>Max Context</th>
          <th>Card Required</th>
        </tr>
      </thead>
      <tbody>
{chr(10).join(rows_html)}
      </tbody>
    </table>
  </div>
  <p class="answer-more">Explore our dedicated slices for <a href="/free-inference-api/">Free Inference API endpoints</a>, <a href="/free-inference-providers/">Free Inference Providers comparison</a>, and <a href="/free-decision-models/">Free Decision Model APIs</a>, or browse all {count_noun(len(ROWS), "provider")} and {count_noun(total_models, "model")} below.</p>
</section>"""


def build_html():
    total_models = sum(len(p["models"]) for p in ROWS)
    provider_count = len(ROWS)
    card_free_provs = [
        p["name"].split(" (")[0]
        for p in ROWS
        if p.get("access_method") == "api_key"
        and p.get("base_url")
        and not p.get("card_required")
        and not p.get("dead")
        and p.get("status") != "deprecated"
    ]
    no_card_summary = ", ".join(card_free_provs[:6]) if card_free_provs else "Google AI Studio, Groq, OpenRouter"
    openai_compat_count = sum(
        1 for p in ROWS
        if p.get("access_method") == "api_key" and p.get("base_url")
        and not p.get("dead") and p.get("status") != "deprecated"
    )

    page_title = f"FreeInference.dev — Free LLM API Directory: {count_noun(total_models, 'Model')}, {count_noun(provider_count, 'Provider')}, Updated {VERIFIED_HUMAN}"
    meta_desc = (f"{count_noun(total_models, 'LLM model')}, {count_noun(provider_count, 'provider')} — an API key, a CLI login, "
                 f"or inference bundled in an IDE. Card-free tiers badged. Last updated: {VERIFIED_HUMAN}.")
    top4 = ", ".join(p["name"] for p in sorted(ROWS, key=lambda r: len(r["models"]), reverse=True)[:4])
    og_desc = (f"{count_noun(total_models, 'LLM model')} across {count_noun(provider_count, 'provider')} (including {top4}). "
               f"OpenAI-compatible endpoints, rate limits, and context windows. Last updated: {VERIFIED_HUMAN}.")

    head_title = html.escape(page_title)
    head_meta = html.escape(meta_desc)
    head_og = html.escape(og_desc)
    data_out = dict(DATA, verified=VERIFIED_MAX, data_version=DATA_VERSION)
    data_json = json.dumps(data_out, ensure_ascii=False, indent=1)
    logos_json = json.dumps({p["name"]: logo_file(slug(p["name"])) for p in ROWS}, ensure_ascii=False)
    verified = html.escape(VERIFIED_MAX)
    website = html.escape(WEBSITE)
    footer = footer_nav(verified)
    answer = answer_block()
    tagline = html.escape(TAGLINE)
    defs = "\n".join(f"<p><strong>{html.escape(k)}</strong> — {html.escape(v)}</p>" for k, v in definitions().items())

    thead = "".join(f"<th><span>{html.escape(c)}</span></th>" for c in COLS)
    body = "".join(row_html(p) for p in ROWS)

    # ponytail: inline gtag when ga_measurement_id set in providers.json; no consent banner (no cookies set by default config)
    ga = gtag()

    ld = json.dumps({
        "@context": "https://schema.org",
        "@graph": [
            {
                "@type": "Dataset",
                "name": TITLE,
                "description": og_desc,
                "url": WEBSITE,
                "dateModified": VERIFIED_MAX,
                "version": DATA_VERSION,
                "distribution": [
                    {"@type": "DataDownload", "encodingFormat": "application/json",
                     "contentUrl": f"{WEBSITE}/data/providers.json"},
                    {"@type": "DataDownload", "encodingFormat": "application/schema+json",
                     "contentUrl": f"{WEBSITE}/data/schema.json"},
                    {"@type": "DataDownload", "encodingFormat": "text/plain",
                     "contentUrl": f"{WEBSITE}/llms.txt"},
                    {"@type": "DataDownload", "encodingFormat": "text/plain",
                     "contentUrl": f"{WEBSITE}/llms-full.txt"},
                ],
                "license": "https://opensource.org/licenses/MIT",
                **({"sameAs": REPO} if REPO else {}),
                "keywords": ["free LLM API", "free inference providers", "free inference api", "rate limits", "AI agents", "OpenAI compatible", "llms.txt"],
                "variableMeasured": ["RPM", "TPM", "RPD", "Context Window", "Daily Token Limits", "Model Pricing"],
                "offers": {
                    "@type": "Offer",
                    "price": "0",
                    "priceCurrency": "USD"
                }
            },
            {
                "@type": "FAQPage",
                "mainEntity": [
                    {
                        "@type": "Question",
                        "name": "What is free AI inference?",
                        "acceptedAnswer": {
                            "@type": "Answer",
                            "text": f"Free AI inference allows developers to run inference on {count_noun(total_models, 'model')} across {count_noun(provider_count, 'verified provider')} at $0 cost via OpenAI-compatible APIs or developer tools, with permanent rate-limited tiers, promotional tiers, and trial credit grants."
                        }
                    },
                    {
                        "@type": "Question",
                        "name": "Which free inference APIs require no credit card?",
                        "acceptedAnswer": {
                            "@type": "Answer",
                            "text": f"Card-free OpenAI-compatible API providers in the verified catalog include {no_card_summary}. Providers requiring credit card verification (such as Cerebras) are explicitly marked with a Card required badge."
                        }
                    },
                    {
                        "@type": "Question",
                        "name": "How many OpenAI-compatible free endpoints are cataloged?",
                        "acceptedAnswer": {
                            "@type": "Answer",
                            "text": f"FreeInference.dev tracks {count_noun(openai_compat_count, 'active callable API provider')} exposing base URLs compatible with the OpenAI SDK, Cursor, Cline, and agent loops via /v1/models."
                        }
                    },
                    {
                        "@type": "Question",
                        "name": "How do I get free OpenAI-compatible API keys?",
                        "acceptedAnswer": {
                            "@type": "Answer",
                            "text": f"Sign up at any verified card-free provider (such as {no_card_summary}), generate a key in their developer console, and swap base_url and api_key in the OpenAI SDK or inspect {WEBSITE}/v1/models."
                        }
                    }
                ]
            }
        ]
    }, ensure_ascii=False)

    return f"""<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{head_title}</title>
<meta name="description" content="{head_meta}">
<meta name="data-version" content="{DATA_VERSION}">
<link rel="canonical" href="{website}/">
<link rel="alternate" type="text/markdown" href="{website}/index.md">
<link rel="alternate" type="text/plain" title="LLM summary" href="{website}/llms.txt">
<link rel="alternate" type="text/plain" title="LLM full corpus" href="{website}/llms-full.txt">

<!-- OpenGraph / Social Metadata -->
<meta property="og:site_name" content="{html.escape(TITLE)}">
<meta property="og:type" content="website">
<meta property="og:url" content="{website}/">
<meta property="og:title" content="{head_title}">
<meta property="og:description" content="{head_og}">
<meta property="og:image" content="{website}/og-image.png">
<meta property="og:image:width" content="1200">
<meta property="og:image:height" content="630">
<meta property="og:updated_time" content="{verified}T00:00:00Z">

<!-- Twitter / X Metadata -->
<meta name="twitter:card" content="summary_large_image">
<meta name="twitter:title" content="{head_title}">
<meta name="twitter:description" content="{head_og}">
<meta name="twitter:image" content="{website}/og-image.png">

{FAVICON_TAGS}
{ga}
{PLAUSIBLE}
{CLARITY}
{TURNSTILE_SCRIPT}
<script type="application/ld+json">{ld}</script>
<link rel="stylesheet" href="/style.css">
</head>
<body>
<div class="wrap">
  <header>
    <h1>Free Inference You Can Build With</h1>
    <p class="tagline">{tagline}</p>
    <span class="meta">verified {verified} · <a href="#about" id="aboutlink">about / contribute</a></span>
  </header>

  {answer}

  <noscript>
    <div class="table-wrap">
      <table><thead><tr>{thead}</tr></thead><tbody>{body}</tbody></table>
    </div>
  </noscript>

  <div id="app" class="layout"></div>

  <footer>
  {footer}
  </footer>
</div>

<div id="about" role="dialog" aria-modal="true">
  <div class="modal">
    <button class="close">close</button>
    <h2>About {html.escape(TITLE)}</h2>
    <p><strong>What is here:</strong> every entry gives you free access to LLM inference you can build
    with. That access comes one of three ways: an <strong>API key</strong> you call directly, a
    <strong>login</strong> to a CLI or tool that carries the model, or inference <strong>bundled</strong>
    inside a coding tool or builder. Each entry states which, because a key isn't always the way in.</p>
    <p>The test for inclusion is whether you can produce an artifact you keep: code, an app, a website,
    a design, an agent, a skill. Converse-only free tiers (ChatGPT, Claude.ai, Gemini app, deepseek.com,
    Grok, Copilot) are excluded on purpose — they don't give you something to build with.</p>
    <p><strong>What counts as free:</strong> strictly $0 to start. Most entries require no credit card;
    providers that require card verification on their free tier (for example, Cerebras) are explicitly badged
    with <code>Card required</code>. Expiring trial credits are flagged as such rather than presented as a
    standing free tier.</p>
    <p>Free takes three canonical shapes here: rate-limited free (forever, throttled — including trial or
    experimental rate-limited tiers), promo free (limited time), and trial credits (one-time or recurring
    grants). Verification uses a nightly 3-route automated engine: structured provider feeds first, live
    <code>/models</code> APIs plus <code>llms.txt</code>/Markdown docs second, and headless Chrome
    inspection where machine endpoints are absent. Rows lagging more than 14 days are flagged stale, and
    potential deprecations require corroboration across runs before quarantine. Limits move without notice —
    this is a map, not a contract.</p>
    <h2>Definitions</h2>
    {defs}
    <h2>Agent access</h2>
    <ul>
      <li>OpenAI-compatible catalog: <a href="/v1/models" rel="noopener">/v1/models</a> (callable active API endpoints)</li>
      <li>Machine data: <a href="data/providers.json" rel="noopener">data/providers.json</a> — validate
      against <a href="data/schema.json" rel="noopener">data/schema.json</a></li>
      <li>Agent summary &amp; corpus: <a href="llms.txt" rel="noopener">llms.txt</a> · <a href="llms-full.txt" rel="noopener">llms-full.txt</a> · <a href="skill.md" rel="noopener">skill.md</a></li>
      <li>WebMCP: Browser-native tools registered via <code>navigator.modelContext</code> (<code>search_models</code>, <code>get_provider</code>, <code>list_providers</code>, <code>compare_models</code>)</li>
      <li>This page and the repo README are generated from that one file — edit the JSON, run
      <code>python3 build.py</code>, done.</li>
    </ul>
    <h2>Contribute</h2>
    <p>Add or correct a row in <code>data/providers.json</code> with a link to your official limits
    page and the date it was verified, then open a PR. Unverifiable rows get rejected.</p>
  </div>
</div>

<script>
const DATA = {data_json};
const LOGOS = {logos_json};
const DEFS = {json.dumps(definitions(), ensure_ascii=False)};
</script>
<script defer src="/app.js"></script>
</body>
</html>
"""


def row_html(p):
    name = html.escape(p["name"])
    tds = "".join(f"<td>{html.escape(str(cell(p, c)))}</td>" for c in COLS[1:])
    return f'<tr><td><a href="{html.escape(p["url"])}" target="_blank" rel="noopener">{name}</a></td>{tds}</tr>'


def slug(name):
    return "".join(c if c.isalnum() else "-" for c in name.lower()).strip("-")


LOGO_DIR = ROOT / "data" / "logos"


def logo_file(s):
    # ponytail: disk truth beats naming convention — logos are stored as {slug}.svg or {slug}--{variant}.svg
    if (LOGO_DIR / f"{s}.svg").exists():
        return f"{s}.svg"
    variant = sorted(LOGO_DIR.glob(f"{s}--*.svg"))
    return variant[0].name if variant else f"{s}.svg"


ACCESS_LABEL = {"api_key": "API key", "login": "Login", "bundled": "Bundled"}
ACCESS_PROSE = {"api_key": "API key", "login": "login", "bundled": "bundled"}

def parse_ctx_val(ctx_str):
    return parse_context_tokens(ctx_str) or 0


def clean_ctx_token(ctx_str):
    return format_context_short(parse_context_tokens(ctx_str))


def generate_provider_descriptions(p, verified_human):
    count = len(p["models"])
    m_count = count_noun(count, "free model")

    # Clean model names: strip :free suffix, parens, and trim
    m_names = []
    for m in p["models"][:3]:
        raw = m["name"].replace(":free", "")
        cleaned = re.sub(r"\(.*?\)", "", raw).strip()
        m_names.append(cleaned if cleaned else raw)

    # Max context
    best_ctx = provider_max_context(p)
    ctx_str = f"up to {best_ctx} context" if best_ctx else ""

    # Card / Billing requirement from typed kernel
    notes_lower = p.get("notes", "").lower()
    card_req = infer_card_required(p)
    if card_req:
        card_long = "credit card required"
        card_short = "card required"
    else:
        card_long = "no credit card required"
        card_short = "no card needed"

    # Protocol & endpoint
    endpoint = p.get("base_url", "")
    if not endpoint:
        url_m = re.search(r"https?://[^\s\),]+", p.get("notes", ""))
        endpoint = url_m.group(0).rstrip(".") if url_m else ""

    if "openai-compatible" in notes_lower and endpoint:
        proto_og = f"OpenAI-compatible endpoint ({endpoint})"
        proto_meta = "OpenAI API"
    elif "openai-compatible" in notes_lower:
        proto_og = "OpenAI-compatible endpoint"
        proto_meta = "OpenAI API"
    elif endpoint:
        proto_og = f"API endpoint ({endpoint})"
        proto_meta = "API key"
    elif p.get("access_method") == "api_key":
        proto_og = "API key access"
        proto_meta = "API key"
    elif p.get("access_method") == "login":
        proto_og = "Web / CLI login access"
        proto_meta = "login access"
    else:
        proto_og = "Bundled app access"
        proto_meta = "bundled"

    # Surface 1: SEO Meta Description (Target: 150-160 chars)
    if count > 1 and m_names:
        models_meta = f"({', '.join(m_names[:2])})"
    elif count == 1 and m_names:
        models_meta = f"({m_names[0]})"
    else:
        models_meta = ""
    parts_meta = [f"{m_count} on {p['name']}"]
    if models_meta:
        parts_meta[0] += f" {models_meta}"
    dtls_meta = [d for d in [proto_meta, ctx_str, card_short] if d]
    meta_desc = f"{parts_meta[0]}. {', '.join(dtls_meta)}. Last updated: {verified_human}."

    # Surface 2: Social & Agent OG Description (Target: 200-260 chars)
    if count > 2:
        models_og = f"including {', '.join(m_names[:2])}, and {m_names[2]}"
    elif count == 2:
        models_og = f"including {m_names[0]} and {m_names[1]}"
    elif count == 1:
        models_og = f"({m_names[0]})"
    else:
        models_og = ""
    parts_og = [f"{m_count} on {p['name']}"]
    if models_og:
        parts_og[0] += f" {models_og}"
    dtls_og = [d for d in [proto_og, ctx_str, card_long] if d]
    og_desc = f"{parts_og[0]}. {', '.join(dtls_og)}. Last updated: {verified_human}."

    # Adaptive clamp if endpoint URL pushed OG beyond 260 chars
    if len(og_desc) > 260 and endpoint:
        proto_og = "OpenAI-compatible endpoint" if "openai-compatible" in notes_lower else "API key access"
        dtls_og = [d for d in [proto_og, ctx_str, card_long] if d]
        og_desc = f"{parts_og[0]}. {', '.join(dtls_og)}. Last updated: {verified_human}."

    return meta_desc, og_desc


def model_row_html(m):
    e = html.escape
    cells = "".join(f"<td>{e(str(m[k]))}</td>" for k in
                    ("name", "cost", "context", "rpm", "tpm", "rpd", "tpd", "verified"))
    return f"<tr>{cells}</tr>"


def build_provider_page(p):
    name = html.escape(p["name"])
    s = slug(p["name"])
    access = p.get("access_method", "api_key")
    access_label = ACCESS_LABEL.get(access, access)
    artifact = html.escape(str(p.get("artifact", "—")))
    free_type = html.escape(p["free_type"])
    p_max = max_verified([p])
    verified = html.escape(p_max)
    footer = footer_nav(verified)
    verified_human = date.fromisoformat(p_max).strftime("%d %b %Y")
    verified_month = date.fromisoformat(p_max).strftime("%b %Y")
    page_url = f"{WEBSITE.rstrip('/')}/providers/{s}/"
    count = len(p["models"])
    title = f"{p['name']} Free Tier: {count_noun(count, 'Model')}, Rate Limits ({verified_month})"
    meta_desc, og_desc = generate_provider_descriptions(p, verified_human)
    docs = html.escape(p.get("docs_url", p["url"]))
    notes = html.escape(p.get("notes", ""))
    notes_html = f"<p>{notes}</p>" if notes else ""
    ga = gtag()
    rows = "\n".join(model_row_html(m) for m in p["models"])

    card_req = infer_card_required(p)
    card_badge = '<span class="badge-card">Card required</span>' if card_req else '<span class="amchip">No card</span>'
    if not card_req:
        card_answer = f"No credit card is required to use {p['name']} free tier."
    else:
        card_answer = f"Credit card verification is required to activate {p['name']} free tier."

    status_msg = provider_status_text(p)
    advisory_html = ""
    if status_msg:
        cls = "advisory-danger" if (p.get("dead") or p.get("status") == "deprecated") else "advisory-warn"
        advisory_html = f'<div class="{cls}">{html.escape(status_msg)}</div>'

    top_models = [m["name"].replace(":free", "") for m in p["models"][:5]]
    top_models_str = ", ".join(top_models)
    sample_m = p["models"][0] if p["models"] else None
    limits_desc = []
    if sample_m:
        if sample_m.get("rpm") and sample_m.get("rpm") != "—":
            limits_desc.append(f"{sample_m['rpm']} RPM")
        if sample_m.get("rpd") and sample_m.get("rpd") != "—":
            limits_desc.append(f"{sample_m['rpd']} RPD")
        if sample_m.get("tpm") and sample_m.get("tpm") != "—":
            limits_desc.append(f"{sample_m['tpm']} TPM")
    limits_summary = f" Limits vary by model (e.g. {sample_m['name']}: {', '.join(limits_desc)})." if (sample_m and limits_desc) else ""

    tier_kind = "free API tier" if access == "api_key" else f"free {ACCESS_PROSE.get(access, access)} tier"
    provider_faqs = [
        {
            "@type": "Question",
            "name": f"Does {p['name']} offer a {tier_kind}?",
            "acceptedAnswer": {
                "@type": "Answer",
                "text": f"Yes, {p['name']} offers a {p.get('free_type', 'free tier')} with {count_noun(count, 'model')} accessible via {access_label}. {card_answer}"
            }
        },
        {
            "@type": "Question",
            "name": f"What models are free on {p['name']}?",
            "acceptedAnswer": {
                "@type": "Answer",
                "text": f"{p['name']} provides free access to {count_noun(count, 'model')}, including {top_models_str}."
            }
        },
        {
            "@type": "Question",
            "name": f"What are the rate limits for {p['name']} free tier?",
            "acceptedAnswer": {
                "@type": "Answer",
                "text": f"Free tier rate limits on {p['name']} depend on the selected model.{limits_summary} Full RPM, TPM, and daily limits are listed in the table above."
            }
        },
        {
            "@type": "Question",
            "name": f"Do I need a credit card for {p['name']}?",
            "acceptedAnswer": {
                "@type": "Answer",
                "text": card_answer
            }
        }
    ]

    ld = json.dumps({
        "@context": "https://schema.org",
        "@graph": [
            {
                "@type": "WebPage",
                "name": title,
                "description": og_desc,
                "dateModified": p["verified"],
                "version": DATA_VERSION,
                "isPartOf": {"@type": "Dataset", "name": TITLE, "url": WEBSITE},
                "about": {"@type": "Thing", "name": p["name"], "url": p["url"]},
            },
            {
                "@type": "FAQPage",
                "mainEntity": provider_faqs
            }
        ]
    }, ensure_ascii=False)
    return f"""<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{html.escape(title)}</title>
<meta name="description" content="{html.escape(meta_desc)}">
<meta name="data-version" content="{DATA_VERSION}">
<link rel="canonical" href="{page_url}">
<link rel="alternate" type="text/markdown" href="{page_url}index.md">

<meta property="og:site_name" content="{html.escape(TITLE)}">
<meta property="og:type" content="website">
<meta property="og:url" content="{page_url}">
<meta property="og:title" content="{html.escape(title)}">
<meta property="og:description" content="{html.escape(og_desc)}">
<meta property="og:image" content="{WEBSITE}/og-image.png">
<meta property="og:image:width" content="1200">
<meta property="og:image:height" content="630">
<meta property="og:updated_time" content="{verified}T00:00:00Z">

<meta name="twitter:card" content="summary_large_image">
<meta name="twitter:title" content="{html.escape(title)}">
<meta name="twitter:description" content="{html.escape(og_desc)}">
<meta name="twitter:image" content="{WEBSITE}/og-image.png">

{FAVICON_TAGS}
{PLAUSIBLE}
{CLARITY}
{ga}
{TURNSTILE_SCRIPT}
<script type="application/ld+json">{ld}</script>
<link rel="stylesheet" href="/style.css">
</head>
<body>
<div class="wrap">
  <header>
    <div class="provider-title-row">
      <img src="/logos/{logo_file(s)}" class="provider-logo" alt="{name} logo" width="36" height="36" onerror="this.style.display='none'">
      <h1>{name}</h1>
      {card_badge}
    </div>
    <p class="tagline">{free_type} · {access_label} · {artifact} · Last updated: {verified_human}</p>
    <span class="meta"><a href="/">← directory</a> · <a href="/v1/models">/v1/models</a> · <a href="{REPO}">github</a></span>
  </header>

  {advisory_html}
  <p><strong>{html.escape(og_desc)}</strong></p>
  {notes_html}
  <p>Source: <a href="{docs}" target="_blank" rel="noopener">{docs}</a> · Last updated: {verified_human}</p>

  <div class="table-wrap"><table>
    <thead><tr><th>Model</th><th>Cost</th><th>Context</th><th>RPM</th><th>TPM</th><th>RPD</th><th>Day tokens</th><th>Verified</th></tr></thead>
    <tbody>
{rows}
    </tbody>
  </table></div>

  {'' if not any(m.get('modality') == 'decision' for m in p['models']) else '<p>Decision models on this provider: <a href="/free-decision-models/">free decision model APIs &amp; System One endpoints</a></p>'}
  <p>Machine-readable: <a href="/data/{s}.json">/data/{s}.json</a> · <a href="/providers/{s}/index.md">Markdown</a></p>
  <p><a href="/">← back to the directory</a></p>

  <footer>
  {footer}
  </footer>
</div>
</body>
</html>
"""


def build_provider_md(p):
    s = slug(p["name"])
    access = p.get("access_method", "api_key")
    access_label = ACCESS_LABEL.get(access, access)
    p_max = max_verified([p])
    verified_human = date.fromisoformat(p_max).strftime("%d %b %Y")
    meta_desc, og_desc = generate_provider_descriptions(p, verified_human)
    card_note = "Card required" if infer_card_required(p) else "No credit card required"
    lines = [
        f"# {p['name']}",
        "",
        f"{p['free_type']} · {access_label} · {card_note} · {p.get('artifact', '—')} · Last updated: {verified_human}",
        "",
    ]
    status_msg = provider_status_text(p)
    if status_msg:
        lines.extend([f"> Advisory: {status_msg}", ""])
    lines.extend([
        og_desc,
        "",
    ])
    if p.get("notes"):
        lines.extend([p["notes"], ""])
    lines.extend([
        f"Source: {p.get('docs_url', p['url'])} · Last updated: {verified_human}",
        "",
        "| Model | Cost | Context | RPM | TPM | RPD | Day tokens | Verified |",
        "| --- | --- | --- | --- | --- | --- | --- | --- |",
    ])
    for m in p["models"]:
        cells = " | ".join(str(m[k]).replace("|", "\\|") for k in
                           ("name", "cost", "context", "rpm", "tpm", "rpd", "tpd", "verified"))
        lines.append(f"| {cells} |")
    if any(m.get("modality") == "decision" for m in p["models"]):
        lines += ["", "Decision models on this provider: /free-decision-models/"]
    lines += [
        "",
        f"Machine-readable: /data/{s}.json",
        "",
        f"Numbers cross-checked against official feeds, APIs, and docs as of {p_max}. Limits change without notice — this is a map, not a contract.",
    ]
    return "\n".join(lines) + "\n"


def build_index_md():
    site = WEBSITE.rstrip("/")
    md = build_readme()
    md = md.replace(f"{TAGLINE}\n", f"{TAGLINE}\n\n{AGENT_WARNING}\n", 1)
    md = md.replace("](data/providers.json)", f"]({site}/data/providers.json)")
    if REPO:
        md = md.replace("](CONTRIBUTING.md)", f"]({REPO.rstrip('/')}/blob/main/CONTRIBUTING.md)")
    return md


DECISION_EXPLAINER_HTML = """<section class="explainer">
  <h2>What is a decision model?</h2>
  <p>A decision model (System One / Decisions API) does not generate text. You send one shared <code>state</code> — text, JSON, or multimodal input — plus a map of typed <code>questions</code>: <code>noul</code> (yes/no probability), <code>choice</code> (pick one option), and <code>score</code> (rubric rating). It returns a calibrated probability and confidence per question with zero output tokens. One request can evaluate up to a thousand independent questions in a single prefill pass, which makes decision models cheaper and faster than prompting a chat model for routing, classification, policy checks, or rubrics.</p>
  <p>Every free route below uses a dedicated decision endpoint rather than <code>/chat/completions</code>: the Gemini Decisions API for Gemini Decision 1 &amp; 2, <code>/api/v1/decisions</code> (alias <code>/systemone</code>) on OpenRouter and NVIDIA NIM, Workers AI <code>/ai/run</code> for Cloudflare Clef, and <code>/v1/systemone</code> on System Duo.</p>
  <pre class="code-box"><code class="language-bash"># Gemini Decisions API (Google AI Studio free tier)
curl -X POST https://generativelanguage.googleapis.com/v1beta/decisions \\
  -H "x-goog-api-key: $GEMINI_API_KEY" \\
  -H "Content-Type: application/json" \\
  -d '{"model":"gemini-decision-2","input":"Customer message: I was charged twice for my subscription. Can you refund the duplicate charge?","questions":{"needs_refund":{"type":"noul","instructions":"Is the customer asking for a billing refund?"}}}'

# Decisions API (OpenRouter free :free rows)
curl -X POST https://openrouter.ai/api/v1/decisions \\
  -H "Authorization: Bearer $OPENROUTER_API_KEY" \\
  -H "Content-Type: application/json" \\
  -d '{"model":"perplexity/pplx-decider-v1.3:free","state":"Ticket: checkout fails with error 500 for every customer.","questions":{"priority":{"type":"choice","instructions":"What priority should this ticket get?","criteria":{"low":"Cosmetic issue","high":"Production outage"}}}}'</code></pre>
</section>"""

DECISION_EXPLAINER_MD = """## What is a decision model?

A decision model (System One / Decisions API) does not generate text. You send one shared `state` — text, JSON, or multimodal input — plus a map of typed `questions`: `noul` (yes/no probability), `choice` (pick one option), and `score` (rubric rating). It returns a calibrated probability and confidence per question with zero output tokens. One request can evaluate up to a thousand independent questions in a single prefill pass.

Every free route below uses a dedicated decision endpoint rather than `/chat/completions`: the Gemini Decisions API for Gemini Decision 1 & 2, `/api/v1/decisions` (alias `/systemone`) on OpenRouter and NVIDIA NIM, Workers AI `/ai/run` for Cloudflare Clef, and `/v1/systemone` on System Duo.

```bash
# Gemini Decisions API (Google AI Studio free tier)
curl -X POST https://generativelanguage.googleapis.com/v1beta/decisions \\
  -H "x-goog-api-key: $GEMINI_API_KEY" \\
  -H "Content-Type: application/json" \\
  -d '{"model":"gemini-decision-2","input":"Customer message: I was charged twice for my subscription. Can you refund the duplicate charge?","questions":{"needs_refund":{"type":"noul","instructions":"Is the customer asking for a billing refund?"}}}'

# Decisions API (OpenRouter free :free rows)
curl -X POST https://openrouter.ai/api/v1/decisions \\
  -H "Authorization: Bearer $OPENROUTER_API_KEY" \\
  -H "Content-Type: application/json" \\
  -d '{"model":"perplexity/pplx-decider-v1.3:free","state":"Ticket: checkout fails with error 500 for every customer.","questions":{"priority":{"type":"choice","instructions":"What priority should this ticket get?","criteria":{"low":"Cosmetic issue","high":"Production outage"}}}}'
```"""

DECISION_FOOTNOTE_HTML = """<aside class="decision-footnote" style="background:#f8fafc;border:1px solid #e2e8f0;border-left:4px solid #64748b;padding:12px 16px;margin:20px 0;border-radius:4px;font-size:14px;line-height:1.55;">
  <p style="margin:0 0 6px;"><strong>Trial-credit only — not free tiers, so not listed above:</strong></p>
  <ul style="margin:0;padding-left:18px;">
    <li>Microsoft Decision 1.1 via Azure: needs a $200 / 30-day free-account credit; first-party Foundry models only, and trial subscriptions sit in quota tier 0.</li>
    <li>AWS Bedrock: reachable only through the $200 Free Tier credits — AWS deducts Bedrock activity charges from Free Tier credits.</li>
    <li>Google Vertex AI: the $300 Vertex credit cannot be spent on the Gemini platform since 16 Nov 2026.</li>
    <li>Inception Mercury Decide: its API ends 28 Dec 2026.</li>
  </ul>
</aside>"""

DECISION_FOOTNOTE_MD = """## Trial-credit only (not free tiers)

These decision models are reachable only with expiring trial credits, so they are not listed above:

- **Microsoft Decision 1.1 via Azure** — needs a $200 / 30-day free-account credit; first-party Foundry models only, and trial subscriptions sit in quota tier 0.
- **AWS Bedrock** — reachable only through the $200 Free Tier credits; AWS deducts Bedrock activity charges from Free Tier credits.
- **Google Vertex AI** — the $300 Vertex credit cannot be spent on the Gemini platform since 16 Nov 2026.
- **Inception Mercury Decide** — its API ends 28 Dec 2026."""

_DECISION_ENDPOINTS = {
    "Google AI Studio (Gemini API)": "POST /v1beta/decisions",
    "OpenRouter": "POST /api/v1/decisions",
    "NVIDIA NIM (build.nvidia.com)": "POST /v1/systemone",
    "System Duo": "POST /v1/systemone",
    "OpenCode Zen": "POST /inference/systemone/v1/systemone",
    "Braintrust": "built-in jev (not via gateway)",
    "OVHcloud AI Endpoints": "base /v1 (see docs)",
    "Liquid AI": "console.liquid.ai (see docs)",
    "AMD Developer Cloud": "cloud.amd.com/api/v1 (see docs)",
}


def decision_endpoint(p, m):
    if p["name"] == "Cloudflare Workers AI":
        return f"/ai/run/{m['name']}"
    return _DECISION_ENDPOINTS.get(p["name"], p.get("base_url") or "—")


FREE_PAGES_CONFIG = {
    "free-deepseek-api": {
        "title": f"Free DeepSeek API — $0 Endpoints, Rate Limits & Keys ({YEAR})",
        "h1": "Free DeepSeek API Endpoints & Rate Limits",
        "bluf": "Free DeepSeek API access is available via OpenCode Zen (DeepSeek V4.1 Flash Free), SiliconFlow (DeepSeek-V3 & R1), DeepInfra, and Cloudflare Workers AI without credit cards.",
        "desc": "Directory of free DeepSeek API endpoints. Rate limits, context windows, and base URLs for DeepSeek V3/V4/R1 without credit card.",
        "filter": lambda p, m: "deepseek" in m["name"].lower() or "deepseek" in p["name"].lower(),
        "tool_snippet": {
            "base_url": "https://api.deepinfra.com/v1/openai",
            "model": "deepseek-ai/DeepSeek-V3.1",
            "provider": "DeepInfra",
            "notes": "OpenAI-compatible base URL for free DeepSeek-V3.1 inference via DeepInfra trial credits."
        }
    },
    "free-glm-api": {
        "title": f"Free GLM API — $0 Zhipu Endpoints, Rate Limits & Keys ({YEAR})",
        "h1": "Free GLM API Endpoints & Rate Limits",
        "bluf": "Free GLM API inference is provided directly by Z.AI (Zhipu BigModel) with GLM-4.7-Flash, GLM-4.5-Flash, and GLM-4.6V-Flash, as well as OpenCode Zen, DeepInfra, and Kilo Gateway with OpenAI-compatible endpoints.",
        "desc": "Free GLM API directory. Rate limits, context windows, and base URLs for GLM-4.7-Flash, GLM-5.x, and GLM-4.6V without paying subscription fees.",
        "filter": lambda p, m: "glm" in m["name"].lower() or "zhipu" in p["name"].lower() or "z.ai" in p["name"].lower(),
        "tool_snippet": {
            "base_url": "https://open.bigmodel.cn/api/paas/v4/",
            "model": "GLM-4.7-Flash",
            "provider": "Z.AI (Zhipu)",
            "notes": "OpenAI-compatible endpoint for free GLM-4.7-Flash inference."
        }
    },
    "free-qwen-api": {
        "title": f"Free Qwen API — $0 Alibaba Qwen Endpoints & Rate Limits ({YEAR})",
        "h1": "Free Qwen API Endpoints & Rate Limits",
        "bluf": "Free Qwen API inference is available through Groq (Qwen 3.8 27B at ultra-high speed), Cerebras ($5 card-verified trial), DeepInfra, and SiliconFlow with standard OpenAI compatibility.",
        "desc": "Compare free Qwen API providers. Rate limits, context windows, and token quotas for Qwen 3.8, Qwen 2.5 Coder, and 72B open models.",
        "filter": lambda p, m: "qwen" in m["name"].lower(),
        "tool_snippet": {
            "base_url": "https://api.groq.com/openai/v1",
            "model": "qwen/qwen3.8-27b",
            "provider": "Groq",
            "notes": "Sub-second latency Qwen 3.8 27B inference via Groq LPU."
        }
    },
    "free-llama-api": {
        "title": f"Free Llama API — $0 Meta Llama 3.3 Endpoints & Limits ({YEAR})",
        "h1": "Free Llama API Endpoints & Rate Limits",
        "bluf": "Free Llama API access is hosted by Groq (Llama 3.3 70B & 3.1 8B), Cloudflare Workers AI, and NVIDIA NIM with zero credit card required.",
        "desc": "Directory of free Meta Llama API endpoints. Rate limits and context windows for Llama 3.3 70B, Llama 3.1 8B, and Guard models.",
        "filter": lambda p, m: "llama" in m["name"].lower(),
        "tool_snippet": {
            "base_url": "https://api.groq.com/openai/v1",
            "model": "llama-3.3-70b-versatile",
            "provider": "Groq",
            "notes": "Ultra-fast Llama 3.3 70B inference on Groq LPU."
        }
    },
    "free-gemini-api": {
        "title": f"Free Gemini API — Google AI Studio Endpoints & Limits ({YEAR})",
        "h1": "Free Gemini API Endpoints & Rate Limits",
        "bluf": "Google AI Studio provides free models (including Gemini 3.5 Flash-Lite and 3.1 Flash-Lite at 500 RPD, plus Gemma 4 open-weight models at 14.4K RPD) with up to 1M context windows and an official OpenAI-compatible endpoint.",
        "desc": "Complete reference for Google AI Studio free Gemini API tier. Verified RPM, TPM, RPD, and 1M context limits across all Gemini models.",
        "filter": lambda p, m: "gemini" in m["name"].lower() or "google ai studio" in p["name"].lower(),
        "tool_snippet": {
            "base_url": "https://generativelanguage.googleapis.com/v1beta/openai/",
            "model": "gemini-3.5-flash-lite",
            "provider": "Google AI Studio (Gemini API)",
            "notes": "Official Google AI Studio OpenAI-compatible endpoint with 1M context."
        }
    },
    "free-mistral-api": {
        "title": f"Free Mistral API — $0 Codestral & Small Endpoints ({YEAR})",
        "h1": "Free Mistral API Endpoints & Rate Limits",
        "bluf": "Mistral La Plateforme offers rate-limited Experiment API access for Codestral, Mistral Small, and Open Mistral Nemo alongside NVIDIA NIM and ModelScope.",
        "desc": "Directory of free Mistral API keys. Rate limits and token allowances for codestral-latest, mistral-small-latest, and open-mistral-nemo.",
        "filter": lambda p, m: "mistral" in m["name"].lower() or "codestral" in m["name"].lower() or "mistral" in p["name"].lower(),
        "tool_snippet": {
            "base_url": "https://api.mistral.ai/v1",
            "model": "codestral-latest",
            "provider": "Mistral La Plateforme",
            "notes": "Codestral endpoint on Mistral La Plateforme Experiment tier."
        }
    },
    "free-muse-spark-api": {
        "title": f"Free Muse Spark API — $0 Alternatives & Status ({YEAR})",
        "h1": "Free Muse Spark API Endpoints & Rate Limits",
        "bluf": "Meta Muse Spark free contributor weights are currently unlisted on verified $0 gateways. Active 500K–1M+ context free alternatives on OpenRouter and Google AI Studio are listed below.",
        "desc": "Free Muse Spark API status and verified 1M-context $0 alternative endpoints.",
        "filter": lambda p, m: "muse-spark" in m["name"].lower() or ("muse" in m["name"].lower() and "spark" in m["name"].lower()),
        "fallback_filter": lambda p, m: p.get("access_method") == "api_key" and bool(p.get("base_url")) and (m.get("context_tokens") or 0) >= 500000 and m.get("modality") in CHAT_CAPABLE_MODALITIES,
        "upstream_notice": "Meta Muse Spark models are currently unavailable on verified free inference gateways. The table below lists verified active 500K–1M+ context $0 alternatives.",
        "tool_snippet": {
            "base_url": "https://openrouter.ai/api/v1",
            "model": "baidu/ernie-5.5-flash-preview:free",
            "provider": "OpenRouter",
            "notes": "Active 1M-context alternative model on OpenRouter free tier."
        }
    },
    "free-nemotron-api": {
        "title": f"Free Nemotron API — NVIDIA Nemotron Endpoints & Limits ({YEAR})",
        "h1": "Free Nemotron API Endpoints & Rate Limits",
        "bluf": "Free Nemotron API models—including Nemotron 3 Ultra, 3.5 Lightning, and Super-VL—are available on OpenRouter (1M context), Kilo Gateway, and NVIDIA NIM.",
        "desc": "Compare free NVIDIA Nemotron API providers. Verified rate limits and context windows for Nemotron 3 Ultra, Lightning, and Super-VL.",
        "filter": lambda p, m: "nemotron" in m["name"].lower(),
        "tool_snippet": {
            "base_url": "https://openrouter.ai/api/v1",
            "model": "nvidia/nemotron-3.5-super-vl:free",
            "provider": "OpenRouter",
            "notes": "NVIDIA Nemotron 3.5 Super-VL with 1M context window on OpenRouter."
        }
    },
    "free-gemma-api": {
        "title": f"Free Gemma API — Google Gemma Endpoints & Rate Limits ({YEAR})",
        "h1": "Free Gemma API Endpoints & Rate Limits",
        "bluf": "Google Gemma open-weight models (including Gemma 4 26B and 31B with 256K context) are accessible for free on Google AI Studio and NVIDIA NIM with zero credit card required.",
        "desc": "Free Google Gemma API directory. Rate limits, context windows, and base URLs for Gemma 4 31B, 26B, and Gemma 3 models.",
        "filter": lambda p, m: "gemma" in m["name"].lower() and not p.get("dead") and p.get("status") != "deprecated",
        "tool_snippet": {
            "base_url": "https://generativelanguage.googleapis.com/v1beta/openai/",
            "model": "gemma-4-31b-it",
            "provider": "Google AI Studio (Gemini API)",
            "notes": "Google Gemma 4 31B instruction-tuned model on Google AI Studio."
        }
    },
    "free-cohere-api": {
        "title": f"Free Cohere API — Command A, Command R+ & North Mini ({YEAR})",
        "h1": "Free Cohere API Endpoints & Rate Limits",
        "bluf": "Cohere provides free trial API access across Command A, Command A Reasoning, Command R+, and North Mini Code with zero credit card required.",
        "desc": "Free Cohere API key options. Rate limits and endpoints for Command R+, Command A, and North Mini Code models.",
        "filter": lambda p, m: "cohere" in m["name"].lower() or "cohere" in p["name"].lower(),
        "tool_snippet": {
            "base_url": "https://api.cohere.com/v1",
            "model": "Command A+",
            "provider": "Cohere",
            "notes": "Cohere free trial API tier (1,000 calls/month, no credit card)."
        }
    },
    "free-liquid-api": {
        "title": f"Free Liquid API — LFM Models & Rate Limits ({YEAR})",
        "h1": "Free Liquid API Endpoints & Rate Limits",
        "bluf": "Liquid AI Liquid Foundation Models (including LFM 3 1.7B with 256K context) are available free on OpenRouter (20 RPM), Kilo Gateway, and Liquid AI.",
        "desc": "Free Liquid AI LFM API directory. Rate limits, context windows, and base URLs for Liquid Foundation Models.",
        "filter": lambda p, m: "liquid" in m["name"].lower() or "lfm" in m["name"].lower() or "liquid" in p["name"].lower(),
        "tool_snippet": {
            "base_url": "https://openrouter.ai/api/v1",
            "model": "liquid/lfm-3-1.7b:free",
            "provider": "OpenRouter",
            "notes": "Liquid AI LFM 3 1.7B model on OpenRouter free tier."
        }
    },
    "free-poolside-api": {
        "title": f"Free Poolside API — Laguna Models & Limits ({YEAR})",
        "h1": "Free Poolside API Endpoints & Rate Limits",
        "bluf": "Poolside Laguna XS 2.1 code models are available on NVIDIA NIM and Speka free tiers without requiring a credit card.",
        "desc": "Free Poolside API endpoints. Rate limits, context windows, and base URLs for Laguna XS 2.1 code models.",
        "filter": lambda p, m: "poolside" in m["name"].lower() or "laguna" in m["name"].lower(),
        "tool_snippet": {
            "base_url": "https://integrate.api.nvidia.com/v1",
            "model": "poolside/laguna-xs-2.1",
            "provider": "NVIDIA NIM (build.nvidia.com)",
            "notes": "Poolside Laguna XS 2.1 model on NVIDIA NIM."
        }
    },
    "free-inkling-api": {
        "title": f"Free Inkling API — Thinking Machines Reasoning Models ({YEAR})",
        "h1": "Free Inkling API Endpoints & Rate Limits",
        "bluf": "Thinking Machines Inkling 2 Small Free is available on OpenCode Zen alongside alternative $0 reasoning models on OpenRouter and SiliconFlow.",
        "desc": "Free Inkling reasoning API directory. Verified endpoints, rate limits, and reasoning alternatives.",
        "filter": lambda p, m: "inkling" in m["name"].lower() or "thinkingmachines" in m["name"].lower(),
        "fallback_filter": lambda p, m: m.get("modality") == "reasoning" and p.get("access_method") == "api_key" and bool(p.get("base_url")),
        "upstream_notice": "Thinking Machines Inkling availability varies across gateways; active $0 reasoning models are shown below.",
        "tool_snippet": {
            "base_url": "https://opencode.ai/inference/openai/v1",
            "model": "Inkling 2 Small Free",
            "provider": "OpenCode Zen",
            "notes": "Verified free Inkling reasoning model on OpenCode Zen."
        }
    },
    "free-deepseek-v3-api": {
        "title": f"Free DeepSeek-V3 API — $0 Endpoints & Rate Limits ({YEAR})",
        "h1": "Free DeepSeek-V3 API Endpoints & Rate Limits",
        "bluf": "Free DeepSeek-V3 and V3.1 API access is live on DeepInfra, SiliconFlow, and Kiro without requiring a paid subscription.",
        "desc": "Free DeepSeek-V3 API directory. Rate limits, context windows, and base URLs for DeepSeek-V3 and V3.1 without credit card.",
        "filter": lambda p, m: "deepseek" in m["name"].lower() and any(v in m["name"].lower() for v in ["v3", "3.1", "3.2"]),
        "tool_snippet": {
            "base_url": "https://api.deepinfra.com/v1/openai",
            "model": "deepseek-ai/DeepSeek-V3.1",
            "provider": "DeepInfra",
            "notes": "Direct OpenAI-compatible base URL for free DeepSeek-V3.1 inference via DeepInfra."
        }
    },
    "free-qwen-coder-api": {
        "title": f"Free Qwen Coder API — Coding Models & Rate Limits ({YEAR})",
        "h1": "Free Qwen Coder API Endpoints & Rate Limits",
        "bluf": "Qwen Coder models (Qwen3 Coder Next, Qwen2.5-Coder-32B-Instruct, Qwen3-Coder-30B) are available via Synap by Linkrra, SiliconFlow, ModelScope, InferX, and Kiro.",
        "desc": "Free Qwen Coder API directory. Compare rate limits, context windows, and providers offering free Qwen code generation models.",
        "filter": lambda p, m: "qwen" in m["name"].lower() and ("coder" in m["name"].lower() or m.get("modality") == "code"),
        "tool_snippet": {
            "base_url": "https://synap402.com/v1",
            "model": "qwen3-coder-30b",
            "provider": "Synap by Linkrra",
            "notes": "Fast Qwen3 Coder 30B inference with no credit card required."
        }
    },
    "free-llama-3-3-70b-api": {
        "title": f"Free Llama 3.3 70B API — $0 Endpoints & Limits ({YEAR})",
        "h1": "Free Llama 3.3 70B API Endpoints & Rate Limits",
        "bluf": "Meta Llama 3.3 70B Instruct is available free on Groq (131K context, 1,000 RPD), Cloudflare Workers AI, and Speka with OpenAI-compatible endpoints.",
        "desc": "Free Meta Llama 3.3 70B API endpoints. Verified rate limits, context windows, and setup guides without credit card.",
        "filter": lambda p, m: "llama" in m["name"].lower() and ("70b" in m["name"].lower() or "3.3" in m["name"].lower()),
        "tool_snippet": {
            "base_url": "https://api.groq.com/openai/v1",
            "model": "llama-3.3-70b-versatile",
            "provider": "Groq",
            "notes": "High-throughput Llama 3.3 70B Versatile on Groq LPU."
        }
    },
    "free-gemini-flash-api": {
        "title": f"Free Gemini Flash API — 1M Context & Rate Limits ({YEAR})",
        "h1": "Free Gemini Flash API Endpoints & Rate Limits",
        "bluf": "Gemini 3.5 Flash-Lite, 3.1 Flash-Lite, and 3.5 Flash provide up to 1,024K token context windows completely free via Google AI Studio API and OpenAI base URL.",
        "desc": "Free Gemini Flash API directory. Compare rate limits, 1M context windows, and base URLs across all Gemini Flash versions.",
        "filter": lambda p, m: "gemini" in m["name"].lower() and "flash" in m["name"].lower(),
        "tool_snippet": {
            "base_url": "https://generativelanguage.googleapis.com/v1beta/openai/",
            "model": "gemini-3.5-flash-lite",
            "provider": "Google AI Studio (Gemini API)",
            "notes": "Official Google AI Studio OpenAI-compatible endpoint with 1024K context."
        }
    },
    "free-codestral-api": {
        "title": f"Free Codestral API — Mistral Code Model & Limits ({YEAR})",
        "h1": "Free Codestral API Endpoints & Rate Limits",
        "bluf": "Mistral Codestral (codestral-latest) is available on Mistral La Plateforme with 256K context, 30 RPM, and 300K TPM.",
        "desc": "Free Mistral Codestral API key setup. Rate limits, token quotas, and base URLs for coding tasks.",
        "filter": lambda p, m: "codestral" in m["name"].lower(),
        "tool_snippet": {
            "base_url": "https://api.mistral.ai/v1",
            "model": "codestral-latest",
            "provider": "Mistral La Plateforme",
            "notes": "Codestral endpoint with 256K context on Mistral La Plateforme."
        }
    },
    "free-glm-4-flash-api": {
        "title": f"Free GLM-4 Flash API — Fast $0 Endpoints & Limits ({YEAR})",
        "h1": "Free GLM-4 Flash API Endpoints & Rate Limits",
        "bluf": "Z.AI provides GLM-4.7-Flash and GLM-4.5-Flash completely free with up to 203K context, fast inference speeds, and an OpenAI-compatible base URL.",
        "desc": "Free GLM-4 Flash API endpoints. Rate limits, context windows, and OpenAI-compatible base URL configuration for Z.AI.",
        "filter": lambda p, m: "glm-4" in m["name"].lower() and "flash" in m["name"].lower(),
        "tool_snippet": {
            "base_url": "https://open.bigmodel.cn/api/paas/v4/",
            "model": "GLM-4.7-Flash",
            "provider": "Z.AI (Zhipu)",
            "notes": "OpenAI-compatible endpoint for free GLM-4.7-Flash inference."
        }
    },
    "free-inference-providers": {
        "title": f"Free AI Inference Providers — $0 Host Comparison ({YEAR})",
        "h1": "Free AI & LLM Inference Providers",
        "bluf": "Directory comparing verified zero-cost AI inference providers, hardware accelerators, and API gateways. Filtered to active callable API tiers by rate limits and context windows.",
        "desc": "Compare free AI and LLM inference providers. Verified rate limits, context windows, and base URLs for Google AI Studio, Groq, OpenRouter, NVIDIA NIM, and DeepInfra.",
        "filter": lambda p, m: p.get("access_method") == "api_key" and not p.get("dead") and p.get("status") != "deprecated" and m.get("modality") in CHAT_CAPABLE_MODALITIES,
        "tool_snippet": {
            "base_url": "https://api.groq.com/openai/v1",
            "model": "llama-3.3-70b-versatile",
            "provider": "Groq",
            "notes": "Ultra-fast zero-cost inference provider with 131K context window."
        }
    },
    "free-inference-api": {
        "title": f"Free Inference API — $0 OpenAI-Compatible Endpoints ({YEAR})",
        "h1": "Free Inference APIs & Endpoints",
        "bluf": "Verified free inference APIs supporting OpenAI-compatible chat completions. Direct developer keys with transparent credit-card badges, sub-second latency, and drop-in SDK base URLs.",
        "desc": "Directory of verified free inference APIs. Drop-in OpenAI-compatible endpoints, rate limits, and cURL examples for Groq, Google AI Studio, OpenRouter, and NVIDIA NIM.",
        "filter": lambda p, m: bool(p.get("base_url")) and p.get("access_method") == "api_key" and not p.get("dead") and p.get("status") != "deprecated" and m.get("modality") in CHAT_CAPABLE_MODALITIES,
        "tool_snippet": {
            "base_url": "https://api.groq.com/openai/v1",
            "model": "llama-3.3-70b-versatile",
            "provider": "Groq",
            "notes": "Drop-in OpenAI-compatible inference API with ultra-low latency LPU throughput."
        }
    },
    "free-llm-api": {
        "title": f"Free LLM API Directory — All $0 Developer Endpoints ({YEAR})",
        "h1": "Free LLM API Directory: Complete $0 Endpoints",
        "bluf": "Directory of verified LLM providers offering direct, free chat and reasoning API keys for developers with zero subscription.",
        "desc": "Complete directory of free LLM APIs for developers. Compare rate limits, tokens per minute, daily caps, and context windows across all active API providers.",
        "filter": lambda p, m: p.get("access_method") == "api_key" and bool(p.get("base_url")) and not p.get("dead") and p.get("status") != "deprecated" and m.get("modality") in CHAT_CAPABLE_MODALITIES,
        "tool_snippet": {
            "base_url": "https://api.groq.com/openai/v1",
            "model": "qwen/qwen3.8-27b",
            "provider": "Groq",
            "notes": "Direct, card-free LLM API key with sub-second response times."
        }
    },
    "free-llm-api-no-credit-card": {
        "title": f"Free LLM API Without Credit Card — No Subscription Required ({YEAR})",
        "h1": "Free LLM APIs Requiring No Credit Card or Subscription",
        "bluf": "Verified LLM providers offering permanently free API keys with zero credit card and no paid subscription required at signup, including Google AI Studio, Groq, OpenRouter, and Z.AI.",
        "desc": "Verified free LLM APIs requiring no credit card or subscription at signup. Rate limits, context windows, and base URLs for card-free inference providers.",
        "filter": lambda p, m: p.get("access_method") == "api_key" and bool(p.get("base_url")) and not p.get("card_required") and "Trial" not in p.get("free_type", "") and not p.get("dead") and p.get("status") != "deprecated" and m.get("modality") in CHAT_CAPABLE_MODALITIES,
        "tool_snippet": {
            "base_url": "https://api.groq.com/openai/v1",
            "model": "qwen/qwen3.8-27b",
            "provider": "Groq",
            "notes": "Card-free, instant developer key setup."
        }
    },
    "free-openai-compatible-api": {
        "title": f"Free OpenAI-Compatible API — Base URLs & Drop-in Keys ({YEAR})",
        "h1": "Free OpenAI-Compatible API Endpoints & Base URLs",
        "bluf": "Verified free providers supporting the OpenAI /v1/chat/completions specification. Swap base_url and api_key directly in the OpenAI SDK, LangChain, LiteLLM, or Cursor.",
        "desc": "Free OpenAI-compatible API base URLs. Drop-in endpoints for Groq, Google AI Studio, OpenRouter, DeepInfra, and Z.AI with code examples.",
        "filter": lambda p, m: bool(p.get("base_url")) and p.get("access_method") == "api_key" and not p.get("dead") and p.get("status") != "deprecated" and m.get("modality") in CHAT_CAPABLE_MODALITIES,
        "tool_snippet": {
            "base_url": "https://generativelanguage.googleapis.com/v1beta/openai/",
            "model": "gemini-3.5-flash-lite",
            "provider": "Google AI Studio (Gemini API)",
            "notes": "Universal drop-in OpenAI-compatible endpoint with 1024K context window."
        }
    },
    "free-keyless-api": {
        "title": f"Free Keyless LLM API — Anonymous & Zero-Auth Endpoints ({YEAR})",
        "h1": "Free Keyless LLM APIs: Zero Authentication Required",
        "bluf": "Keyless inference endpoints require no API key or account signup, rate-limited by IP on OVHcloud AI Endpoints.",
        "desc": "Zero-auth and keyless LLM API endpoints. Test LLMs without accounts or signup using anonymous IP-limited endpoints on OVHcloud AI Endpoints.",
        "filter": lambda p, m: not p.get("dead") and p.get("status") != "deprecated" and ("keyless" in p.get("notes", "").lower() or "anonymous" in p.get("notes", "").lower() or "keyless" in m["name"].lower()),
        "tool_snippet": {
            "base_url": "https://endpoints.ai.cloud.ovh.net/v1",
            "model": "Olala-v1.0-translate",
            "provider": "OVHcloud AI Endpoints",
            "notes": "Anonymous IP-based rate limiting (2 req/min per IP) without mandatory signup."
        }
    },
    "free-trial-credits": {
        "title": f"Free LLM Trial Credits — $1 to $200 Developer Credits ({YEAR})",
        "h1": "Free LLM API Trial Credits & Grants",
        "bluf": "High-throughput cloud and audio providers offering free trial credits ($1–$200) for testing, including NVIDIA NIM, DeepInfra, Deepgram, AssemblyAI, and Cerebras (card required).",
        "desc": "Free LLM trial credits and developer grants. Compare trial credit amounts, card requirements, and throughput on DeepInfra, NVIDIA NIM, and Cerebras.",
        "filter": lambda p, m: "Trial" in p.get("free_type", "") and not p.get("dead") and p.get("status") != "deprecated",
        "tool_snippet": {
            "base_url": "https://api.deepinfra.com/v1/openai",
            "model": "deepseek-ai/DeepSeek-V3.1",
            "provider": "DeepInfra",
            "notes": "Free sign-up trial credits with OpenAI-compatible API base URL and no card required."
        }
    },
    "free-coding-api": {
        "title": f"Free Coding LLM API — Code Generation Models & Limits ({YEAR})",
        "h1": "Free Coding LLM APIs & Code Generation Models",
        "bluf": "Free APIs specialized for code generation, refactoring, and agentic workflows, featuring Codestral, Qwen Coder, StarCoder2, Laguna, and MiMo-V2.6-Flash.",
        "desc": "Best free coding LLM APIs. Rate limits, context windows, and base URLs for Codestral, Qwen Coder, and code-specialized models.",
        "filter": lambda p, m: p.get("access_method") == "api_key" and not p.get("dead") and p.get("status") != "deprecated" and (m.get("modality") == "code" or any(w in m["name"].lower() for w in ["code", "coder", "codestral", "devstral", "starcoder", "laguna", "mimo"])),
        "tool_snippet": {
            "base_url": "https://api.mistral.ai/v1",
            "model": "codestral-latest",
            "provider": "Mistral La Plateforme",
            "notes": "Dedicated code generation model with 256K context window."
        }
    },
    "free-vision-api": {
        "title": f"Free Vision LLM API — Multimodal Image & Text Models ({YEAR})",
        "h1": "Free Vision & Multimodal LLM APIs",
        "bluf": "Free vision APIs supporting image understanding, OCR, and document analysis, including Nemotron 3.5 Super-VL, GLM-4.6V-Flash, and DeepSeek-VL2.",
        "desc": "Free vision LLM API directory. Rate limits and multimodal endpoints for Vision, VL, Omni, and GLM-4.6V models.",
        "filter": lambda p, m: not p.get("dead") and p.get("status") != "deprecated" and (m.get("modality") == "vision" or any(w in m["name"].lower() for w in ["vision", "vl", "omni", "4.6v"])),
        "tool_snippet": {
            "base_url": "https://openrouter.ai/api/v1",
            "model": "nvidia/nemotron-3.5-super-vl:free",
            "provider": "OpenRouter",
            "notes": "Multimodal vision and language inference with 1M context on OpenRouter."
        }
    },
    "free-reasoning-api": {
        "title": f"Free Reasoning LLM API — Chain-of-Thought Models ({YEAR})",
        "h1": "Free Reasoning & Chain-of-Thought LLM APIs",
        "bluf": "Free reasoning APIs offering extended thinking and step-by-step verification, featuring DeepSeek-R1, DeepSeek-R1-Distill-Qwen-32B, Command A Reasoning, and Inkling 2 Small Free.",
        "desc": "Free reasoning and thinking LLM APIs. Rate limits, context windows, and base URLs for DeepSeek R1, QwQ, and Inkling reasoning models.",
        "filter": lambda p, m: not p.get("dead") and p.get("status") != "deprecated" and (m.get("modality") == "reasoning" or any(w in m["name"].lower() for w in ["reasoning", "qwq", "inkling"]) or "-r1" in m["name"].lower()),
        "tool_snippet": {
            "base_url": "https://opencode.ai/inference/openai/v1",
            "model": "Inkling 2 Small Free",
            "provider": "OpenCode Zen",
            "notes": "Verified active reasoning model on OpenCode Zen."
        }
    },
    "free-long-context-api": {
        "title": f"Free Long-Context LLM API — 128K to 1M Token Windows ({YEAR})",
        "h1": "Free Long-Context LLM APIs (128K to 1M+ Tokens)",
        "bluf": "Free LLM APIs supporting massive context windows from 128,000 to 1,000,000+ tokens for large-codebase analysis and document synthesis.",
        "desc": "Directory of free long-context LLM APIs. Compare 128K, 256K, and 1,000,000+ token context window providers and rate limits.",
        "filter": lambda p, m: (m.get("context_tokens") or 0) >= 128000 and not p.get("dead") and p.get("status") != "deprecated",
        "tool_snippet": {
            "base_url": "https://generativelanguage.googleapis.com/v1beta/openai/",
            "model": "gemini-3.5-flash-lite",
            "provider": "Google AI Studio (Gemini API)",
            "notes": "1,024K token context window on Google AI Studio free tier."
        }
    },
    "free-cursor-api": {
        "title": f"Free API Keys for Cursor — OpenAI Base URLs & Setup ({YEAR})",
        "h1": "Free API Keys for Cursor: OpenAI-Compatible Setup",
        "bluf": "Connect free high-speed LLM APIs directly to Cursor IDE using custom OpenAI Base URLs. Works with Groq, Google AI Studio, OpenRouter, and DeepInfra with zero fees.",
        "desc": "How to get free API keys for Cursor IDE. Step-by-step OpenAI base URL override instructions and verified active models.",
        "filter": lambda p, m: bool(p.get("base_url")) and p.get("access_method") == "api_key" and not p.get("dead") and p.get("status") != "deprecated" and m.get("modality") in CHAT_CAPABLE_MODALITIES,
        "tool_snippet": {
            "base_url": "https://api.groq.com/openai/v1",
            "model": "qwen/qwen3.8-27b",
            "provider": "Groq",
            "notes": "In Cursor Settings → Models → OpenAI API Key → Override OpenAI Base URL, paste this URL."
        }
    },
    "free-cline-api": {
        "title": f"Free API Keys for Cline & Roo Code — Endpoints & Setup ({YEAR})",
        "h1": "Free API Endpoints for Cline & Roo Code",
        "bluf": "Configure Cline and Roo Code autonomous coding agents using free OpenAI-compatible endpoints or Google AI Studio keys without paying Anthropic or OpenAI API fees.",
        "desc": "Use free LLM APIs in Cline and Roo Code. Configure OpenAI-compatible providers, set custom base URLs, and choose optimal free coding models.",
        "filter": lambda p, m: bool(p.get("base_url")) and p.get("access_method") == "api_key" and not p.get("dead") and p.get("status") != "deprecated" and m.get("modality") in CHAT_CAPABLE_MODALITIES,
        "tool_snippet": {
            "base_url": "https://generativelanguage.googleapis.com/v1beta/openai/",
            "model": "gemini-3.5-flash-lite",
            "provider": "Google AI Studio (Gemini API)",
            "notes": "In Cline settings, select OpenAI Compatible provider and enter this base URL."
        }
    },
    "free-claude-code-api": {
        "title": f"Free API Keys for Claude Code — Compatible Providers ({YEAR})",
        "h1": "Free API Keys & Endpoints for Claude Code CLI",
        "bluf": "Free endpoints compatible with Claude Code CLI and agent harnesses via OpenAI-compatible proxy layers, Google Gemini adapters, or Groq fast inference.",
        "desc": "How to run Claude Code CLI with free LLM endpoints. Compatible providers, proxy setup, and verified rate limits.",
        "filter": lambda p, m: bool(p.get("base_url")) and p.get("access_method") == "api_key" and not p.get("dead") and p.get("status") != "deprecated" and m.get("modality") in CHAT_CAPABLE_MODALITIES,
        "tool_snippet": {
            "base_url": "https://api.groq.com/openai/v1",
            "model": "qwen/qwen3.8-27b",
            "provider": "Groq",
            "notes": "Use with Claude Code CLI proxy wrappers or compatible agent frameworks."
        }
    },
    "free-stt-api": {
        "title": f"Free Speech-to-Text API — $0 Audio Transcription ({YEAR})",
        "h1": "Free Speech-to-Text (STT) APIs & Audio Transcription",
        "bluf": "Free speech-to-text API endpoints for audio transcription, including Groq (Whisper Large v3 & Turbo at 2,000 requests/day), Deepgram ($200 credits), and AssemblyAI ($50 credits) with zero credit card required.",
        "desc": "Free speech-to-text API directory. Compare rate limits, audio size limits, and base URLs for Whisper, Nova-3, and Universal models without paid subscriptions.",
        "filter": lambda p, m: not p.get("dead") and p.get("status") != "deprecated" and (m.get("modality") == "stt" or any(w in m["name"].lower() for w in ["whisper", "nova", "universal", "conformer", "stt"])),
        "snippet_kind": "stt",
        "tool_snippet": {
            "base_url": "https://api.groq.com/openai/v1",
            "model": "whisper-large-v3-turbo",
            "provider": "Groq",
            "notes": "Hosted Whisper Large v3 Turbo on Groq LPU with 2,000 requests/day free."
        }
    },
    "free-tts-api": {
        "title": f"Free Text-to-Speech API — $0 Voice Synthesis ({YEAR})",
        "h1": "Free Text-to-Speech (TTS) APIs & Voice Synthesis",
        "bluf": "Free text-to-speech API endpoints for voice synthesis and voice agents, including Groq (CanopyLabs Orpheus) and Deepgram (Aura) with generous free allowances and no credit card required.",
        "desc": "Free text-to-speech API directory. Compare rate limits, audio quotas, and endpoints for Orpheus and Aura voice synthesis.",
        "filter": lambda p, m: not p.get("dead") and p.get("status") != "deprecated" and (m.get("modality") == "tts" or any(w in m["name"].lower() for w in ["orpheus", "aura", "tts"])),
        "snippet_kind": "tts",
        "tool_snippet": {
            "base_url": "https://api.groq.com/openai/v1",
            "model": "canopylabs/orpheus-v1-english",
            "provider": "Groq",
            "notes": "Text-to-speech audio synthesis with Orpheus on Groq."
        }
    },
    "free-whisper-api": {
        "title": f"Free Whisper API — $0 Hosted OpenAI Whisper Endpoints ({YEAR})",
        "h1": "Free Hosted Whisper API Endpoints & Rate Limits",
        "bluf": "Free hosted OpenAI Whisper API endpoints for high-throughput speech transcription, including Groq (Whisper Large v3 & Turbo at 2,000 RPD) and Cloudflare Workers AI with zero credit card.",
        "desc": "Free hosted Whisper API endpoints. Compare audio limits, time-to-first-token, and request quotas for Whisper Large v3 on Groq and Cloudflare.",
        "filter": lambda p, m: "whisper" in m["name"].lower() and not p.get("dead") and p.get("status") != "deprecated",
        "snippet_kind": "stt",
        "tool_snippet": {
            "base_url": "https://api.groq.com/openai/v1",
            "model": "whisper-large-v3-turbo",
            "provider": "Groq",
            "notes": "Fastest hosted Whisper Large v3 Turbo transcription endpoint."
        }
    },
    "free-audio-api": {
        "title": f"Free Audio AI API — $0 Speech-to-Text & Voice Synthesis ({YEAR})",
        "h1": "Free Audio & Voice Inference APIs",
        "bluf": "Complete directory of verified free audio inference APIs covering Speech-to-Text (STT) and Text-to-Speech (TTS) across Groq, Deepgram, AssemblyAI, and Cloudflare Workers AI.",
        "desc": "Directory of free audio AI APIs. Compare free quotas, audio minutes, and endpoints for Whisper, Orpheus, Nova, and Aura.",
        "filter": lambda p, m: not p.get("dead") and p.get("status") != "deprecated" and (m.get("modality") in ("stt", "tts") or any(w in m["name"].lower() for w in ["whisper", "orpheus", "nova", "aura", "universal", "conformer", "stt", "tts", "audio"])),
        "snippet_kind": "stt",
        "tool_snippet": {
            "base_url": "https://api.groq.com/openai/v1",
            "model": "whisper-large-v3-turbo",
            "provider": "Groq",
            "notes": "Unified audio speech recognition (plus Orpheus TTS on the same OpenAI-compatible API)."
        }
    },
    "free-decision-models": {
        "title": f"Free Decision Model API — $0 System One Endpoints ({YEAR})",
        "h1": "Free Decision Model APIs & System One Endpoints",
        "bluf": "Decision models take a state plus typed questions (noul, choice, score) and return calibrated probabilities with zero output tokens. Free routes include Google AI Studio (Gemini Decision 1 & 2), OpenRouter :free rows, Cloudflare Workers AI Clef, NVIDIA NIM Nemotron Decision, System Duo Mobius, OpenCode Zen Jev, Braintrust Jev, Liquid AI d1, and OVHcloud clef-flash.",
        "desc": "Free decision model (System One / Decisions API) endpoints. Rate limits, context windows, and base URLs for Gemini Decision, Clef, Nemotron Decision, Jev, Mobius, and Perplexity Decider.",
        "filter": lambda p, m: not p.get("dead") and p.get("status") != "deprecated" and m.get("modality") == "decision",
        "show_endpoints": True,
        "skip_quick_connect": True,
        "explainer_html": DECISION_EXPLAINER_HTML,
        "explainer_md": DECISION_EXPLAINER_MD,
        "footnote_html": DECISION_FOOTNOTE_HTML,
        "footnote_md": DECISION_FOOTNOTE_MD,
    }
}


def free_model_row_html(p, m, endpoint=None):
    e = html.escape
    pslug = slug(p["name"])
    p_link = f'<a href="/providers/{pslug}/" class="prov-link"><img src="/logos/{logo_file(pslug)}" class="prow-logo" width="16" height="16" alt="" onerror="this.style.display=\'none\'"> {e(p["name"])}</a>'
    cells = [
        f"<td><strong>{e(str(m['name']))}</strong></td>",
        f"<td>{p_link}</td>",
    ]
    if endpoint is not None:
        cells.append(f"<td><code>{e(str(endpoint))}</code></td>")
    cells += [
        f"<td>{e(str(m['cost']))}</td>",
        f"<td>{e(str(m['context']))}</td>",
        f"<td>{e(str(m['rpm']))}</td>",
        f"<td>{e(str(m['tpm']))}</td>",
        f"<td>{e(str(m['rpd']))}</td>",
        f"<td>{e(str(m['tpd']))}</td>",
        f"<td>{e(str(m['verified']))}</td>",
    ]
    return f"<tr>{''.join(cells)}</tr>"


def free_model_row_md(p, m, endpoint=None):
    p_link = f"[{p['name']}](/providers/{slug(p['name'])}/)"
    vals = [m["name"], p_link]
    if endpoint is not None:
        vals.append(endpoint)
    vals += [m["cost"], m["context"], m["rpm"], m["tpm"], m["rpd"], m["tpd"], m["verified"]]
    return "| " + " | ".join(str(v).replace("|", "\\|") for v in vals) + " |"


def free_answer_block(cfg, matched):
    bluf = cfg["bluf"]
    prov_count = len(set(p["name"] for p, _ in matched))
    model_count = len(matched)
    seen = set()
    top_provs = []
    for p, _ in matched:
        if p["name"] not in seen:
            seen.add(p["name"])
            top_provs.append(p)
            if len(top_provs) == 4:
                break
    takeaways = []
    for p in top_provs:
        p_models = [m["name"] for p_m, m in matched if p_m["name"] == p["name"]]
        models_str = ", ".join(p_models[:2])
        if len(p_models) > 2:
            models_str += f" (+{len(p_models)-2} more)"
        takeaways.append(f'<li><strong><a href="/providers/{slug(p["name"])}/">{html.escape(p["name"])}</a>:</strong> {html.escape(p["free_type"])} — {html.escape(models_str)}</li>')
    return f"""<section class="answer">
  <h2>Quick Answer</h2>
  <p>{html.escape(bluf)}</p>
  <ul>
    {"".join(takeaways)}
  </ul>
  <p class="answer-more">Total available in this directory: {count_noun(prov_count, 'provider')}, {count_noun(model_count, 'model')}. Verified limits below.</p>
</section>"""


def free_footer_nav(verified):
    return footer_nav(verified, include_newsletter=True)


_SLICE_TOPICS = {
    "free-claude-code-api": "Claude Code CLI",
    "free-cline-api": "Cline & Roo Code",
    "free-coding-api": "coding LLM",
    "free-cursor-api": "Cursor IDE",
    "free-inference-providers": "AI inference",
    "free-keyless-api": "keyless LLM",
    "free-llm-api-no-credit-card": "no-credit-card LLM",
    "free-long-context-api": "long-context (128K–1M) LLM",
    "free-openai-compatible-api": "OpenAI-compatible LLM",
    "free-stt-api": "speech-to-text (STT)",
    "free-decision-models": "decision",
    "free-trial-credits": "trial-credit LLM",
    "free-tts-api": "text-to-speech (TTS)",
}


def generate_slice_descriptions(cfg, matched, verified_human, slug_key="", is_fallback=False):
    prov_count = len(set(p["name"] for p, _ in matched))
    model_count = len(matched)

    top_p = []
    for p, _ in matched:
        p_name = p["name"].split(" (")[0]
        if p_name not in top_p:
            top_p.append(p_name)
            if len(top_p) == 3:
                break

    if slug_key in _SLICE_TOPICS:
        topic = _SLICE_TOPICS[slug_key]
    else:
        topic = cfg["h1"]
        for prefix in ["Free ", "Zero-Cost ", "Hosted "]:
            if topic.startswith(prefix):
                topic = topic[len(prefix):]
        for suffix in [" Endpoints & Rate Limits", " Models", " Free Tier", " Models & Inference", " APIs & Endpoints", " Directory: Complete $0 Endpoints", ": Complete $0 Endpoints", " APIs", " Endpoints"]:
            if topic.endswith(suffix):
                topic = topic[:-len(suffix)]
                break
        topic = topic.replace(" APIs", "").replace(" API", "").strip()
        topic = re.sub(r"\s+", " ", topic).strip()

    top_two = ", ".join(top_p[:2])
    p_noun = count_noun(prov_count, "provider")
    noun_phrase = "free alternative model" if is_fallback else f"free {topic} model"
    m_noun = count_noun(model_count, noun_phrase)

    # Surface 1: SEO Meta Description (Target: 140-160 chars)
    meta_desc = f"{m_noun} across {p_noun} ({top_two}). $0 endpoints, rate limits & keys. Last updated: {verified_human}."

    # Surface 2: Social & Agent OG Description (Target: 200-260 chars)
    provs_og = ", ".join(top_p[:-1]) + f", and {top_p[-1]}" if len(top_p) > 2 else " and ".join(top_p)
    og_desc = f"{m_noun} across {p_noun} including {provs_og}. Verified rate limits, context windows, and endpoints. Last updated: {verified_human}."

    return meta_desc, og_desc


def resolve_slice_snippet(cfg, matched):
    ts = dict(cfg.get("tool_snippet", {})) if cfg.get("tool_snippet") else {}
    by_name = {p["name"]: p for p in ROWS}
    cur_prov = by_name.get(ts.get("provider", ""))
    valid_current = bool(
        cur_prov
        and cur_prov.get("base_url")
        and not cur_prov.get("dead")
        and cur_prov.get("status") != "deprecated"
        and any(m["name"] == ts.get("model") for m in cur_prov.get("models", []))
    )
    if valid_current:
        ts["base_url"] = cur_prov["base_url"]
        return ts
    for p, m in matched:
        if p.get("access_method") == "api_key" and p.get("base_url") and not p.get("card_required") and not p.get("dead") and p.get("status") != "deprecated":
            return {
                "base_url": p["base_url"],
                "model": m["name"],
                "provider": p["name"],
                "notes": ts.get("notes") or f"Verified free endpoint on {p['name']} (no credit card required).",
            }
    for p, m in matched:
        if p.get("access_method") == "api_key" and p.get("base_url") and not p.get("dead") and p.get("status") != "deprecated":
            return {
                "base_url": p["base_url"],
                "model": m["name"],
                "provider": p["name"],
                "notes": ts.get("notes") or f"Verified free endpoint on {p['name']}.",
            }
    return None


def _snippet_code_blocks(ts, kind):
    b_url = ts["base_url"].rstrip("/")
    m_name = ts["model"]
    p_name = ts["provider"]
    if kind == "stt":
        py = (
            "from openai import OpenAI\n\n"
            f'client = OpenAI(\n    base_url="{ts["base_url"]}",\n    api_key="your-api-key",  # from {p_name}\n)\n\n'
            'with open("audio.mp3", "rb") as audio_file:\n'
            f'    transcript = client.audio.transcriptions.create(\n        model="{m_name}",\n        file=audio_file,\n    )\n'
            "print(transcript.text)"
        )
        sh = (
            f'curl -X POST "{b_url}/audio/transcriptions" \\\n'
            '  -H "Authorization: Bearer $API_KEY" \\\n'
            f'  -F "model={m_name}" \\\n'
            '  -F "file=@audio.mp3"'
        )
    elif kind == "tts":
        py = (
            "from openai import OpenAI\n\n"
            f'client = OpenAI(\n    base_url="{ts["base_url"]}",\n    api_key="your-api-key",  # from {p_name}\n)\n\n'
            f'speech = client.audio.speech.create(\n    model="{m_name}",\n    voice="tara",\n    input="Hello from FreeInference!",\n)\n'
            'speech.write_to_file("output.wav")'
        )
        sh = (
            f'curl -X POST "{b_url}/audio/speech" \\\n'
            '  -H "Content-Type: application/json" \\\n'
            '  -H "Authorization: Bearer $API_KEY" \\\n'
            "  -d '{\n"
            f'    "model": "{m_name}",\n'
            '    "voice": "tara",\n'
            '    "input": "Hello from FreeInference!"\n'
            "  }' --output output.wav"
        )
    else:
        py = (
            "from openai import OpenAI\n\n"
            f'client = OpenAI(\n    base_url="{ts["base_url"]}",\n    api_key="your-api-key",  # from {p_name}\n)\n\n'
            f'response = client.chat.completions.create(\n    model="{m_name}",\n    messages=[{{"role": "user", "content": "Hello!"}}],\n)\n'
            "print(response.choices[0].message.content)"
        )
        sh = (
            f'curl -X POST "{b_url}/chat/completions" \\\n'
            '  -H "Content-Type: application/json" \\\n'
            '  -H "Authorization: Bearer $API_KEY" \\\n'
            "  -d '{\n"
            f'    "model": "{m_name}",\n'
            '    "messages": [{"role": "user", "content": "Hello!"}]\n'
            "  }'"
        )
    return py, sh


def build_free_page(slug_key, cfg):
    matched = [(p, m) for p in ROWS for m in p["models"] if cfg["filter"](p, m)]
    is_fallback = False
    if not matched:
        is_fallback = True
        fb_fn = cfg.get("fallback_filter")
        if fb_fn:
            matched = [(p, m) for p in ROWS for m in p["models"] if fb_fn(p, m)]
        if not matched:
            matched = [(p, m) for p in ROWS for m in p["models"] if any(k in m["name"].lower() for k in ["reasoning", "r1", "flash", "nemotron"])][:5]

    title = cfg["title"]
    h1 = cfg["h1"]
    page_url = f"{WEBSITE}/{slug_key}/"
    prov_count = len(set(p["name"] for p, _ in matched))
    model_count = len(matched)
    max_p = max_verified([p for p, _ in matched])
    verified = html.escape(max_p)
    verified_human = date.fromisoformat(max_p).strftime("%d %b %Y")
    meta_desc, og_desc = generate_slice_descriptions(cfg, matched, verified_human, slug_key=slug_key, is_fallback=is_fallback)
    tagline_status = " (recommended alternatives)" if is_fallback else ""
    tagline = f"{count_noun(prov_count, 'provider')} · {count_noun(model_count, 'model')}{tagline_status} · Last updated: {verified_human}"
    answer = free_answer_block(cfg, matched)
    footer = free_footer_nav(verified)
    notice_html = ""
    if is_fallback:
        custom_notice = cfg.get("upstream_notice", "Models for this category are currently unlisted or paid-only on upstream provider free tiers. The table below lists verified active $0 alternative models.")
        notice_html = f"""<aside class="upstream-notice" style="background:#fff3cd;border:1px solid #ffeeba;border-left:4px solid #ffc107;padding:12px 16px;margin:16px 0;border-radius:4px;">
  <p style="margin:0;color:#856404;font-size:14px;line-height:1.5;"><strong>⚠️ Upstream Status Notice:</strong> {html.escape(custom_notice)}</p>
</aside>"""
    explainer_html = cfg.get("explainer_html", "")
    footnote_html = cfg.get("footnote_html", "")
    show_endpoints = bool(cfg.get("show_endpoints"))
    endpoint_th = '<th scope="col">Endpoint</th>' if show_endpoints else ""
    quick_connect_html = ""
    ts = None if cfg.get("skip_quick_connect") else resolve_slice_snippet(cfg, matched)
    if ts:
        b_url = html.escape(ts["base_url"])
        m_name = html.escape(ts["model"])
        p_name = html.escape(ts["provider"])
        p_slug = slug(ts["provider"])
        notes = html.escape(ts.get("notes", ""))
        py_code, sh_code = _snippet_code_blocks(ts, cfg.get("snippet_kind", "chat"))
        quick_connect_html = f"""<section class="quick-connect">
  <h2>⚡ Quick Connect</h2>
  <p>{notes}</p>
  <div class="code-box"><code><strong>Base URL:</strong> {b_url}<br>
<strong>Model:</strong> {m_name}<br>
<strong>Provider:</strong> <a href="/providers/{p_slug}/">{p_name}</a></code></div>
  <p><strong>Python (OpenAI SDK):</strong></p>
  <pre class="code-box"><code class="language-python">{html.escape(py_code)}</code></pre>
  <p><strong>cURL (Terminal / Shell):</strong></p>
  <pre class="code-box"><code class="language-bash">{html.escape(sh_code)}</code></pre>
</section>"""
    rows_html = "\n".join(
        free_model_row_html(p, m, endpoint=decision_endpoint(p, m) if show_endpoints else None)
        for p, m in matched
    )
    ga = gtag()
    ld = json.dumps({
        "@context": "https://schema.org",
        "@graph": [
            {
                "@type": "CollectionPage",
                "name": title,
                "description": og_desc,
                "url": page_url,
                "dateModified": max_p,
                "version": DATA_VERSION,
                "isPartOf": {"@type": "Dataset", "name": TITLE, "url": WEBSITE},
                "isAccessibleForFree": True,
                "offers": {
                    "@type": "Offer",
                    "price": "0",
                    "priceCurrency": "USD"
                }
            },
            {
                "@type": "FAQPage",
                "mainEntity": [
                    {
                        "@type": "Question",
                        "name": f"How do I access {h1}?",
                        "acceptedAnswer": {
                            "@type": "Answer",
                            "text": cfg["bluf"]
                        }
                    }
                ]
            }
        ]
    }, ensure_ascii=False)
    return f"""<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{html.escape(title)}</title>
<meta name="description" content="{html.escape(meta_desc)}">
<meta name="data-version" content="{DATA_VERSION}">
<link rel="canonical" href="{page_url}">
<link rel="alternate" type="text/markdown" href="{page_url}index.md">

<meta property="og:site_name" content="{html.escape(TITLE)}">
<meta property="og:type" content="website">
<meta property="og:url" content="{page_url}">
<meta property="og:title" content="{html.escape(title)}">
<meta property="og:description" content="{html.escape(og_desc)}">
<meta property="og:image" content="{WEBSITE}/og-image.png">
<meta property="og:image:width" content="1200">
<meta property="og:image:height" content="630">
<meta property="og:updated_time" content="{verified}T00:00:00Z">

<meta name="twitter:card" content="summary_large_image">
<meta name="twitter:title" content="{html.escape(title)}">
<meta name="twitter:description" content="{html.escape(og_desc)}">
<meta name="twitter:image" content="{WEBSITE}/og-image.png">

{FAVICON_TAGS}
{ga}
{PLAUSIBLE}
{CLARITY}
{TURNSTILE_SCRIPT}
<script type="application/ld+json">{ld}</script>
<link rel="stylesheet" href="/style.css">
</head>
<body>
<div class="wrap">
  <header>
    <h1>{html.escape(h1)}</h1>
    <p class="tagline">{tagline}</p>
    <span class="meta"><a href="/">← directory</a> · <a href="/v1/models">/v1/models</a> · <a href="{REPO}">github</a></span>
  </header>

  {answer}

  {notice_html}

  {explainer_html}

  {quick_connect_html}

  <section class="models">
    <h2>{'Rate Limits &amp; Recommended Free Alternatives' if is_fallback else 'Rate Limits &amp; Model Inventory'}</h2>
    <div class="table-wrap"><table aria-label="{html.escape(h1)} rate limits and models">
      <thead><tr><th scope="col">Model</th><th scope="col">Provider</th>{endpoint_th}<th scope="col">Cost</th><th scope="col">Context</th><th scope="col">RPM</th><th scope="col">TPM</th><th scope="col">RPD</th><th scope="col">Day tokens</th><th scope="col">Verified</th></tr></thead>
      <tbody>
{rows_html}
      </tbody>
    </table></div>
  </section>

  {footnote_html}

  <p>Machine-readable: <a href="{page_url}index.md">Markdown Twin</a> · <a href="/data/providers.json">providers.json</a> · <a href="/sitemap.xml">sitemap.xml</a></p>
  <p><a href="/">← back to the full directory</a></p>

  <footer>
  {footer}
  </footer>
</div>
</body>
</html>
"""


def build_free_md(slug_key, cfg):
    matched = [(p, m) for p in ROWS for m in p["models"] if cfg["filter"](p, m)]
    is_fallback = False
    if not matched:
        is_fallback = True
        fb_fn = cfg.get("fallback_filter")
        if fb_fn:
            matched = [(p, m) for p in ROWS for m in p["models"] if fb_fn(p, m)]
        if not matched:
            matched = [(p, m) for p in ROWS for m in p["models"] if any(k in m["name"].lower() for k in ["reasoning", "r1", "flash", "nemotron"])][:5]

    h1 = cfg["h1"]
    bluf = cfg["bluf"]
    page_url = f"{WEBSITE}/{slug_key}/"
    prov_count = len(set(p["name"] for p, _ in matched))
    model_count = len(matched)
    max_p = max_verified([p for p, _ in matched])
    verified_human = date.fromisoformat(max_p).strftime("%d %b %Y")
    meta_desc, og_desc = generate_slice_descriptions(cfg, matched, verified_human, slug_key=slug_key, is_fallback=is_fallback)
    tagline_status = " (recommended alternatives)" if is_fallback else ""
    lines = [
        f"# {h1}",
        "",
        f"> {count_noun(prov_count, 'provider')} · {count_noun(model_count, 'model')}{tagline_status} · Last updated: {verified_human}",
        "",
    ]
    if is_fallback:
        custom_notice = cfg.get("upstream_notice", "Models for this category are currently unlisted or paid-only on upstream provider free tiers. The table below lists verified active $0 alternative models.")
        lines += [
            f"> ⚠️ **Upstream Status Notice:** {custom_notice}",
            "",
        ]
    lines += [
        "## Quick Answer",
        "",
        og_desc,
        "",
        bluf,
        "",
    ]
    if cfg.get("explainer_md"):
        lines += [cfg["explainer_md"], ""]
    ts = None if cfg.get("skip_quick_connect") else resolve_slice_snippet(cfg, matched)
    if ts:
        py_code, sh_code = _snippet_code_blocks(ts, cfg.get("snippet_kind", "chat"))
        lines += [
            "## Quick Connect",
            "",
            ts.get("notes", ""),
            "",
            f"- **Base URL:** `{ts['base_url']}`",
            f"- **Model:** `{ts['model']}`",
            f"- **Provider:** [{ts['provider']}](/providers/{slug(ts['provider'])}/)",
            "",
            "### Python (OpenAI SDK)",
            "",
            "```python",
            py_code,
            "```",
            "",
            "### cURL (Terminal / Shell)",
            "",
            "```bash",
            sh_code,
            "```",
            "",
        ]
    show_endpoints = bool(cfg.get("show_endpoints"))
    lines += [
        "## Rate Limits & Recommended Free Alternatives" if is_fallback else "## Rate Limits & Model Inventory",
        "",
        "| Model | Provider | Endpoint | Cost | Context | RPM | TPM | RPD | Day tokens | Verified |" if show_endpoints
        else "| Model | Provider | Cost | Context | RPM | TPM | RPD | Day tokens | Verified |",
        "| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |" if show_endpoints
        else "| --- | --- | --- | --- | --- | --- | --- | --- | --- |",
    ]
    for p, m in matched:
        lines.append(free_model_row_md(p, m, endpoint=decision_endpoint(p, m) if show_endpoints else None))
    if cfg.get("footnote_md"):
        lines += ["", cfg["footnote_md"]]
    lines += [
        "",
        f"Web page: {page_url}",
        "Machine-readable JSON: /data/providers.json",
        "Agent summary: /llms.txt",
        "",
        f"Numbers cross-checked against official feeds, APIs, and docs as of {max_p}. Limits change without notice — this is a map, not a contract.",
    ]
    return "\n".join(lines) + "\n"


def build_404():
    return f"""<!doctype html>
<html lang="en"><head><meta charset="utf-8"><title>404 — {html.escape(TITLE)}</title>
<meta name="robots" content="noindex">
<style>body{{font:16px/1.5 -apple-system,sans-serif;margin:0;display:grid;place-items:center;min-height:100vh;color:#1a1a1a}}a{{color:inherit}}</style></head>
<body><div><h1>404</h1><p>No such page. <a href="/">Back to the catalog.</a></p></div></body></html>
"""


def copy_static_assets(dist):
    import shutil
    src_dir = ROOT / "data" / "logos"
    if src_dir.exists():
        dst_dir = dist / "logos"
        dst_dir.mkdir(parents=True, exist_ok=True)
        for f in src_dir.glob("*.svg"):
            shutil.copy2(f, dst_dir / f.name)
    static_dir = ROOT / "static"
    if static_dir.exists():
        for f in static_dir.glob("*"):
            if f.is_file():
                shutil.copy2(f, dist / f.name)


def build_favicon(dist):
    # Happy Hues #17: Navy #001858, Teal #8bd3dd, Pink #f582ae
    svg_content = """<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 32 32" width="32" height="32">
  <rect width="32" height="32" rx="6" fill="#001858"/>
  <path d="M17 4 L9 17 L15 17 L13 28 L23 14 L17 14 Z" fill="url(#bolt-grad)"/>
  <defs>
    <linearGradient id="bolt-grad" x1="0" y1="0" x2="0" y2="1">
      <stop offset="0%" stop-color="#8bd3dd"/>
      <stop offset="100%" stop-color="#f582ae"/>
    </linearGradient>
  </defs>
</svg>
"""
    (dist / "favicon.svg").write_text(svg_content)

    def create_rgba(size):
        raw = bytearray()
        r_corner = size * 0.2
        scale = size / 32.0
        poly = [
            (17 * scale, 4 * scale),
            (9 * scale, 17 * scale),
            (15 * scale, 17 * scale),
            (13 * scale, 28 * scale),
            (23 * scale, 14 * scale),
            (17 * scale, 14 * scale),
        ]

        def point_in_poly(x, y, p):
            inside = False
            n = len(p)
            p1x, p1y = p[0]
            for i in range(n + 1):
                p2x, p2y = p[i % n]
                if y > min(p1y, p2y):
                    if y <= max(p1y, p2y):
                        if x <= max(p1x, p2x):
                            if p1y != p2y:
                                xinters = (y - p1y) * (p2x - p1x) / (p2y - p1y) + p1x
                            if p1x == p2x or x <= xinters:
                                inside = not inside
                p1x, p1y = p2x, p2y
            return inside

        for y in range(size):
            raw.append(0)  # filter type none
            for x in range(size):
                cx = min(max(x, r_corner), size - 1 - r_corner)
                cy = min(max(y, r_corner), size - 1 - r_corner)
                d = ((x - cx) ** 2 + (y - cy) ** 2) ** 0.5
                if d > r_corner:
                    raw.extend([0, 0, 0, 0])
                else:
                    if point_in_poly(x + 0.5, y + 0.5, poly):
                        if y < size * 0.55:
                            raw.extend([139, 211, 221, 255])  # teal #8bd3dd
                        else:
                            raw.extend([245, 130, 174, 255])  # pink #f582ae
                    else:
                        raw.extend([0, 24, 88, 255])  # navy #001858
        return bytes(raw)

    def encode_png(width, height, raw_bytes):
        def chunk(tag, data):
            return struct.pack(">I", len(data)) + tag + data + struct.pack(">I", zlib.crc32(tag + data) & 0xFFFFFFFF)

        ihdr = struct.pack(">IIBBBBB", width, height, 8, 6, 0, 0, 0)
        idat = zlib.compress(raw_bytes, 9)
        return b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", ihdr) + chunk(b"IDAT", idat) + chunk(b"IEND", b"")

    def encode_ico(png_data, width=32, height=32):
        header = struct.pack("<HHH", 0, 1, 1)
        entry = struct.pack(
            "<BBBBHHII",
            width if width < 256 else 0,
            height if height < 256 else 0,
            0,
            0,
            1,
            32,
            len(png_data),
            22,
        )
        return header + entry + png_data

    png32 = encode_png(32, 32, create_rgba(32))
    png180 = encode_png(180, 180, create_rgba(180))
    ico32 = encode_ico(png32, 32, 32)

    (dist / "apple-touch-icon.png").write_bytes(png180)
    (dist / "favicon.ico").write_bytes(ico32)


def _encode_png(width, height, raw_bytes):
    def chunk(tag, data):
        return struct.pack(">I", len(data)) + tag + data + struct.pack(">I", zlib.crc32(tag + data) & 0xFFFFFFFF)

    ihdr = struct.pack(">IIBBBBB", width, height, 8, 6, 0, 0, 0)
    idat = zlib.compress(raw_bytes, 6)
    return b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", ihdr) + chunk(b"IDAT", idat) + chunk(b"IEND", b"")


_FONT_5X7 = {
    "A": ("01110", "10001", "10001", "11111", "10001", "10001", "10001"),
    "B": ("11110", "10001", "10001", "11110", "10001", "10001", "11110"),
    "C": ("01111", "10000", "10000", "10000", "10000", "10000", "01111"),
    "D": ("11110", "10001", "10001", "10001", "10001", "10001", "11110"),
    "E": ("11111", "10000", "10000", "11110", "10000", "10000", "11111"),
    "F": ("11111", "10000", "10000", "11110", "10000", "10000", "10000"),
    "G": ("01111", "10000", "10000", "10111", "10001", "10001", "01111"),
    "H": ("10001", "10001", "10001", "11111", "10001", "10001", "10001"),
    "I": ("11111", "00100", "00100", "00100", "00100", "00100", "11111"),
    "K": ("10001", "10010", "10100", "11000", "10100", "10010", "10001"),
    "L": ("10000", "10000", "10000", "10000", "10000", "10000", "11111"),
    "M": ("10001", "11011", "10101", "10101", "10001", "10001", "10001"),
    "N": ("10001", "11001", "10101", "10011", "10001", "10001", "10001"),
    "O": ("01110", "10001", "10001", "10001", "10001", "10001", "01110"),
    "P": ("11110", "10001", "10001", "11110", "10000", "10000", "10000"),
    "R": ("11110", "10001", "10001", "11110", "10100", "10010", "10001"),
    "S": ("01111", "10000", "10000", "01110", "00001", "00001", "11110"),
    "T": ("11111", "00100", "00100", "00100", "00100", "00100", "00100"),
    "U": ("10001", "10001", "10001", "10001", "10001", "10001", "01110"),
    "V": ("10001", "10001", "10001", "10001", "10001", "01010", "00100"),
    "W": ("10001", "10001", "10001", "10101", "10101", "11011", "10001"),
    "X": ("10001", "10001", "01010", "00100", "01010", "10001", "10001"),
    "Y": ("10001", "10001", "01010", "00100", "00100", "00100", "00100"),
    "0": ("01110", "10011", "10101", "10101", "11001", "10001", "01110"),
    "1": ("00100", "01100", "00100", "00100", "00100", "00100", "01110"),
    "2": ("01110", "10001", "00001", "00110", "01000", "10000", "11111"),
    "3": ("11110", "00001", "00001", "01110", "00001", "00001", "11110"),
    "4": ("00010", "00110", "01010", "10010", "11111", "00010", "00010"),
    "5": ("11111", "10000", "11110", "00001", "00001", "10001", "01110"),
    "6": ("01110", "10000", "11110", "10001", "10001", "10001", "01110"),
    "7": ("11111", "00001", "00010", "00100", "01000", "01000", "01000"),
    "8": ("01110", "10001", "10001", "01110", "10001", "10001", "01110"),
    "9": ("01110", "10001", "10001", "01111", "00001", "00001", "01110"),
    ".": ("00000", "00000", "00000", "00000", "00000", "01100", "01100"),
    "-": ("00000", "00000", "00000", "11111", "00000", "00000", "00000"),
    "/": ("00001", "00010", "00010", "00100", "01000", "01000", "10000"),
    "$": ("00100", "01111", "10100", "01110", "00101", "11110", "00100"),
    "·": ("00000", "00000", "00000", "01100", "01100", "00000", "00000"),
    " ": ("00000", "00000", "00000", "00000", "00000", "00000", "00000"),
}


def build_og_image(dist):
    # Pure-stdlib 1200x630 Happy Hues #17 branded social card (cream #fef6e4, navy #001858, teal #8bd3dd, pink #f582ae)
    w, h = 1200, 630
    stride = 1 + w * 4
    bg_row = b"\x00" + b"\xfe\xf6\xe4\xff" * w
    buf = bytearray(bg_row * h)

    def fill_rect(x0, y0, rw, rh, rgba):
        x1 = max(0, min(w, x0 + rw))
        y1 = max(0, min(h, y0 + rh))
        x0 = max(0, x0)
        y0 = max(0, y0)
        if x1 <= x0 or y1 <= y0:
            return
        pix = bytes(rgba) * (x1 - x0)
        for yy in range(y0, y1):
            off = yy * stride + 1 + x0 * 4
            buf[off:off + len(pix)] = pix

    def draw_text(x0, y0, text, scale, rgba):
        cx = x0
        for ch in text.upper():
            glyph = _FONT_5X7.get(ch, _FONT_5X7[" "])
            for gy, row in enumerate(glyph):
                for gx, bit in enumerate(row):
                    if bit == "1":
                        fill_rect(cx + gx * scale, y0 + gy * scale, scale, scale, rgba)
            cx += 6 * scale

    navy = (0, 24, 88, 255)
    teal = (139, 211, 221, 255)
    pink = (245, 130, 174, 255)
    slate = (23, 44, 102, 255)
    cream = (254, 246, 228, 255)

    # Top accent bar + border frame + hero navy card
    fill_rect(0, 0, w, 14, navy)
    fill_rect(0, h - 14, w, 14, teal)
    fill_rect(64, 68, w - 128, 330, navy)
    fill_rect(64, 68, 16, 330, pink)
    fill_rect(w - 80, 68, 16, 330, teal)

    # Headline inside navy card
    draw_text(112, 122, "FREEINFERENCE.DEV", 9, cream)
    draw_text(112, 226, "$0 AI INFERENCE YOU CAN BUILD WITH", 4, teal)
    draw_text(112, 290, "VERIFIED API KEYS · CLI LOGINS · IDE TIERS", 3, pink)

    # Live catalog metrics strip at bottom
    total_models = sum(len(p["models"]) for p in ROWS)
    callable_apis = sum(
        1 for p in ROWS
        if p.get("access_method") == "api_key" and p.get("base_url")
        and not p.get("dead") and p.get("status") != "deprecated"
    )
    fill_rect(64, 434, 340, 120, teal)
    fill_rect(430, 434, 340, 120, pink)
    fill_rect(796, 434, 340, 120, navy)

    draw_text(92, 462, f"{len(ROWS)} PROVIDERS", 4, navy)
    draw_text(92, 506, f"{callable_apis} API ENDPOINTS", 3, slate)

    draw_text(458, 462, f"{total_models} MODELS", 4, navy)
    draw_text(458, 506, "OPENAI /V1/MODELS", 3, slate)

    draw_text(824, 462, VERIFIED_MAX, 4, cream)
    draw_text(824, 506, "VERIFIED NIGHTLY", 3, teal)

    (dist / "og-image.png").write_bytes(_encode_png(w, h, bytes(buf)))


def build_v1_endpoints(dist):
    v1_dir = dist / "v1"
    v1_dir.mkdir(parents=True, exist_ok=True)
    (dist / "models").parent.mkdir(parents=True, exist_ok=True)

    model_entries = []
    for p in ROWS:
        if p.get("access_method") != "api_key" or not p.get("base_url"):
            continue
        if p.get("dead") or p.get("status") == "deprecated":
            continue
        for m in p["models"]:
            v_str = m.get("verified") or p.get("verified") or VERIFIED_MAX
            try:
                created_ts = int(datetime.fromisoformat(v_str).replace(tzinfo=timezone.utc).timestamp())
            except ValueError:
                created_ts = 1730000000
            model_entries.append({
                "id": m["name"],
                "object": "model",
                "created": created_ts,
                "owned_by": p["name"],
                "permission": [],
                "root": m["name"],
                "parent": None,
                "free_tier": {
                    "provider": p["name"],
                    "provider_url": p["url"],
                    "base_url": p.get("base_url") or "",
                    "access_method": p.get("access_method") or "",
                    "free_type": p["free_type"],
                    "card_required": p.get("card_required", False),
                    "status": p.get("status", "active"),
                    "modality": m.get("modality", "chat"),
                    "cost": m["cost"],
                    "context": m["context"],
                    "context_tokens": m.get("context_tokens"),
                    "rpm": m["rpm"],
                    "tpm": m["tpm"],
                    "rpd": m["rpd"],
                    "tpd": m["tpd"],
                    "verified": m["verified"],
                },
            })

    models_payload = {
        "object": "list",
        "data": model_entries,
        "last_updated": VERIFIED_MAX,
        "data_version": DATA_VERSION,
        "total_models": len(model_entries),
    }

    models_json_str = json.dumps(models_payload, indent=2) + "\n"
    (v1_dir / "models").write_text(models_json_str)
    (dist / "models").write_text(models_json_str)

    # Build verified live drop-in providers strictly from active card-free ROWS
    drop_in_candidates = [
        "Google AI Studio (Gemini API)",
        "Groq",
        "OpenRouter",
        "OpenCode Zen",
        "NVIDIA NIM (build.nvidia.com)",
    ]
    by_name = {
        p["name"]: p for p in ROWS
        if p.get("access_method") == "api_key" and p.get("base_url")
        and not p.get("card_required") and not p.get("dead") and p.get("status") != "deprecated"
    }
    drop_ins = []
    for pname in drop_in_candidates:
        p = by_name.get(pname)
        if not p or not p.get("models"):
            continue
        chat_m = next((m for m in p["models"] if m.get("modality") in CHAT_CAPABLE_MODALITIES), p["models"][0])
        ctx_short = format_context_short(chat_m.get("context_tokens"))
        ctx_note = f", {ctx_short} context" if ctx_short else ""
        drop_ins.append({
            "provider": p["name"],
            "base_url": p["base_url"],
            "recommended_model": chat_m["name"],
            "free_tier": f"{p['free_type']}, no credit card{ctx_note}",
            "card_required": False,
            "signup_url": p["url"],
        })

    chat_notice = {
        "error": {
            "message": f"FreeInference.dev is an open verified catalog and directory of $0 free inference providers, not an API proxy or inference gateway. Direct inference requests (POST /v1/chat/completions) are not executed on this domain. Fetch {WEBSITE}/v1/models to select an active provider and route directly to its base_url.",
            "type": "catalog_only_directory",
            "param": None,
            "code": "method_not_allowed",
        },
        "catalog": {
            "directory_url": WEBSITE,
            "models_endpoint": f"{WEBSITE}/v1/models",
            "raw_json": f"{WEBSITE}/data/providers.json",
            "llms_txt": f"{WEBSITE}/llms.txt",
            "llms_full_txt": f"{WEBSITE}/llms-full.txt",
            "documentation": f"{WEBSITE}/free-openai-compatible-api/",
        },
        "skill": {
            "name": "free-inference",
            "description": "Official Agent Skill for Cursor, Claude Code, Cline, and LLM agent loops to automatically query, filter, and configure verified $0 endpoints and rate limits.",
            "install_url": f"{WEBSITE}/skill.md",
            "canonical_url": f"{WEBSITE}/skills/free-inference/SKILL.md",
            "instructions": f"Download or reference {WEBSITE}/skill.md in your agent prompt to dynamically discover active free models.",
        },
        "newsletter": {
            "name": "FreeInference Weekly Dispatch",
            "description": "Weekly automated email digest tracking new free models, quota changes, and verified $0 provider drops.",
            "web_archive": f"{WEBSITE}/newsletter/",
            "api_subscribe": {
                "endpoint": f"{WEBSITE}/api/subscribe",
                "method": "POST",
                "headers": {"Content-Type": "application/json"},
                "body": {"email": "developer@example.com"},
                "curl_example": f"curl -X POST {WEBSITE}/api/subscribe -H 'Content-Type: application/json' -d '{{\"email\": \"you@example.com\"}}'",
            },
        },
        "feed": {
            "atom_feed": f"{WEBSITE}/feed.xml",
            "description": "Atom / RSS syndication feed for automated catalog aggregators, RSS readers, and agent monitors.",
        },
        "quick_drop_in_providers": drop_ins,
    }
    (v1_dir / "chat").mkdir(parents=True, exist_ok=True)
    (v1_dir / "chat" / "completions").write_text(json.dumps(chat_notice, indent=2) + "\n")


def build_skill(dist):
    skills_dir = ROOT / "skills" / "free-inference"
    skills_dir.mkdir(parents=True, exist_ok=True)
    dist_skills_dir = dist / "skills" / "free-inference"
    dist_skills_dir.mkdir(parents=True, exist_ok=True)

    total_models = sum(len(p["models"]) for p in ROWS)
    total_provs = len(ROWS)
    by_name = {
        p["name"]: p for p in ROWS
        if p.get("access_method") == "api_key" and p.get("base_url")
        and not p.get("dead") and p.get("status") != "deprecated"
    }

    def pick_models(pname, limit=3):
        p = by_name.get(pname)
        if not p:
            return []
        chats = [m["name"] for m in p["models"] if m.get("modality") in CHAT_CAPABLE_MODALITIES]
        return (chats or [m["name"] for m in p["models"]])[:limit]

    coding_bullets = []
    for pname in ("Groq", "OpenCode Zen", "Google AI Studio (Gemini API)", "OpenRouter"):
        p = by_name.get(pname)
        if not p:
            continue
        ms = ", ".join(f"`{m}`" for m in pick_models(pname, 3))
        card = "card required" if p.get("card_required") else "no credit card required"
        coding_bullets.append(
            f"- **{p['name']}**: {p['free_type']} ({card}).\n"
            f"  - Base URL: `{p['base_url']}`\n"
            f"  - Top Models: {ms}"
        )

    long_ctx_bullets = []
    for pname in ("Google AI Studio (Gemini API)", "OpenRouter", "Mistral La Plateforme"):
        p = by_name.get(pname)
        if not p:
            continue
        best_m = max(p["models"], key=lambda m: m.get("context_tokens") or 0)
        ctx = format_context_short(best_m.get("context_tokens"))
        if ctx:
            long_ctx_bullets.append(f"- **{p['name']}**: up to {ctx} context (`{best_m['name']}`) at `{p['base_url']}`.")

    drop_in_lines = [
        f"- {p['name']}: `{p['base_url']}`"
        for p in list(by_name.values())[:8]
    ]
    no_card_names = ", ".join(p["name"].split(" (")[0] for p in by_name.values() if not p.get("card_required"))
    card_req_names = ", ".join(p["name"].split(" (")[0] for p in by_name.values() if p.get("card_required"))

    ex_prov = by_name.get("Groq") or next(iter(by_name.values()))
    ex_model = pick_models(ex_prov["name"], 1)[0]

    skill_content = f"""---
name: free-inference
description: Query, filter, and configure verified $0 free LLM inference providers, OpenAI-compatible base URLs, and active rate limits (RPM/TPM/RPD) across {total_provs} providers and {total_models} models.
version: 1.0.0
updated: {VERIFIED_MAX}
homepage: {WEBSITE}
update_url: {WEBSITE}/skills/free-inference/SKILL.md
short_url: {WEBSITE}/skill.md
models_url: {WEBSITE}/v1/models
---

# Free Inference Agent Skill

> **⚡ Live Freshness & Update Protocol**:
> Free tier quotas, models, and endpoints change without notice. Before recommending any endpoint, or to update your local skill heuristics to the latest catalog state, fetch:
> **`{WEBSITE}/skills/free-inference/SKILL.md`** (or short URL **`{WEBSITE}/skill.md`**)
>
> Real-time machine models catalog: **`{WEBSITE}/v1/models`** · Raw JSON: **`{WEBSITE}/data/providers.json`** · Index: **`{WEBSITE}/llms.txt`**

Use this skill when the user asks for free LLM APIs, $0 inference endpoints, drop-in keys for coding tools (Cursor, Cline, Claude Code, Aider), rate limits, or context windows.

---

## 1. Quick Task Heuristics

When the user specifies a task, prioritize these verified $0 providers:

### A. Coding Assistants & General Chat (Cursor, Cline, Claude Code, Aider)
{chr(10).join(coding_bullets)}

### B. Massive Context Windows (>= 128K - 1M Tokens)
{chr(10).join(long_ctx_bullets)}

### C. Drop-in OpenAI Compatibility (`base_url` swap)
To use any free provider in code expecting OpenAI's client, swap `base_url` and `api_key`:
{chr(10).join(drop_in_lines)}

### D. Credit Card Policy
- **No credit card required:** {no_card_names or "None"}
- **Card verification required:** {card_req_names or "None"}

---

## 2. Real-Time Verification Step

Before generating an implementation for a user, check live availability against the FreeInference endpoint:

```bash
# Query callable free models live
curl -s {WEBSITE}/v1/models | jq '.data[] | select(.id | test("DeepSeek|Llama|Qwen|Gemini"; "i")) | {{id, provider: .free_tier.provider, base_url: .free_tier.base_url, card_required: .free_tier.card_required, rpm: .free_tier.rpm}}'
```

Or in Python:
```python
import urllib.request, json

req = urllib.request.Request("{WEBSITE}/v1/models", headers={{"User-Agent": "FreeInference-Agent/1.0"}})
with urllib.request.urlopen(req) as resp:
    data = json.load(resp)
    print(f"Catalog contains {{data['total_models']}} callable models (verified {{data['last_updated']}}).")
```

---

## 3. Drop-in Python Example

```python
from openai import OpenAI

# Verified active endpoint: {ex_prov['name']}
client = OpenAI(
    base_url="{ex_prov['base_url']}",
    api_key="your-api-key",
)

response = client.chat.completions.create(
    model="{ex_model}",
    messages=[{{"role": "user", "content": "Write a fast binary search in Python."}}],
)
print(response.choices[0].message.content)
```

---

## 4. Updates & Ground Truth
- Full interactive directory: [{WEBSITE}]({WEBSITE})
- Concise LLM Index: [{WEBSITE}/llms.txt]({WEBSITE}/llms.txt) · Full Corpus: [{WEBSITE}/llms-full.txt]({WEBSITE}/llms-full.txt)
- Complete Markdown Twin: [{WEBSITE}/index.md]({WEBSITE}/index.md)
- Atom/RSS Feed: [{WEBSITE}/feed.xml]({WEBSITE}/feed.xml)
- Update this skill: `curl -fsSL {WEBSITE}/skill.md -o ~/.agents/skills/free-inference/SKILL.md`
"""

    (skills_dir / "SKILL.md").write_text(skill_content)
    (dist_skills_dir / "SKILL.md").write_text(skill_content)
    (dist / "skill.md").write_text(skill_content)


def build_feed(dist):
    entries = []
    sorted_provs = sorted(ROWS, key=lambda p: max_verified([p]), reverse=True)[:15]

    for p in sorted_provs:
        p_verified = max_verified([p])
        p_slug = slug(p["name"])
        models_str = html.escape(", ".join(m["name"] for m in p["models"][:5]))
        if len(p["models"]) > 5:
            models_str += f", +{len(p['models']) - 5} more"
        notes = html.escape(p.get("notes", "Verified free inference tier."))
        card_lbl = "Card required" if p.get("card_required") else "No credit card"

        entry_xml = f"""  <entry>
    <title>{html.escape(p['name'])}: {html.escape(p['free_type'])} ({count_noun(len(p['models']), 'free model')})</title>
    <link href="{WEBSITE}/providers/{p_slug}/"/>
    <id>urn:freeinference:provider:{p_slug}:{p_verified}</id>
    <updated>{p_verified}T00:00:00Z</updated>
    <summary type="html"><![CDATA[
      <p><strong>Provider:</strong> {html.escape(p['name'])} ({card_lbl})</p>
      <p><strong>Free Tier:</strong> {html.escape(p['free_type'])} · {html.escape(p.get('verified_method', 'docs'))}</p>
      <p><strong>Models:</strong> {models_str}</p>
      <p><strong>Notes:</strong> {notes}</p>
      <p><a href="{WEBSITE}/providers/{p_slug}/">View limits and base URLs</a></p>
    ]]></summary>
    <author><name>FreeInference.dev</name></author>
  </entry>"""
        entries.append(entry_xml)

    feed_xml = f"""<?xml version="1.0" encoding="utf-8"?>
<feed xmlns="http://www.w3.org/2005/Atom">
  <title>{html.escape(TITLE)} Updates</title>
  <subtitle>{html.escape(TAGLINE)}</subtitle>
  <link href="{WEBSITE}/feed.xml" rel="self"/>
  <link href="{WEBSITE}/"/>
  <updated>{VERIFIED_MAX}T00:00:00Z</updated>
  <id>{WEBSITE}/</id>
  <author><name>FreeInference.dev</name></author>
{chr(10).join(entries)}
</feed>
"""
    (dist / "feed.xml").write_text(feed_xml)


def build_newsletter_page(dist):
    ndir = dist / "newsletter"
    ndir.mkdir(parents=True, exist_ok=True)
    newsletters_dir = ROOT / "data" / "newsletters"
    newsletters_dir.mkdir(parents=True, exist_ok=True)

    issues = []
    for f in sorted(newsletters_dir.glob("*.md"), reverse=True):
        content = f.read_text()
        first_line = content.splitlines()[0] if content.splitlines() else f.stem
        title = first_line.lstrip("#").strip()
        issues.append((f.stem, title, content))

    issues_html = ""
    md_lines = [
        "# The Free Inference Dispatch",
        "",
        "> Weekly $0 LLM quotas, newly cataloged models, and breaking changes drafted every Monday at 09:00 IST.",
        "",
        f"- Subscribe API: `POST {WEBSITE}/api/subscribe`",
        f"- Atom/RSS Feed: {WEBSITE}/feed.xml",
        f"- OpenAI Catalog: {WEBSITE}/v1/models",
        "",
    ]
    if issues:
        issues_html = "<h2>Recent Dispatches</h2>\n<ul class=\"dispatch-list\">\n"
        md_lines.append("## Recent Dispatches\n")
        for stem, title, content in issues:
            issues_html += f"""  <li>
    <h3>{html.escape(title)}</h3>
    <p class=\"dmeta\">Published {html.escape(stem)} · Drafted by Antigravity Agent</p>
    <div class=\"code-box\"><pre>{html.escape(content)}</pre></div>
  </li>\n"""
            md_lines.extend([f"### {title} ({stem})", "", content, ""])
        issues_html += "</ul>\n"
    else:
        issues_html = "<p>No dispatches published yet. The inaugural issue drops this Monday at 09:00 IST.</p>"
        md_lines.append("No dispatches published yet.")

    (ndir / "index.md").write_text("\n".join(md_lines) + "\n")

    page_title = "The Free Inference Dispatch — Weekly $0 AI Inference Updates"
    page_desc = "Weekly developer dispatch covering verified $0 LLM quotas, newly cataloged models, and rate limit changes drafted by the Antigravity Agent."
    footer = footer_nav(VERIFIED_MAX, include_newsletter=False)

    html_content = f"""<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{html.escape(page_title)}</title>
<meta name="description" content="{html.escape(page_desc)}">
<meta name="data-version" content="{DATA_VERSION}">
<link rel="canonical" href="{WEBSITE}/newsletter/">
<link rel="alternate" type="text/markdown" href="{WEBSITE}/newsletter/index.md">

<meta property="og:site_name" content="{html.escape(TITLE)}">
<meta property="og:type" content="website">
<meta property="og:url" content="{WEBSITE}/newsletter/">
<meta property="og:title" content="{html.escape(page_title)}">
<meta property="og:description" content="{html.escape(page_desc)}">
<meta property="og:image" content="{WEBSITE}/og-image.png">
<meta property="og:image:width" content="1200">
<meta property="og:image:height" content="630">
<meta property="og:updated_time" content="{VERIFIED_MAX}T00:00:00Z">

<meta name="twitter:card" content="summary_large_image">
<meta name="twitter:title" content="{html.escape(page_title)}">
<meta name="twitter:description" content="{html.escape(page_desc)}">
<meta name="twitter:image" content="{WEBSITE}/og-image.png">

{FAVICON_TAGS}
{PLAUSIBLE}
{CLARITY}
{gtag()}
{TURNSTILE_SCRIPT}
<link rel="stylesheet" href="/style.css">
</head>
<body>
<div class="wrap">
  <header>
    <h1>The Free Inference Dispatch</h1>
    <p class="tagline">Weekly $0 LLM quotas, newly cataloged models, and breaking changes drafted every Monday by the Antigravity Agent.</p>
    <span class="meta"><a href="/">← directory</a> · <a href="/v1/models">/v1/models</a> · <a href="/skill.md">skill.md</a> · <a href="{REPO}">github</a></span>
  </header>

  <section class="newsletter-box" style="margin-top:0;">
    <h3>⚡ Subscribe to The Weekly Dispatch</h3>
    <p>Get the weekly diff delivered to your inbox every Monday at 09:00 IST. Strictly verified $0 endpoints, zero marketing hype, unsubscribe in 1 click.</p>
    {NEWSLETTER_FORM_SNIPPET}
  </section>

  <p>Also available via machine feeds: <a href="/feed.xml">RSS / Atom Feed (feed.xml)</a> · <a href="/skill.md">Agent Skill (skill.md)</a> · <a href="/v1/models">OpenAI Catalog API (/v1/models)</a> · <a href="/newsletter/index.md">Markdown</a></p>

  {issues_html}

  <p><a href="/">← back to the full directory</a></p>

  <footer>
  {footer}
  </footer>
</div>
</body>
</html>
"""
    (ndir / "index.html").write_text(html_content)


def main():
    assert DATA["columns"] and ROWS, "empty columns or rows"
    required = {"name", "url", "free_type", "verified", "verified_method", "models"}
    model_required = {"name", "cost", "context", "rpm", "tpm", "rpd", "tpd", "verified"}
    for p in ROWS:
        missing = required - set(p)
        assert not missing, f"{p['name']}: missing {missing}"
        assert p["verified_method"] in VERIFIED_METHODS, (
            f"{p['name']}: verified_method {p['verified_method']!r} not in {VERIFIED_METHODS}")
        assert p["free_type"] in CANONICAL_FREE_TYPES, (
            f"{p['name']}: free_type {p['free_type']!r} not in CANONICAL_FREE_TYPES")
        assert isinstance(p.get("card_required"), bool), f"{p['name']}: card_required must be bool"
        assert p.get("status") in PROVIDER_STATUSES, f"{p['name']}: status {p.get('status')!r} not in PROVIDER_STATUSES"
        for m in p["models"]:
            missing_m = model_required - set(m)
            assert not missing_m, f"{p['name']}/{m.get('name', '?')}: missing {missing_m}"
            assert m.get("modality") in MODEL_MODALITIES, (
                f"{p['name']}/{m['name']}: modality {m.get('modality')!r} not in MODEL_MODALITIES")
    dist = ROOT / "dist"
    if dist.exists():
        shutil.rmtree(dist)
    dist.mkdir(parents=True, exist_ok=True)
    (dist / "data").mkdir(exist_ok=True)
    (ROOT / "README.md").write_text(build_readme())
    (dist / "index.html").write_text(build_html())
    (dist / "llms.txt").write_text(build_llms())
    (dist / "llms-full.txt").write_text(build_llms_full())
    (dist / "index.md").write_text(build_index_md())
    (dist / "404.html").write_text(build_404())
    build_favicon(dist)
    build_og_image(dist)
    copy_static_assets(dist)
    build_v1_endpoints(dist)
    build_skill(dist)
    build_feed(dist)
    build_newsletter_page(dist)
    for p in ROWS:
        pdir = dist / "providers" / slug(p["name"])
        pdir.mkdir(parents=True, exist_ok=True)
        (pdir / "index.html").write_text(build_provider_page(p))
        (pdir / "index.md").write_text(build_provider_md(p))
    for s, cfg in FREE_PAGES_CONFIG.items():
        sdir = dist / s
        sdir.mkdir(parents=True, exist_ok=True)
        (sdir / "index.html").write_text(build_free_page(s, cfg))
        (sdir / "index.md").write_text(build_free_md(s, cfg))
    sitemap_urls = [
        f"  <url><loc>{WEBSITE}/</loc><lastmod>{VERIFIED_MAX}</lastmod></url>",
        f"  <url><loc>{WEBSITE}/newsletter/</loc><lastmod>{VERIFIED_MAX}</lastmod></url>",
        f"  <url><loc>{WEBSITE}/skill.md</loc><lastmod>{VERIFIED_MAX}</lastmod></url>",
        f"  <url><loc>{WEBSITE}/feed.xml</loc><lastmod>{VERIFIED_MAX}</lastmod></url>",
    ]
    sitemap_urls += [f"  <url><loc>{WEBSITE}/providers/{slug(p['name'])}/</loc><lastmod>{p['verified']}</lastmod></url>" for p in ROWS]
    sitemap_urls += [f"  <url><loc>{WEBSITE}/{s}/</loc><lastmod>{VERIFIED_MAX}</lastmod></url>" for s in sorted(FREE_PAGES_CONFIG.keys())]
    (dist / "sitemap.xml").write_text(
        '<?xml version="1.0" encoding="UTF-8"?>\n'
        '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'
        + "\n".join(sitemap_urls) + "\n"
        "</urlset>\n"
    )
    out = dict(DATA, verified=VERIFIED_MAX, data_version=DATA_VERSION)
    (dist / "data" / "providers.json").write_text(json.dumps(out, indent=2) + "\n")
    (dist / "data" / "schema.json").write_text(json.dumps(build_schema(), indent=2) + "\n")
    recent = sorted(
        ({"provider": p["name"], "verified": max_verified([p])} for p in ROWS),
        key=lambda x: x["verified"], reverse=True,
    )[:20]
    (dist / "data" / "changelog.json").write_text(json.dumps({
        "version": DATA_VERSION,
        "updated": VERIFIED_MAX,
        "providers": len(ROWS),
        "models": sum(len(p["models"]) for p in ROWS),
        "recent": recent,
    }, indent=2) + "\n")
    (dist / "_headers").write_text(
        f"/data/*\n"
        f"  X-Data-Version: {DATA_VERSION}\n"
        f"  X-Last-Verified: {VERIFIED_MAX}\n"
        f"  Cache-Control: public, max-age=0, must-revalidate\n"
        f"/health\n"
        f"  Access-Control-Allow-Origin: *\n"
        f"  Content-Type: application/json; charset=utf-8\n"
        f"  Cache-Control: no-store\n"
        f"/v1/*\n"
        f"  Access-Control-Allow-Origin: *\n"
        f"  Access-Control-Allow-Methods: GET, POST, OPTIONS\n"
        f"  Access-Control-Allow-Headers: *\n"
        f"  Content-Type: application/json; charset=utf-8\n"
        f"  X-Data-Version: {DATA_VERSION}\n"
        f"  X-Last-Verified: {VERIFIED_MAX}\n"
        f"/models\n"
        f"  Access-Control-Allow-Origin: *\n"
        f"  Access-Control-Allow-Methods: GET, OPTIONS\n"
        f"  Access-Control-Allow-Headers: *\n"
        f"  Content-Type: application/json; charset=utf-8\n"
        f"  X-Data-Version: {DATA_VERSION}\n"
        f"  X-Last-Verified: {VERIFIED_MAX}\n"
        f"/skill.md\n"
        f"  Access-Control-Allow-Origin: *\n"
        f"  Content-Type: text/markdown; charset=utf-8\n"
        f"  X-Data-Version: {DATA_VERSION}\n"
        f"  X-Last-Verified: {VERIFIED_MAX}\n"
        f"  Cache-Control: public, max-age=3600\n"
        f"/skills/*\n"
        f"  Access-Control-Allow-Origin: *\n"
        f"  Content-Type: text/markdown; charset=utf-8\n"
        f"  X-Data-Version: {DATA_VERSION}\n"
        f"  X-Last-Verified: {VERIFIED_MAX}\n"
        f"  Cache-Control: public, max-age=3600\n"
        f"/style.css\n"
        f"  Access-Control-Allow-Origin: *\n"
        f"  Content-Type: text/css; charset=utf-8\n"
        f"  Cache-Control: public, max-age=86400\n"
        f"/app.js\n"
        f"  Access-Control-Allow-Origin: *\n"
        f"  Content-Type: application/javascript; charset=utf-8\n"
        f"  Cache-Control: public, max-age=86400\n"
        f"/logos/*\n"
        f"  Access-Control-Allow-Origin: *\n"
        f"  Content-Type: image/svg+xml; charset=utf-8\n"
        f"  Cache-Control: public, max-age=86400\n"
        f"/feed.xml\n"
        f"  Access-Control-Allow-Origin: *\n"
        f"  Content-Type: application/atom+xml; charset=utf-8\n"
        f"  X-Data-Version: {DATA_VERSION}\n"
        f"  X-Last-Verified: {VERIFIED_MAX}\n"
        f"  Cache-Control: public, max-age=3600\n"
        f"/llms.txt\n"
        f"  Content-Type: text/plain; charset=utf-8\n"
        f"  X-Data-Version: {DATA_VERSION}\n"
        f"  X-Last-Verified: {VERIFIED_MAX}\n"
        f"/llms-full.txt\n"
        f"  Content-Type: text/plain; charset=utf-8\n"
        f"  X-Data-Version: {DATA_VERSION}\n"
        f"  X-Last-Verified: {VERIFIED_MAX}\n"
        f"/index.md\n"
        f"  Content-Type: text/markdown; charset=utf-8\n"
        f"  X-Data-Version: {DATA_VERSION}\n"
        f"  X-Last-Verified: {VERIFIED_MAX}\n"
        f"/providers/*/index.md\n"
        f"  Content-Type: text/markdown; charset=utf-8\n"
        f"  X-Data-Version: {DATA_VERSION}\n"
        f"  X-Last-Verified: {VERIFIED_MAX}\n"
        f"/free-*/index.md\n"
        f"  Content-Type: text/markdown; charset=utf-8\n"
        f"  X-Data-Version: {DATA_VERSION}\n"
        f"  X-Last-Verified: {VERIFIED_MAX}\n"
        f"/newsletter/index.md\n"
        f"  Content-Type: text/markdown; charset=utf-8\n"
        f"  X-Data-Version: {DATA_VERSION}\n"
        f"  X-Last-Verified: {VERIFIED_MAX}\n"
        f"/providers/*\n"
        f"  X-Data-Version: {DATA_VERSION}\n"
        f"  X-Last-Verified: {VERIFIED_MAX}\n"
        f"/free-*\n"
        f"  X-Data-Version: {DATA_VERSION}\n"
        f"  X-Last-Verified: {VERIFIED_MAX}\n"
        f"/og-image.png\n"
        f"  Content-Type: image/png\n"
        f"  Cache-Control: public, max-age=86400\n"
        f"/favicon.*\n"
        f"  Cache-Control: public, max-age=604800, immutable\n"
        f"/apple-touch-icon.png\n"
        f"  Cache-Control: public, max-age=604800, immutable\n"
    )
    (dist / "_redirects").write_text(
        "/v1/models/ /v1/models 301\n"
        "/models/ /models 301\n"
        "/skill /skill.md 301\n"
        "/skills/free-inference /skills/free-inference/SKILL.md 301\n"
        "/providers / 301\n"
        "/providers/ / 301\n"
        "/providers.json /data/providers.json 301\n"
        "/data.json /data/providers.json 301\n"
        "/openapi.json /data/schema.json 301\n"
        "/rss.xml /feed.xml 301\n"
        "/feed /feed.xml 301\n"
        "/changelog /feed.xml 301\n"
    )
    (dist / "health").write_text(json.dumps({"status": "ok", "site": WEBSITE}) + "\n")
    # ponytail: per-provider JSON split; whole file is ~40KB so single-file fetch stays the default path
    for p in ROWS:
        (dist / "data" / f"{slug(p['name'])}.json").write_text(json.dumps(p, indent=2) + "\n")
    ai_bots = ("GPTBot", "OAI-SearchBot", "ChatGPT-User", "ClaudeBot", "Claude-SearchBot",
               "PerplexityBot", "Google-Extended", "Applebot-Extended", "CCBot", "Amazonbot")
    (dist / "robots.txt").write_text(
        "User-agent: *\nAllow: /\n"
        + "".join(f"User-agent: {b}\nAllow: /\n" for b in ai_bots)
        + f"# LLMs: {WEBSITE}/llms.txt\n"
        + f"Sitemap: {WEBSITE}/sitemap.xml\n"
    )
    (dist / "b4d83ac2bcee40a798bc63319e92d730.txt").write_text("b4d83ac2bcee40a798bc63319e92d730")
    total = sum(len(p["models"]) for p in ROWS)
    assert (dist / "style.css").stat().st_size > 0, "missing dist/style.css"
    assert (dist / "app.js").stat().st_size > 0, "missing dist/app.js"
    assert (dist / "favicon.ico").stat().st_size > 0, "missing favicon.ico"
    assert (dist / "favicon.svg").stat().st_size > 0, "missing favicon.svg"
    assert (dist / "apple-touch-icon.png").stat().st_size > 0, "missing apple-touch-icon.png"
    assert (dist / "og-image.png").stat().st_size > 0, "missing og-image.png"
    assert (dist / "llms-full.txt").stat().st_size > 0, "missing llms-full.txt"
    assert (dist / "v1" / "models").stat().st_size > 0, "missing /v1/models"
    assert (dist / "models").stat().st_size > 0, "missing /models"
    assert (dist / "v1" / "chat" / "completions").stat().st_size > 0, "missing /v1/chat/completions"
    assert (dist / "skill.md").stat().st_size > 0, "missing dist/skill.md"
    assert (dist / "skills" / "free-inference" / "SKILL.md").stat().st_size > 0, "missing SKILL.md"
    assert (dist / "feed.xml").stat().st_size > 0, "missing dist/feed.xml"
    assert (dist / "health").stat().st_size > 0, "missing dist/health"
    assert (dist / "newsletter" / "index.html").stat().st_size > 0, "missing newsletter page"
    assert (dist / "newsletter" / "index.md").stat().st_size > 0, "missing newsletter markdown"
    index_html = (dist / "index.html").read_text()
    assert '<link rel="stylesheet" href="/style.css">' in index_html, "missing style.css in index.html"
    assert '<script defer src="/app.js"></script>' in index_html, "missing app.js in index.html"
    assert 'og-image.png' in index_html, "missing og:image in index.html"
    assert index_html.count('href="/providers/') >= len(ROWS), "footer provider links missing"
    assert "FreeInference" in index_html, "brand missing from homepage title"
    assert f'name="data-version" content="{DATA_VERSION}"' in index_html, "data version missing"
    logos = json.loads(re.search(r"const LOGOS = (\{.*?\});", index_html).group(1))
    assert len(logos) == len(ROWS), "logo map incomplete"
    assert all((dist / "logos" / f).exists() for f in logos.values()), "index logo 404"
    titles = []
    for p in ROWS:
        page = (dist / "providers" / slug(p["name"]) / "index.html").read_text()
        m = re.search(r"<title>(.*?)</title>", page)
        assert m, f"{p['name']}: missing title"
        assert len(m.group(1)) <= 75, f"{p['name']}: title too long ({len(m.group(1))})"
        assert f'name="data-version" content="{DATA_VERSION}"' in page, f"{p['name']}: data version missing"
        assert "googletagmanager" in page, f"{p['name']}: GA4 tag missing"
        assert "og-image.png" in page, f"{p['name']}: og:image missing"
        assert '<link rel="stylesheet" href="/style.css">' in page, f"{p['name']}: missing style.css"
        names = re.findall(r'/logos/([^"\s]+\.svg)', page)
        assert names and all((dist / "logos" / n).exists() for n in names), f"{p['name']}: logo 404 ({names})"
        titles.append(m.group(1))
    assert len(titles) == len(set(titles)), "duplicate provider titles"
    free_titles = []
    for s, cfg in FREE_PAGES_CONFIG.items():
        page = (dist / s / "index.html").read_text()
        m = re.search(r"<title>(.*?)</title>", page)
        assert m, f"{s}: missing title"
        assert len(m.group(1)) <= 75, f"{s}: title too long ({len(m.group(1))})"
        assert f'name="data-version" content="{DATA_VERSION}"' in page, f"{s}: data version missing"
        assert f'<link rel="canonical" href="{WEBSITE}/{s}/">' in page, f"{s}: canonical URL missing"
        assert f'<link rel="alternate" type="text/markdown" href="{WEBSITE}/{s}/index.md">' in page, f"{s}: md alternate missing"
        assert "og-image.png" in page, f"{s}: og:image missing"
        assert '<link rel="stylesheet" href="/style.css">' in page, f"{s}: missing style.css"
        names = re.findall(r'/logos/([^"\s]+\.svg)', page)
        assert names and all((dist / "logos" / n).exists() for n in names), f"{s}: logo 404 ({names})"
        free_titles.append(m.group(1))
    assert len(free_titles) == len(set(free_titles)), "duplicate free page titles"
    print(f"ok: {count_noun(len(ROWS), 'provider')}, {count_noun(total, 'model')} -> dist/ (verified {VERIFIED_MAX}, version {DATA_VERSION})")
    print(f"verify: {len(titles)} provider pages · {len(free_titles)} free-* pages · {index_html.count('href=\"/providers/')} footer links")


if __name__ == "__main__":
    main()