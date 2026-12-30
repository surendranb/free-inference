"""One budget per API quota: requests per minute, tokens per minute, requests per day.

The key this engine runs on has published limits. On 20 Dec 2026 the usage
page showed the engine running past them:

    Gemini 3.5 Flash Lite   15 / 15 RPM     111K / 250K TPM    129 / 500 RPD
    Gemini Decision 1       10 / 200 RPM     53K /  50K TPM     70 / 10K RPD
    Antigravity (agents)     3 / 60 RPM     361K / 100K TPM     31 / 100 RPD

The same key also has quota on Gemini 3.1 Flash Lite (15 / 250K / 500), Gemini
3.6 Flash and 2.5 Flash (5 / 250K / 20 each), Gemini 2.5 Flash-Lite (10 / 250K
/ 20), Gemma 4 26B and 31B (30 / 16K / 14.4K each) and Gemini Decision 2 and 1
(200 / 50K / 10K each). Models with zero free-tier quota (2 Flash, 2.5 Pro,
3.1 Pro, 4 Carbon/Neon, Nano Banana, Lyria, Genie, TTS) are refused.

The engine paced requests only. The limit it broke was tokens: one browser
agent run uses 90K-230K tokens, and two ran at once against a 100K-per-minute
limit. A throttled agent then ran past the engine's own timeout and was
recorded as AGENT_TIMEOUT or AGENT_INCOMPLETE.

Every model call takes its tokens from a budget before it starts and waits
when the minute is full. Limits are data: override any of them with the
ENGINE_LIMITS environment variable, as JSON, for example
    {"agent": {"tpm": 200000, "rpd": 200}}
"""

from __future__ import annotations

from collections import deque
import json
import os
import threading
import time
from typing import Any, Deque, Dict, Optional, Tuple

WINDOW_S = 60.0

DEFAULT_LIMITS: Dict[str, Dict[str, int]] = {
    "text": {"rpm": 15, "tpm": 250_000, "rpd": 500},        # per Flash-Lite model in the cascade
    "gemma": {"rpm": 30, "tpm": 16_000, "rpd": 14_400},     # per Gemma model: small prompts only
    "decision": {"rpm": 200, "tpm": 50_000, "rpd": 10_000},   # per decision model
    "embedding": {"rpm": 100, "tpm": 30_000, "rpd": 1_000},
    "agent": {"rpm": 60, "tpm": 100_000, "rpd": 100},
}
# Per-model quotas from the shared fleet key's AI Studio free-tier table.
# The Flash-Lite models are 15 RPM / 500 RPD; the Flash models are 5 RPM /
# 20 RPD and the 2.5 Flash-Lite 10 RPM / 20 RPD, so they must not share one
# "text" bucket. Gemma takes small prompts only (16K TPM).
MODEL_LIMITS: Dict[str, Dict[str, int]] = {
    "gemini-3.5-flash-lite": {"rpm": 15, "tpm": 250_000, "rpd": 500},
    "gemini-3.1-flash-lite": {"rpm": 15, "tpm": 250_000, "rpd": 500},
    "gemini-3.6-flash": {"rpm": 5, "tpm": 250_000, "rpd": 20},
    "gemini-2.5-flash": {"rpm": 5, "tpm": 250_000, "rpd": 20},
    "gemini-2.5-flash-lite": {"rpm": 10, "tpm": 250_000, "rpd": 20},
    "gemma-4-26b-a4b-it": {"rpm": 30, "tpm": 16_000, "rpd": 14_400},
    "gemma-4-31b-it": {"rpm": 30, "tpm": 16_000, "rpd": 14_400},
    "gemini-decision-2": {"rpm": 200, "tpm": 50_000, "rpd": 10_000},
    "gemini-decision-1": {"rpm": 200, "tpm": 50_000, "rpd": 10_000},
    "gemini-embedding-1": {"rpm": 100, "tpm": 30_000, "rpd": 1_000},
    "gemini-2.5-pro": {"rpm": 0, "tpm": 0, "rpd": 0},
}
# Models with zero free-tier quota on this key: never called. Media models
# (Nano Banana, Lyria, Genie, TTS) are matched by marker.
ZERO_QUOTA_MODELS = frozenset({
    "gemini-2-flash", "gemini-2-flash-lite", "gemini-2.5-pro", "gemini-3.1-pro",
    "gemini-3.1-pro-preview", "gemini-4-carbon", "gemini-4-neon",
})
ZERO_QUOTA_MARKERS = ("nano-banana", "lyria", "genie", "tts")
# The engine aims below the published limit: other jobs share the key.
HEADROOM = 0.9


def is_zero_quota(model: Optional[str]) -> bool:
    name = str(model or "").strip().lower()
    return name in ZERO_QUOTA_MODELS or any(marker in name for marker in ZERO_QUOTA_MARKERS)


class BudgetExhausted(RuntimeError):
    """The daily request budget for this quota is used up."""


