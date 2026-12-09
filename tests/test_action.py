"""The pull request comment script, run against a stub `gh` that records what it was asked to do."""

import os
import shutil
import stat
import subprocess
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
SCRIPT = ROOT / "action_scripts" / "post_comment.sh"

pytestmark = pytest.mark.skipif(sys.platform == "win32" or not shutil.which("bash"), reason="needs a POSIX bash")

STUB = """#!/usr/bin/env bash
echo "$@" >> "$STUB_LOG"
if [[ "$*" == *"--paginate"* ]]; then
  [ -n "${STUB_EXISTING:-}" ] && echo "$STUB_EXISTING"
  exit 0
fi
[ "${STUB_FAIL:-}" = "1" ] && exit 1
exit 0
"""


def _run(tmp_path, **env):
    stub = tmp_path / "bin" / "gh"
    stub.parent.mkdir()
    stub.write_text(STUB)
    stub.chmod(stub.stat().st_mode | stat.S_IEXEC)
    report = tmp_path / "report.md"
    report.write_text("### Apodix: 3 of 3 proven. Done.\n")
    log = tmp_path / "calls.log"
    base = {**os.environ, "PATH": f"{stub.parent}{os.pathsep}{os.environ['PATH']}", "STUB_LOG": str(log),
            "GH_TOKEN": "x", "REPO": "o/r", "PR_NUMBER": "7", "REPORT": str(report)}
    base.update(env)
    done = subprocess.run(["bash", str(SCRIPT)], env=base, capture_output=True, text=True, timeout=30)
    return done, (log.read_text() if log.exists() else "")


def test_the_first_run_creates_a_comment_with_the_marker(tmp_path):
    done, calls = _run(tmp_path)
    assert done.returncode == 0
    assert "-X POST repos/o/r/issues/7/comments" in calls
    assert "apodix-report" in calls and "PATCH" not in calls


def test_a_later_run_updates_the_same_comment(tmp_path):
    done, calls = _run(tmp_path, STUB_EXISTING="555")
    assert done.returncode == 0
    assert "-X PATCH repos/o/r/issues/comments/555" in calls
    assert "POST" not in calls


def test_no_pull_request_means_no_comment_and_no_failure(tmp_path):
    done, calls = _run(tmp_path, PR_NUMBER="")
    assert done.returncode == 0 and calls == ""


def test_a_read_only_token_only_warns(tmp_path):
    done, _ = _run(tmp_path, STUB_FAIL="1")
    assert done.returncode == 0
    assert "::warning::" in done.stdout


def test_the_action_passes_inputs_through_env_and_never_puts_an_expression_inside_a_run_script():
    lines = (ROOT / "action.yml").read_text(encoding="utf-8").splitlines()
    assert "using: composite" in "\n".join(lines)
    in_run, indent = False, 0
    for line in lines:
        stripped = line.lstrip()
        here = len(line) - len(stripped)
        if in_run and stripped and here <= indent:
            in_run = False
        if in_run:
            assert "${{" not in line, f"expression inside a run script (injection risk): {line.strip()}"
        if stripped.startswith("run:"):
            inline = stripped[len("run:"):].strip()
            if inline in ("|", ">", ""):
                in_run, indent = True, here
            else:
                assert "${{" not in inline, f"expression inside a run script (injection risk): {inline}"
