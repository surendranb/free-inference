"""One budget per API quota: requests per minute, tokens per minute, requests per day.

The key this engine runs on has published limits. On 20 Dec 2026 the usage
page showed the engine running past them:

    Gemini 3.5 Flash Lite   15 / 15 RPM     111K / 250K TPM    129 / 500 RPD
    Gemini Decision 1       10 / 200 RPM     53K /  50K TPM     70 / 10K RPD
    Antigravity (agents)     3 / 60 RPM     361K / 100K TPM     31 / 100 RPD

The same key also has quota on Gemini 3.1 Flash Lite (15 / 250K / 500), Gemini
Decision 2 (200 / 50K / 10K) and Gemma 4 26B and 31B (30 / 16K / 14.4K each).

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
    "text": {"rpm": 15, "tpm": 250_000, "rpd": 500},        # per text model in the cascade
    "gemma": {"rpm": 30, "tpm": 16_000, "rpd": 14_400},     # per Gemma model: small prompts only
    "decision": {"rpm": 200, "tpm": 50_000, "rpd": 10_000},   # per decision model
    "agent": {"rpm": 60, "tpm": 100_000, "rpd": 100},
}
# The engine aims below the published limit: other jobs share the key.
HEADROOM = 0.9


class BudgetExhausted(RuntimeError):
    """The daily request budget for this quota is used up."""


def estimate_tokens(text: Any) -> int:
    """Rough token count for a prompt: about 4 characters per token."""
    return max(1, len(str(text or "")) // 4)


class Budget:
    def __init__(self, name: str, rpm: int, tpm: int, rpd: int) -> None:
        self.name = name
        self.rpm = max(1, int(rpm * HEADROOM))
        self.tpm = max(1, int(tpm * HEADROOM))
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

    def acquire(self, tokens: int = 0, sleep=time.sleep, clock=time.monotonic) -> float:
        """Wait until one request of `tokens` fits in the current minute. Returns seconds waited."""
        tokens = max(0, int(tokens))
        waited = 0.0
        while True:
            with self._lock:
                now = clock()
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
            sleep(wait)
            waited += wait

    def has_room(self, tokens: int = 0, clock=time.monotonic) -> bool:
        """True when a request of `tokens` could start now without waiting."""
        with self._lock:
            now = clock()
            self._trim(now)
            reqs, toks = self._window()
            return (
                now >= self._cooldown_until
                and self.requests < self.rpd
                and reqs < self.rpm
                and toks + max(0, int(tokens)) <= self.tpm
            )

    def can_ever_fit(self, tokens: int) -> bool:
        """False when one request is larger than this model's whole minute."""
        return max(0, int(tokens)) <= self.tpm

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


def _limits_for(kind: str) -> Dict[str, int]:
    limits = dict(DEFAULT_LIMITS[kind])
    raw = os.environ.get("ENGINE_LIMITS")
    if raw:
        try:
            limits.update({k: int(v) for k, v in (json.loads(raw).get(kind) or {}).items() if k in limits})
        except (ValueError, AttributeError, TypeError):
            pass
    return limits


def get_budget(kind: str, model: Optional[str] = None) -> Budget:
    """Budget for a quota family. Each text model in the cascade has its own quota."""
    if kind == "text" and str(model or "").startswith("gemma"):
        kind = "gemma"
    name = f"{kind}:{model}" if model else kind
    with _REGISTRY_LOCK:
        if name not in _BUDGETS:
            _BUDGETS[name] = Budget(name, **_limits_for(kind))
        return _BUDGETS[name]


def order_by_room(kind: str, models: list, tokens: int) -> list:
    """Models that can take this request now come first; models it can never fit are dropped.

    This spreads the night over every model the key has quota for, in place of
    waiting on the first one. The original order is kept inside each group.
    """
    usable = [m for m in models if get_budget(kind, m).can_ever_fit(tokens)] or list(models)
    ready = [m for m in usable if get_budget(kind, m).has_room(tokens)]
    return ready + [m for m in usable if m not in ready]


def usage_snapshot() -> Dict[str, Any]:
    with _REGISTRY_LOCK:
        return {name: b.snapshot() for name, b in sorted(_BUDGETS.items())}
