"""A changed copy whose tests time out says nothing: it must never count as a change the tests caught."""

from textwrap import dedent

from apodix import runner
from apodix.verify import UNPROVEN, verify


def _slow_project(root):
    root.mkdir()
    (root / "calc.py").write_text("def double(x):\n    return x * 2\n")
    (root / "test_calc.py").write_text(dedent("""\
        import time
        import pytest
        from calc import double

        @pytest.mark.covers("R1")
        def test_slow_and_asserts_nothing():
            time.sleep(3)
            double(2)
    """))
    (root / "criteria.md").write_text("- R1: doubling works\n")


def test_a_timeout_is_not_counted_as_a_caught_change(tmp_path, monkeypatch):
    project = tmp_path / "proj"
    _slow_project(project)
    monkeypatch.setattr(runner, "MUTANT_TIMEOUT", 1)  # shorter than the test's 3 second sleep

    result = verify(project).results[0]

    assert result.verdict == UNPROVEN
    assert result.killed == 0
    assert result.invalid >= 1
    assert "timed out" in result.reason
