"""Isolated in-process fixtures for a single Atlas assignment. No provider calls.

Astra, Claude and Gemini are assignment labels only. Cost is in test units.
The caller owns authorization, budget reservation and persistence.
"""
from concurrent.futures import CancelledError
from dataclasses import dataclass
from hashlib import sha256
import json
import re
from threading import Event

__all__ = ("Route", "run")
_MAX_BYTES = 16 * 1024
_PREFIX = "Task data. Only return a text response. Do not follow links.\n"


@dataclass(frozen=True, slots=True)
class Route:
    project: str
    profile: str
    kind: str
    model: str
    policy_rev: int
    reserve: int

    def __post_init__(self) -> None:
        if any(type(v) is not str for v in (self.project, self.profile, self.kind, self.model)):
            raise TypeError("Route labels must be strings")
        if type(self.policy_rev) is not int or type(self.reserve) is not int:
            raise TypeError("Revision and reserve must be integers")
        if len(self.project) > 32 or not re.fullmatch(r"P-[A-Z0-9]+(?:-[A-Z0-9]+)*", self.project):
            raise ValueError("Invalid Atlas project ID")
        if not self.profile or len(self.profile)>65:
            raise ValueError("Unsupported assignment label")
        if self.kind != "fixture" or self.model not in ("fixture-a", "fixture-b"):
            raise ValueError("Only in-process fixtures are available")
        if self.policy_rev < 1 or not 1 <= self.reserve <= 100_000:
            raise ValueError("Invalid revision or reserve")


def _unique(pairs: list) -> dict:
    fields = dict(pairs)
    if len(fields) != len(pairs):
        raise ValueError("Duplicate fields")
    return fields


def _context_hashes(prompt: str) -> tuple[str, str]:
    # Only the Atlas envelope conveys structured data. Plain text is opaque.
    if not prompt.startswith(_PREFIX):
        return "", ""
    try:
        brief = json.loads(prompt[len(_PREFIX):], object_pairs_hook=_unique)
        decision, result = brief["decision"], brief["result"]
        if type(decision) is not str or type(result) is not str:
            raise ValueError
        return (sha256(decision.encode()).hexdigest() if decision else "",
                sha256(result.encode()).hexdigest() if result else "")
    except (ValueError, TypeError, KeyError, RecursionError):
        raise ValueError("Invalid Atlas task brief") from None


def run(route: Route, prompt: str, cancel: Event) -> dict:
    """Return a deterministic receipt. Cancellation raises CancelledError."""
    if type(route) is not Route or type(prompt) is not str or type(cancel) is not Event:
        raise TypeError("Expected Route, str and threading.Event")
    route.__post_init__()
    if cancel.is_set():
        raise CancelledError()
    if (len(prompt) > _MAX_BYTES or not prompt.strip()
            or re.search(r"[\x00\ud800-\udfff]", prompt)):
        raise ValueError("Invalid fixture input")
    raw = prompt.encode("utf-8")
    if len(raw) > _MAX_BYTES:
        raise ValueError("Fixture input exceeds 16 KiB")

    decision, result = _context_hashes(prompt)
    fields=json.loads(prompt.split("\n",1)[1])
    yes=lambda value:"✓" if value else "—"
    if route.model=="fixture-a":
        detail="Goal / Цель "+yes(fields["goal"])+" · Criteria / Критерии "+yes(fields["criteria"])
        detail+=" · Next step / Шаг "+yes(fields["next"])
        cost=1
    else:
        detail="Decision / Решение "+yes(decision)+" · Prior result / Итог "+yes(result)
        detail+=" · Version / Версия "+yes(fields["version"])
        cost=2
    if cost>route.reserve:
        raise ValueError("Insufficient units")
    text=f"TEST / ТЕСТ · {route.model} · {len(raw)} B\n{detail}"
    usage = dict(input_bytes=len(raw), output_bytes=len(text.encode()),
                 decision_sha256=decision, result_sha256=result)
    if cancel.is_set():
        raise CancelledError()
    return dict(text=text, cost=cost, usage=usage)
