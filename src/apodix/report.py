"""Render a Report as terminal text, Markdown (for a PR comment) or JSON."""

from __future__ import annotations

import json
from dataclasses import asdict

from .verify import MISSING, PROVEN, UNPROVEN, Report

_ICON = {PROVEN: "✓", MISSING: "✗", UNPROVEN: "!"}
_LABEL = {PROVEN: "Proven", MISSING: "Missing", UNPROVEN: "Unproven"}
_ANSI = {PROVEN: "32", MISSING: "31", UNPROVEN: "33", "dim": "2", "bold": "1"}


def _paint(text: str, key: str, color: bool) -> str:
    return f"\033[{_ANSI[key]}m{text}\033[0m" if color else text


def _where(o) -> str:
    depth = f" (depth {o.depth})" if o.depth > 1 else ""
    return f"{o.file}:{o.line}, {o.description}{depth}"


def _summary(report: Report) -> str:
    verdict = "Done." if report.done else "Not done yet."
    return f"{report.proven} of {len(report.results)} proven. {verdict}"


def render_text(report: Report, color: bool = False) -> str:
    out = [
        _paint(f"Read {len(report.results)} acceptance criteria from {report.criteria_file}", "dim", color),
    ]
    if report.tests_total == 0:
        out.append(_paint("No tests found yet. Write tests and mark each with @pytest.mark.covers(\"R1\").", "dim", color))
    elif report.tests_total == report.tests_passed:
        out.append(_paint(f"Ran {report.tests_total} tests, all passing", "dim", color))
    else:
        out.append(_paint(f"Ran {report.tests_total} tests, {report.tests_total - report.tests_passed} failing", "dim", color))
    for problem in report.lock_problems:
        out.append(_paint(f"! The criteria changed since they were locked: {problem}", UNPROVEN, color))
    if report.lock_problems:
        out.append(_paint("  If the change is intended, review it and run `apodix lock` again.", "dim", color))
    out.append("")

    for r in report.results:
        out.append(_paint(f"{_ICON[r.verdict]} {r.id}  {r.text}", r.verdict, color))
        out.append(_paint(f"    {_LABEL[r.verdict]}. {r.reason}", "dim", color))
        if r.verdict == PROVEN and r.caught:
            c = r.caught[0]
            out.append(_paint(f"    caught: {_where(c)}", "dim", color))
        for s in r.survived[:3]:
            out.append(_paint(f"    survived: {_where(s)}", "dim", color))
        if len(r.survived) > 3:
            out.append(_paint(f"    …and {len(r.survived) - 3} more survived", "dim", color))
        if r.hint:
            out.append(_paint(f"    hint: {r.hint}", "dim", color))
        if r.scope:
            out.append(_paint(f"    scope: only {', '.join(r.scope)} was judged (named with [in: ...]; check it is the right code)", "dim", color))
        if r.tests:
            out.append(_paint(f"    tests: {', '.join(r.tests)}", "dim", color))
    out += ["", _paint(_summary(report), "bold", color)]
    return "\n".join(out)


def render_markdown(report: Report) -> str:
    rows = ["| Criterion | Verdict | Evidence |", "|---|---|---|"]
    for r in report.results:
        evidence = r.reason
        if r.verdict == PROVEN and r.caught:
            evidence += f" Example: {_where(r.caught[0])}."
        elif r.survived:
            evidence += f" Survived: {_where(r.survived[0])}."
        if r.hint:
            evidence += f" Hint: {r.hint}"
        if r.scope:
            evidence += f" Scope: only {', '.join(r.scope)} was judged."
        rows.append(f"| **{r.id}** {r.text} | {_ICON[r.verdict]} {_LABEL[r.verdict]} | {evidence} |")
    warnings = [f"> **Criteria changed since they were locked:** {p}" for p in report.lock_problems]
    return "\n".join([f"### Apodix: {_summary(report)}", "", *warnings, *([""] if warnings else []), *rows])


def render_json(report: Report) -> str:
    data = asdict(report)
    data["proven_count"] = report.proven
    data["done"] = report.done
    return json.dumps(data, indent=2, ensure_ascii=False)
