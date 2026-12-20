"""Judge the night: decide whether tonight's catalog may replace last night's.

A run that exits cleanly is not the same as a good run. The judge compares the
catalog the engine produced with the one it started from and returns a verdict:

- "failed":   the new catalog is worse than the old one in a way that must not
              be published (a broken field contract, data that went backwards).
              The engine keeps last night's catalog and raises.
- "degraded": the catalog is safe to publish, but the night verified too little.
              The engine saves the work it did and reports why.
- "ok":       publish.
"""

from __future__ import annotations

from datetime import date, timedelta
from typing import Any, Dict, List, Optional

from core.contracts import catalog_contract_issues

# A provider that could not be verified for this many nights in a row is marked
# stale, so the site stops presenting it as freshly verified.
STALE_AFTER_NIGHTS = 3
# Share of active providers that must carry a verification from the last 48 hours.
MIN_COVERAGE = 0.85
# One night may not remove more than this share of providers or models.
MAX_PROVIDER_DROP = 0.10
MAX_MODEL_DROP = 0.25


def _is_retired(p: Dict[str, Any]) -> bool:
    return bool(p.get("dead")) or p.get("status") == "deprecated"


def update_verification_streaks(catalog: Dict[str, Any], results: List[Dict[str, Any]]) -> List[str]:
    """Count consecutive unverified nights per provider and mark stale ones.

    Returns the names of providers newly marked stale.
    """
    by_name = {r.get("provider"): r for r in results}
    newly_stale: List[str] = []
    for p in catalog.get("providers", []):
        res = by_name.get(p.get("name"))
        if res is None:
            continue  # not audited tonight: no evidence either way
        if res.get("write_applied"):
            p["unverified_streak"] = 0
            if p.get("status") == "stale":
                p["status"] = "active"
                p.pop("status_reason", None)
            continue
        if res.get("status") != "inconclusive":
            continue  # deprecation path keeps its own streak
        streak = int(p.get("unverified_streak") or 0) + 1
        p["unverified_streak"] = streak
        if streak >= STALE_AFTER_NIGHTS and p.get("status") in (None, "active"):
            p["status"] = "stale"
            p["status_reason"] = (
                f"Not verified for {streak} nights in a row; last verified {p.get('verified', 'unknown')}."
            )
            newly_stale.append(p.get("name", "?"))
    return newly_stale


def _regressions(prev: Dict[str, Any], new: Dict[str, Any]) -> List[str]:
    """Ways the new catalog is older or smaller than the previous one."""
    issues: List[str] = []
    prev_by = {p.get("name"): p for p in prev.get("providers", [])}
    new_by = {p.get("name"): p for p in new.get("providers", [])}

    removed = sorted(set(prev_by) - set(new_by))
    if prev_by and len(removed) > max(1, int(len(prev_by) * MAX_PROVIDER_DROP)):
        issues.append(f"{len(removed)} of {len(prev_by)} providers disappeared in one night: {removed[:5]}")

    older = []
    for name, np_ in new_by.items():
        pp = prev_by.get(name)
        if not pp:
            continue
        if str(np_.get("verified") or "") < str(pp.get("verified") or ""):
            older.append(f"{name} ({pp.get('verified')} -> {np_.get('verified')})")
    if older:
        issues.append(f"{len(older)} provider(s) carry an older verified date than before: {older[:5]}")

    prev_models = sum(len(p.get("models") or []) for p in prev.get("providers", []))
    new_models = sum(len(p.get("models") or []) for p in new.get("providers", []))
    if prev_models and new_models < prev_models * (1 - MAX_MODEL_DROP):
        issues.append(f"model count fell from {prev_models} to {new_models} in one night")
    return issues


def judge_night(
    prev: Dict[str, Any],
    new: Dict[str, Any],
    results: List[Dict[str, Any]],
    today: Optional[str] = None,
) -> Dict[str, Any]:
    today = today or date.today().isoformat()
    cutoff = (date.fromisoformat(today) - timedelta(days=1)).isoformat()

    active = [p for p in new.get("providers", []) if not _is_retired(p)]
    fresh = [p for p in active if str(p.get("verified") or "") >= cutoff]
    coverage = (len(fresh) / len(active)) if active else 0.0
    dates = sorted(str(p.get("verified")) for p in active if p.get("verified"))
    oldest_age = (date.fromisoformat(today) - date.fromisoformat(dates[0])).days if dates else None

    browser = [
        r for r in results
        if "chrome" in str((r.get("agent_meta") or {}).get("acquisition_mode") or r.get("acquisition_mode") or "")
    ]
    browser_ok = [r for r in browser if not r.get("error_code")]
    inconclusive = [r.get("provider") for r in results if r.get("status") == "inconclusive"]

    metrics = {
        "providers_active": len(active),
        "providers_verified_48h": len(fresh),
        "coverage_48h": round(coverage, 3),
        "oldest_active_verified": dates[0] if dates else None,
        "oldest_active_age_days": oldest_age,
        "audited": len(results),
        "inconclusive": len(inconclusive),
        "inconclusive_providers": inconclusive,
        "browser_attempts": len(browser),
        "browser_ok": len(browser_ok),
        "stale_providers": sorted(p.get("name") for p in new.get("providers", []) if p.get("status") == "stale"),
        "card_changes_blocked": sorted(r.get("provider") for r in results if r.get("card_change_blocked")),
    }

    blocking = [f"field contract: {i}" for i in catalog_contract_issues(new)[:10]]
    blocking += [f"regression: {i}" for i in _regressions(prev, new)]

    warnings: List[str] = []
    if results and coverage < MIN_COVERAGE:
        warnings.append(
            f"coverage {coverage:.0%} is below {MIN_COVERAGE:.0%}: "
            f"{len(fresh)} of {len(active)} active providers verified in the last 48 hours"
        )
    if browser and not browser_ok:
        warnings.append(f"the browser route failed on all {len(browser)} attempts")

    verdict = "failed" if blocking else ("degraded" if warnings else "ok")
    return {"verdict": verdict, "blocking": blocking, "warnings": warnings, "metrics": metrics}
