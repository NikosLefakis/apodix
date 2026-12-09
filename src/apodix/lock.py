"""Lock the acceptance criteria, so a change to them cannot go unnoticed.

An agent that cannot make the tests catch a change might be tempted to edit the criterion instead (drop it,
reword it, narrow it with [in: ...]). `apodix lock` records a fingerprint of every criterion in criteria.lock,
which belongs in version control. `apodix verify` then refuses to say "done" when the criteria no longer match.
Whoever changes the criteria on purpose runs `apodix lock` again, and the change shows up in the diff of the lock file.

The lock is not a secret: an agent with a shell can still run `apodix lock`. It makes a silent edit visible
to a reviewer or to CI, it does not stop a determined one. The MCP server has no lock tool for that reason.
"""

from __future__ import annotations

import hashlib
import json
from pathlib import Path

from .criteria import Criterion

LOCK_VERSION = 1


def lock_path(criteria_path: Path) -> Path:
    return criteria_path.with_suffix(".lock")


def fingerprint(criterion: Criterion) -> str:
    canonical = json.dumps([criterion.id, criterion.text, list(criterion.targets)], ensure_ascii=False)
    return hashlib.sha256(canonical.encode("utf-8")).hexdigest()


def write_lock(criteria_path: Path, criteria: list[Criterion]) -> Path:
    path = lock_path(criteria_path)
    data = {"version": LOCK_VERSION, "criteria": {c.id: fingerprint(c) for c in criteria}}
    path.write_text(json.dumps(data, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    return path


def check_lock(criteria_path: Path, criteria: list[Criterion]) -> list[str] | None:
    """None when there is no lock. Otherwise what differs from it (an empty list means the criteria match)."""
    path = lock_path(criteria_path)
    if not path.exists():
        return None
    try:
        locked = json.loads(path.read_text(encoding="utf-8"))["criteria"]
    except (ValueError, KeyError, TypeError):
        return [f"{path.name} cannot be read. Run `apodix lock` again once the criteria are right."]
    current = {c.id: fingerprint(c) for c in criteria}
    problems = [f"{cid} is in {path.name} but no longer in the criteria" for cid in locked if cid not in current]
    problems += [f"{cid} was added after the lock" for cid in current if cid not in locked]
    problems += [f"{cid} was changed after the lock (text or [in: ...])"
                 for cid in current if cid in locked and locked[cid] != current[cid]]
    return problems
