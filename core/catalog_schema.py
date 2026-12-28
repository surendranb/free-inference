"""Canonical typed schema & normalization rules shared across core/ and build.py."""

from __future__ import annotations

import re
from typing import Any, Dict, Optional

CANONICAL_FREE_TYPES = (
    "Rate-limited free",
    "Rate-limited free (Free Trial)",
    "Rate-limited free (Experiment)",
    "Promo free (limited time)",
    "Trial credits",
)

MODEL_MODALITIES = (
    "chat",
    "code",
    "reasoning",
    "vision",
    "stt",
    "tts",
    "image",
    "video",
    "embedding",
    "moderation",
    "decision",
)

CHAT_CAPABLE_MODALITIES = ("chat", "code", "reasoning", "vision")
PROVIDER_STATUSES = ("active", "stale", "deprecated_pending", "deprecated")

_FREE_TYPE_ALIASES = {
    "rate-limited free": "Rate-limited free",
    "rate-limited free (free trial)": "Rate-limited free (Free Trial)",
    "rate-limited free (experiment)": "Rate-limited free (Experiment)",
    "promo free": "Promo free (limited time)",
    "promo free (limited time)": "Promo free (limited time)",
    "trial credits": "Trial credits",
    "trial / free tokens": "Trial credits",
    "free developer tier": "Rate-limited free",
}

_NON_TOKEN_RE = re.compile(
    r"\b(?:mb|gb|tb|bytes?|minutes?|mins?|hours?|hrs?|seconds?|secs?|vram|ram|gpu|web design|audio)\b",
    re.I,
)
_CTX_NUM_RE = re.compile(r"(\d[\d,]*(?:\.\d+)?)\s*([KM])(?=\b|[^a-zA-Z])|(\d[\d,]*)(?:\s*tokens)?\b", re.I)

_NO_CARD_RE = re.compile(
    r"\b(?:no credit card|no-card|no card|card[- ]free|0 credit card|"
    r"without(?: requiring)? (?:a )?(?:credit card|payment method|card)|"
    r"without upfront payment)\b",
    re.I,
)
_CARD_REQ_RE = re.compile(
    r"(?<!no )(?<!no-)(?<!without )(?<!without a )\b(?:credit card required|card required|payment method required|verified payment method)\b",
    re.I,
)


def normalize_free_type(raw: Any, cost: str = "", notes: str = "") -> str:
    """Normalize any free_type label into CANONICAL_FREE_TYPES."""
    text = str(raw or "").strip()
    lower = text.lower()
    if lower in _FREE_TYPE_ALIASES:
        return _FREE_TYPE_ALIASES[lower]
    if lower == "permanent $0":
        combined = f"{cost} {notes}".lower()
        if any(w in combined for w in ("credit", "trial", "allowance")):
            return "Trial credits"
        return "Rate-limited free"
    if "promo" in lower:
        return "Promo free (limited time)"
    if "trial" in lower or "credit" in lower:
        return "Trial credits"
    return "Rate-limited free"


def parse_context_tokens(ctx_str: Any) -> Optional[int]:
    """Parse token-based context limits cleanly, returning None for non-token specs."""
    if isinstance(ctx_str, (int, float)) and not isinstance(ctx_str, bool):
        return int(ctx_str) if int(ctx_str) > 0 else None
    raw = str(ctx_str or "").strip()
    if not raw or raw in ("—", "-") or _NON_TOKEN_RE.search(raw):
        return None
    lower = raw.lower()
    if any(p in lower for p in ("not published", "not specified", "unknown", "model-dependent", "dynamic", "standard", "n/a")):
        if not re.search(r"\d+[KM]", raw, re.I):
            return None
    free_clause = raw.split("/")[0] if "/" in raw and "paid" in lower else raw
    matches = list(_CTX_NUM_RE.finditer(free_clause))
    if not matches:
        return None
    best = 0
    for m in matches:
        if m.group(1):
            num_str = m.group(1).replace(",", "")
            num = float(num_str)
            unit = m.group(2).upper()
            if "." in num_str:
                val = int(round(num * (1_048_576 if num == 1.0 and unit == "M" else (1_000_000 if unit == "M" else 1000))))
            elif unit == "M":
                val = int(round(num * 1_048_576))
            elif int(num) in (4, 8, 16, 32, 64, 128, 256, 512, 1024):
                val = int(num) * 1024
            else:
                val = int(num) * 1000
        else:
            val = int(m.group(3).replace(",", ""))
        if val > best:
            best = val
    return best or None


def format_context_short(tokens: Optional[int]) -> str:
    """Format an integer token count into compact display text (e.g. 128K, 1M)."""
    if not tokens or tokens <= 0:
        return ""
    if tokens >= 999_000:
        megs = tokens / 1_048_576 if tokens % 1_048_576 == 0 else tokens / 1_000_000
        return f"{megs:g}M"
    if tokens >= 1000:
        k = tokens // 1024 if tokens % 1024 == 0 else round(tokens / 1000)
        return f"{k}K"
    return str(tokens)