def estimate_tokens(text: Any) -> int:
    """Rough token count for a prompt: about 4 characters per token."""
    return max(1, len(str(text or "")) // 4)


class Budget:
    def __init__(self, name: str, rpm: int, tpm: int, rpd: int) -> None:
        self.name = name
        self.enabled = rpm > 0 and tpm > 0 and rpd > 0
        self.rpm = max(1, int(rpm * HEADROOM)) if self.enabled else 0
        self.tpm = max(1, int(tpm * HEADROOM)) if self.enabled else 0
        self.rpd = int(rpd)
        self._lock = threading.Lock()
        self._events: Deque[Tuple[float, int, int]] = deque()   # (time, requests, tokens)
        self._cooldown_until = 0.0
        self.requests = 0
        self.tokens = 0
        self.waited_s = 0.0
        self.peak_tokens_per_minute = 0
        self.throttled = 0   # 429/503 answers from the API

    def _trim(self, now: float) -> None:
        while self._events and self._events[0][0] <= now - WINDOW_S:
            self._events.popleft()

    def _window(self) -> Tuple[int, int]:
        return sum(e[1] for e in self._events), sum(e[2] for e in self._events)

    def acquire(self, tokens: int = 0, sleep=time.sleep, clock=time.monotonic, deadline_at: Optional[float] = None) -> float:
        """Wait until one request of `tokens` fits in the current minute. Returns seconds waited.

        With `deadline_at` (a clock() instant), the wait is abandoned once the
        deadline passes so a wall-clock budget can never be outlasted by quota pacing.
        """
        tokens = max(0, int(tokens))
        waited = 0.0
        while True:
            with self._lock:
                now = clock()
                if deadline_at is not None and now >= deadline_at:
                    raise BudgetExhausted(f"{self.name}: wall-clock deadline reached")
                if not self.enabled:
                    raise BudgetExhausted(f"{self.name}: zero quota on this key")
                self._trim(now)
                if self.requests >= self.rpd:
                    raise BudgetExhausted(f"{self.name}: daily budget of {self.rpd} requests is used up")
                reqs, toks = self._window()
                # A single request larger than the minute limit can never fit: let
                # it through when the window is empty, so it is not blocked forever.
                fits = reqs < self.rpm and (toks + tokens <= self.tpm or reqs == 0)
                if now >= self._cooldown_until and fits:
                    self._events.append((now, 1, tokens))
                    self.requests += 1
                    self.tokens += tokens
                    self.peak_tokens_per_minute = max(self.peak_tokens_per_minute, toks + tokens)
                    self.waited_s += waited
                    return waited
                wait = max(self._cooldown_until - now, 0.0)
                if not fits and self._events:
                    wait = max(wait, self._events[0][0] + WINDOW_S - now)
                wait = max(wait, 0.25)
                if deadline_at is not None:
                    wait = min(wait, max(0.25, deadline_at - now))
            sleep(wait)
            waited += wait

    def has_room(self, tokens: int = 0, clock=time.monotonic) -> bool:
        """True when a request of `tokens` could start now without waiting."""
        with self._lock:
            now = clock()
            self._trim(now)
            reqs, toks = self._window()
            return (
                self.enabled
                and now >= self._cooldown_until
                and self.requests < self.rpd
                and reqs < self.rpm
                and toks + max(0, int(tokens)) <= self.tpm
            )

    def can_ever_fit(self, tokens: int) -> bool:
        """False when one request is larger than this model's whole minute."""
        return self.enabled and max(0, int(tokens)) <= self.tpm

    def add_tokens(self, tokens: int, clock=time.monotonic) -> None:
        """Charge tokens found out after the call (actual use above the estimate)."""
        tokens = int(tokens)
        if tokens <= 0:
            return
        with self._lock:
            now = clock()
            self._trim(now)
            self._events.append((now, 0, tokens))
            self.tokens += tokens
            self.peak_tokens_per_minute = max(self.peak_tokens_per_minute, self._window()[1])

    def cooldown(self, seconds: float, clock=time.monotonic) -> None:
        """The API answered 429 or 503: nothing on this budget starts until the delay has passed."""
        with self._lock:
            self.throttled += 1
            self._cooldown_until = max(self._cooldown_until, clock() + max(0.0, float(seconds)))

    def snapshot(self) -> Dict[str, Any]:
        return {
            "limits": {"rpm": self.rpm, "tpm": self.tpm, "rpd": self.rpd},
            "requests": self.requests,
            "tokens": self.tokens,
            "peak_tokens_per_minute": self.peak_tokens_per_minute,
            "waited_s": round(self.waited_s, 1),
            "throttled_by_api": self.throttled,
        }


_BUDGETS: Dict[str, Budget] = {}
_REGISTRY_LOCK = threading.Lock()


def _limits_for(kind: str, model: Optional[str] = None) -> Dict[str, int]:
    if model and is_zero_quota(model):
        limits = {"rpm": 0, "tpm": 0, "rpd": 0}
    elif model and model in MODEL_LIMITS:
        limits = dict(MODEL_LIMITS[model])
    elif kind == "text" and str(model or "").startswith("gemma"):
        limits = dict(DEFAULT_LIMITS["gemma"])
    else:
        limits = dict(DEFAULT_LIMITS[kind])
    raw = os.environ.get("ENGINE_LIMITS")
    if raw:
        try:
            limits.update({k: int(v) for k, v in (json.loads(raw).get(kind) or {}).items() if k in limits})
        except (ValueError, AttributeError, TypeError):
            pass
    return limits


def get_budget(kind: str, model: Optional[str] = None) -> Budget:
    """Budget for a quota family. Each model in the cascade has its own quota."""
    name = f"{kind}:{model}" if model else kind
    with _REGISTRY_LOCK:
        if name not in _BUDGETS:
            _BUDGETS[name] = Budget(name, **_limits_for(kind, model))
        return _BUDGETS[name]


def order_by_room(kind: str, models: list, tokens: int) -> list:
    """Models that can take this request now come first; zero-quota models are dropped.

    This spreads the night over every model the key has quota for, in place of
    waiting on the first one. The original order is kept inside each group.
    """
    enabled = [m for m in models if get_budget(kind, m).enabled]
    usable = [m for m in enabled if get_budget(kind, m).can_ever_fit(tokens)] or enabled
    ready = [m for m in usable if get_budget(kind, m).has_room(tokens)]
    return ready + [m for m in usable if m not in ready]


def usage_snapshot() -> Dict[str, Any]:
    with _REGISTRY_LOCK:
        return {name: b.snapshot() for name, b in sorted(_BUDGETS.items())}
