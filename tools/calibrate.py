"""Calibration harness: score the same criterion with real tests and with the same tests stripped of assertions.

usage: python harness.py PROJECT_DIR SPEC.json
SPEC: {"R1": {"text": "...", "tests": ["tests/test_x.py::test_a", ...], "in": ["func"]}, ...}
Tests that execute code but assert nothing can only catch changes that crash. A good threshold separates the two.
"""
import ast
import json
import shutil
import sys
import tempfile
from pathlib import Path

from apodix import verify as V
from apodix.criteria import Criterion
from apodix.link import TestCase


class _Strip(ast.NodeTransformer):
    def visit_Assert(self, node):
        # keep evaluating the asserted expression (the code under test still runs), just never check it
        return ast.copy_location(ast.Expr(node.test), node)


def strip_asserts(path: Path) -> None:
    tree = _Strip().visit(ast.parse(path.read_text(encoding="utf-8")))
    path.write_text(ast.unparse(ast.fix_missing_locations(tree)), encoding="utf-8")


def score(project: Path, spec: dict) -> dict:
    criteria = [Criterion(cid, s["text"], tuple(s.get("in", ()))) for cid, s in spec.items()]
    tests = [TestCase(t.split("::", 1)[0], t.split("::", 1)[1], (cid,)) for cid, s in spec.items() for t in s["tests"]]
    (project / "criteria.md").write_text("\n".join(f"- {c.id}: {c.text}" for c in criteria) + "\n", encoding="utf-8")
    original = V.discover_tests, V.load_criteria
    V.discover_tests, V.load_criteria = (lambda _p: tests), (lambda _p: criteria)
    try:
        report = V.verify(project, min_score=0.0, max_mutants=150)
    finally:
        V.discover_tests, V.load_criteria = original
    return {r.id: (round(r.score, 3), r.killed, r.total, r.invalid, r.verdict, r.reason[:80], round(r.assertion_score, 3)) for r in report.results}


def expand(project: Path, spec: dict) -> dict:
    """A test given as a bare file (no ::) means every test in that file."""
    from apodix.link import discover_tests as real_discover
    found = real_discover(project)
    for s in spec.values():
        tests = []
        for t in s["tests"]:
            tests += [c.nodeid for c in found if c.file == t or c.nodeid == t or c.nodeid.startswith(t + "::")] or [t]
        s["tests"] = tests
    return spec


def main(project: str, spec_file: str) -> None:
    project = Path(project)
    spec = expand(project, json.loads(Path(spec_file).read_text(encoding="utf-8")))
    files = {t.split("::")[0] for s in spec.values() for t in s["tests"]}
    saved = {f: (project / f).read_text(encoding="utf-8") for f in files}
    criteria_file = project / "criteria.md"   # the harness writes its own criteria there, so put the original back
    had_criteria = criteria_file.read_text(encoding="utf-8") if criteria_file.exists() else None
    out = {}
    try:
        for label, strip in (("real", False), ("no-asserts", True)):
            if strip:   # in place (the project is installed from this folder), restored in `finally`
                for f in files:
                    strip_asserts(project / f)
            out[label] = score(project, spec)
    finally:
        for f, text in saved.items():
            (project / f).write_text(text, encoding="utf-8")
        if had_criteria is None:
            criteria_file.unlink(missing_ok=True)
        else:
            criteria_file.write_text(had_criteria, encoding="utf-8")
    print(f"{'criterion':10} {'tests':>5} {'real':>6} {'real(assert)':>13} {'no-assert':>10} {'no-assert(assert)':>18}")
    for cid in spec:
        a, b = out["real"][cid], out["no-asserts"][cid]
        note = b[5] if b[2] == 0 else (a[5] if a[2] == 0 else "")
        print(f"{cid:10} {len(spec[cid]['tests']):>5} {a[0]:>6.0%} {a[6]:>13.0%} {b[0]:>10.0%} {b[6]:>18.0%} {note}")


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2])
