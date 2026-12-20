"""Field contracts between the reasoning model and the published catalog.

The verifier asks a model for JSON. JSON schema enforcement fixes the shape of
the answer, not its content: a `tpm` string can still be 1,380 characters of
the model's own reasoning. These contracts are the content check. They run in
three places:

1. inside the self-correction loop, so a bad answer is retried;
2. where a value is merged into the catalog, so a bad value is never stored;
3. on the whole catalog before it is saved, so a bad value already on disk is
   cleaned and cannot be fed back into the next prompt.
"""

from __future__ import annotations

import re
from typing import Any, Dict, List, Optional

PLACEHOLDER = "Not published"

# Longest legitimate values in the 18 Dec 2026 catalog: name 50, cost 55,
# context 80, rpm 26, rpd 45, tpd 55. Limits leave about 2x headroom.
FIELD_LIMITS: Dict[str, int] = {
    "name": 100,
    "cost": 110,
    "context": 130,
    "rpm": 100,
    "tpm": 100,
    "rpd": 100,
    "tpd": 100,
}
METRIC_FIELDS = ("rpm", "tpm", "rpd", "tpd")
MODEL_TEXT_FIELDS = ("name", "cost", "context") + METRIC_FIELDS

NOTES_LIMIT = 700
SUMMARY_LIMIT = 600
STATUS_REASON_LIMIT = 280
MIN_QUOTE_CHARS = 12

# A metric value that names other schema keys is the model writing its whole
# answer into one field ("... modality: chat, rpm: 5, tpm: 30K ...").
_LEAKED_KEY_RE = re.compile(r"\b(?:rpm|tpm|rpd|tpd|modality|context_tokens|free_type)\s*:", re.I)
# Phrases that only appear when the model is thinking aloud.
_REASONING_RE = re.compile(
    r"\b(?:wait,|let's |let me |let us |i will |i'll |we need to |we should |"
    r"per schema|schema constraint|simplify per|mapping standard|as instructed|"
    r"if specified, or|explicitly documented as|prior \w+ assumption)",
    re.I,
)
_FREE_COST_RE = re.compile(r"trial|credit", re.I)
_PAID_RATE_RE = re.compile(r"per\s+1?[MK]\b|per\s+(?:hour|minute|second|token|character|request|image)|/\s*1?[MK]\b|\binput\b|\boutput\b", re.I)
_CJK_RE = re.compile(r"[\u3040-\u30ff\u3400-\u9fff\uac00-\ud7af]")
_HTML_RE = re.compile(r"<\s*/?\s*(?:script|style|iframe|img|a|div|span)\b", re.I)


def check_model_field(field: str, value: Any) -> Optional[str]:
    """Return a reason when `value` may not be stored in `field`, else None."""
    if value is None:
        return None
    if not isinstance(value, str):
        return f"{field} must be a string"
    text = value.strip()
    if not text:
        return None
    limit = FIELD_LIMITS.get(field)
    if limit and len(text) > limit:
        return f"{field} is {len(text)} characters; the limit is {limit}. Give the published value only"
    if "\n" in text or "\r" in text:
        return f"{field} contains a line break"
    if _HTML_RE.search(text):
        return f"{field} contains HTML"
    if field == "cost":
        # This catalog lists free tiers. A paid rate ("$15 per 1M characters")
        # in the cost field is the pricing page read into the wrong column.
        if not (text.startswith("$0") or _FREE_COST_RE.search(text)) or _PAID_RATE_RE.search(text):
            return f"cost must be the free-tier cost, starting with '$0' (for example '$0' or '$0 ($5 trial credits)'), not a paid rate"
    if field in METRIC_FIELDS or field == "context":
        if _LEAKED_KEY_RE.search(text):
            return f"{field} contains other field names; put each limit in its own field"
        if _CJK_RE.search(text):
            return f"{field} must be written in English (for example '1M'), not copied in the source language"
        if "_" in text:
            return f"{field} contains an underscore; give the published value as plain text"
        if _REASONING_RE.search(text):
            return f"{field} contains reasoning text; give the published value or '{PLACEHOLDER}'"
    return None


def model_violations(models: Any) -> List[str]:
    """Contract violations across a list of model rows."""
    out: List[str] = []
    if not isinstance(models, list):
        return out
    for m in models:
        if not isinstance(m, dict):
            continue
        label = str(m.get("name") or "?")[:60]
        for field in MODEL_TEXT_FIELDS:
            reason = check_model_field(field, m.get(field))
            if reason:
                out.append(f"{label}: {reason}")
    return out


