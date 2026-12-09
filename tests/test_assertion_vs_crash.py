"""A change the tests caught is told apart: a failed assertion (a test noticed a wrong result) or a crash (the changed code raised)."""

from textwrap import dedent

from apodix.verify import verify


def _project(root):
    (root / "calc.py").write_text(dedent("""\
        def double(x):
            return x * 2

        def label(x):
            if not x:
                return "empty"
            return x + 1
    """))
    (root / "test_calc.py").write_text(dedent("""\
        import pytest
        from calc import double, label

        @pytest.mark.covers("R1")
        def test_double_checks_the_result():
            assert double(4) == 8

        @pytest.mark.covers("R2")
        def test_label_only_runs_the_code():
            label(None)      # no assertion: a change can only be caught if it makes the code raise
    """))
    (root / "criteria.md").write_text("- R1: doubling works\n- R2: label handles empty input\n")


def test_assertion_catches_are_not_crashes_and_crash_only_catches_are_reported(tmp_path):
    _project(tmp_path)
    r1, r2 = verify(tmp_path, min_score=0.0).results

    assert r1.killed >= 1
    assert r1.crashes == 0
    assert r1.assertion_score == r1.score > 0

    assert r2.killed >= 1                 # `not None` lost its `not` raises a TypeError: caught, but only by a crash
    assert r2.crashes == r2.killed
    assert r2.assertion_score == 0.0


def test_a_criterion_caught_only_by_crashes_is_not_proven_even_when_the_bar_is_zero(tmp_path):
    _project(tmp_path)
    r1, r2 = verify(tmp_path, min_score=0.0).results

    assert r1.verdict == "proven"
    assert r2.verdict == "unproven"
    assert "failed assertion" in r2.reason
    assert "only made the code crash" in r2.reason