def infer_card_required(provider: Dict[str, Any], prefer_existing: bool = True) -> bool:
    """Resolve card_required strictly without losing negative clauses."""
    if prefer_existing and isinstance(provider.get("card_required"), bool):
        return provider["card_required"]
    cost_blob = " ".join(str(m.get("cost", "")) for m in provider.get("models", []))
    text = f"{provider.get('notes', '')} {cost_blob}"
    if _CARD_REQ_RE.search(text) and not _NO_CARD_RE.search(text):
        return True
    if "card required" in cost_blob.lower() and "no credit card" not in cost_blob.lower():
        return True
    if _NO_CARD_RE.search(text):
        return False
    return False


_RE_TTS = re.compile(r"\b(?:orpheus|aura|tts|cosyvoice|text-to-speech|speech-0[12])\b", re.I)
_RE_STT = re.compile(r"\b(?:whisper|nova-2|nova-3|universal-[123]|conformer|dictation|speech models|speech-to-text|stt|100mb audio|25mb audio)\b", re.I)
_RE_VIDEO = re.compile(r"(?:\b(?:wan2|wan3|video|happyhorse|kling|sora|veo)\b|wan[23]\.)", re.I)
_RE_IMAGE = re.compile(r"\b(?:flux|image-edit|image-preview|image|nano banana|seedream|sdxl|imagen|gpt 2\.6 flare|figma make|canva|framer)\b", re.I)
_RE_EMBED = re.compile(r"\b(?:embed|rerank|embedding|nemoretriever)\b|bge-|arctic-embed", re.I)
_RE_MOD = re.compile(r"\b(?:guard|shield|safeguard|gliner2?|pii|detector|moderation|safety)\b|qwen3guard|prompt-guard", re.I)
_RE_DECISION = re.compile(r"\b(?:decision|decider|decide|jev|clef|mobius-1|lingdt|raven-1)\b|\bd1\.\d+(?:-\w+)?\b|vllm-sr/d[123]", re.I)
_RE_VISION = re.compile(r"\b(?:vl|vision|omni|4\.6v|ocr|pixtral|lyria)\b|-vl\b|\bvl-", re.I)
_RE_REASONING = re.compile(r"(?<!no-)(?<!non-)\b(?:reasoning|qwq|inkling|thinking)\b|-r1\b|\br1-", re.I)
_RE_CODE = re.compile(r"\b(?:code|coder|qwencoder|codestral|devstral|starcoder2?|mimo|copilot|cursor|windsurf|kiro|trae|qoder|devin|laguna)\b|qwen3-coder|code-preview|k2\.6-code", re.I)


def infer_model_modality(provider: Dict[str, Any], model: Dict[str, Any]) -> str:
    """Classify model capability deterministically into MODEL_MODALITIES."""
    explicit = str(model.get("modality") or "").strip().lower()
    if explicit in MODEL_MODALITIES:
        return explicit

    pname = str(provider.get("name") or "").lower()
    name = str(model.get("name") or "")
    ctx = str(model.get("context") or "")
    cost = str(model.get("cost") or "").lower()
    combined = f"{name} {ctx}"

    if _RE_TTS.search(name):
        return "tts"
    if "deepgram" in pname and "flux" in name.lower():
        return "stt"
    if "assemblyai" in pname and ("universal" in name.lower() or "dictation" in name.lower()):
        return "stt"
    if _RE_STT.search(combined):
        return "stt"
    if _RE_MOD.search(name):
        return "moderation"
    if _RE_VIDEO.search(name):
        return "video"
    if _RE_IMAGE.search(name):
        return "image"
    if _RE_EMBED.search(name):
        return "embedding"
    if _RE_DECISION.search(name):
        return "decision"
    if _RE_VISION.search(name):
        return "vision"
    if _RE_REASONING.search(name):
        return "reasoning"
    if _RE_CODE.search(name):
        return "code"
    if ("coding" in cost or str(provider.get("artifact", "")).lower() == "code") and any(
        w in name.lower() for w in ("auto", "frontier", "basic models")
    ):
        return "code"
    return "chat"


def enrich_catalog_types(catalog_data: Dict[str, Any]) -> Dict[str, Any]:
    """Backfill canonical typed fields across every provider and model in-place."""
    catalog_data.pop("secondary", None)
    for p in catalog_data.get("providers", []):
        sample_cost = " ".join(str(m.get("cost", "")) for m in p.get("models", [])[:2])
        p["free_type"] = normalize_free_type(p.get("free_type"), cost=sample_cost, notes=p.get("notes", ""))
        p["card_required"] = infer_card_required(p, prefer_existing=isinstance(p.get("card_required"), bool))
        if p.get("status") not in PROVIDER_STATUSES:
            p["status"] = "deprecated" if p.get("dead") else "active"
        if not isinstance(p.get("failure_streak"), int) or p["failure_streak"] < 0:
            p["failure_streak"] = 2 if p["status"] == "deprecated" else 0
        for m in p.get("models", []):
            m["modality"] = infer_model_modality(p, m)
            ctx_tok = parse_context_tokens(m.get("context"))
            m["context_tokens"] = ctx_tok
    return catalog_data