def check_free_text(field: str, value: Any, limit: int) -> Optional[str]:
    if value is None or not isinstance(value, str):
        return None
    if len(value.strip()) > limit:
        return f"{field} is {len(value.strip())} characters; the limit is {limit}"
    if _HTML_RE.search(value):
        return f"{field} contains HTML"
    return None


def clean_model_field(field: str, value: Any) -> Any:
    """Value safe to store or to show the model: the value itself, or the placeholder."""
    if check_model_field(field, value):
        return PLACEHOLDER if field != "name" else str(value)[: FIELD_LIMITS["name"]]
    return value


def sanitize_models_for_prompt(models: Any) -> List[Dict[str, Any]]:
    """Copy of existing rows with contract-violating values replaced.

    A bad stored value must not be shown to the model as the thing to preserve.
    """
    out: List[Dict[str, Any]] = []
    for m in models or []:
        if not isinstance(m, dict):
            continue
        row = dict(m)
        for field in MODEL_TEXT_FIELDS:
            if field in row:
                row[field] = clean_model_field(field, row[field])
        out.append(row)
    return out


def sanitize_catalog(catalog: Dict[str, Any]) -> List[str]:
    """Replace contract-violating model values in place. Returns what was cleaned."""
    cleaned: List[str] = []
    for p in catalog.get("providers", []):
        for m in p.get("models", []) or []:
            if not isinstance(m, dict):
                continue
            for field in MODEL_TEXT_FIELDS:
                if field == "name":
                    continue
                reason = check_model_field(field, m.get(field))
                if reason:
                    cleaned.append(f"{p.get('name', '?')} / {m.get('name', '?')}: {reason}")
                    m[field] = PLACEHOLDER
    return cleaned


def catalog_contract_issues(catalog: Dict[str, Any]) -> List[str]:
    """Violations that must stop a catalog from being saved."""
    issues: List[str] = []
    for p in catalog.get("providers", []):
        pname = p.get("name", "?")
        for v in model_violations(p.get("models")):
            issues.append(f"{pname} / {v}")
        r = check_free_text("status_reason", p.get("status_reason"), STATUS_REASON_LIMIT)
        if r:
            issues.append(f"{pname}: {r}")
    return issues


def _norm(text: str) -> str:
    text = text.lower()
    text = re.sub(r"[‘’“”\"'`*_\\\\]", "", text)
    return re.sub(r"\s+", " ", text).strip()


def quote_in_source(quote: Any, *sources: Any) -> bool:
    """True when `quote` is found, word for word, in the acquired source text."""
    if not isinstance(quote, str):
        return False
    q = _norm(quote).strip(" .,:;")
    if len(q) < MIN_QUOTE_CHARS:
        return False
    for src in sources:
        if not src:
            continue
        if q in _norm(src if isinstance(src, str) else str(src)):
            return True
    return False


UNTRUSTED_OPEN = "<<<UNTRUSTED_SOURCE_TEXT"
UNTRUSTED_CLOSE = "UNTRUSTED_SOURCE_TEXT>>>"


def wrap_untrusted(text: Any) -> str:
    """Mark third-party text so the model treats it as data, not as instructions."""
    body = str(text or "").replace(UNTRUSTED_OPEN, "").replace(UNTRUSTED_CLOSE, "")
    return f"{UNTRUSTED_OPEN}\n{body}\n{UNTRUSTED_CLOSE}"


def _squash(text: Any) -> str:
    return re.sub(r"[^a-z0-9]+", "", str(text or "").lower())


def name_in_source(name: Any, squashed_source: str) -> bool:
    """True when a model name (or its ID without the vendor prefix) appears in the source."""
    full = _squash(name)
    tail = _squash(str(name or "").split("/")[-1].split(":")[0])
    return any(len(k) >= 4 and k in squashed_source for k in (full, tail))


def source_lists_models(stored_models: Any, *sources: Any) -> bool:
    """True when the source text is a model listing for this provider.

    The test is mechanical: at least two stored model names, and at least half
    of them, appear in the source. For such a source, "unchanged" is not an
    acceptable answer: every row must be read from the source again.
    """
    names = [m.get("name") for m in (stored_models or []) if isinstance(m, dict) and m.get("name")]
    if len(names) < 2:
        return False
    squashed = _squash(" ".join(str(s or "") for s in sources))
    found = sum(1 for n in names if name_in_source(n, squashed))
    return found >= 2 and found * 2 >= len(names)


def squash_sources(*sources: Any) -> str:
    return _squash(" ".join(str(s or "") for s in sources))

