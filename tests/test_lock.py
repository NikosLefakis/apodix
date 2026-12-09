"""A locked criteria file cannot be edited without verify noticing."""

from textwrap import dedent

from apodix.cli import main
from apodix.lock import lock_path
from apodix.report import render_markdown, render_text
from apodix.verify import verify


def _project(root):
    (root / "calc.py").write_text("def double(x):\n    return x * 2\n")
    (root / "test_calc.py").write_text(dedent("""\
        import pytest
        from calc import double

        @pytest.mark.covers("R1")
        def test_double():
            assert double(4) == 8
            assert double(0) == 0
            assert double(-3) == -6
    """))
    (root / "criteria.md").write_text("- R1: doubling works\n")


def test_without_a_lock_nothing_changes(tmp_path):
    _project(tmp_path)
    report = verify(tmp_path)
    assert not report.locked and report.lock_problems == []
    assert report.done


def test_matching_lock_is_done(tmp_path):
    _project(tmp_path)
    assert main(["lock", str(tmp_path)]) == 0
    assert lock_path(tmp_path / "criteria.md").exists()
    report = verify(tmp_path)
    assert report.locked and report.lock_problems == []
    assert report.done


def test_rewording_a_criterion_after_the_lock_is_not_done(tmp_path):
    _project(tmp_path)
    main(["lock", str(tmp_path)])
    (tmp_path / "criteria.md").write_text("- R1: doubling works for small numbers\n")

    report = verify(tmp_path)

    assert report.results[0].verdict == "proven"   # the tests are fine, the criterion was edited
    assert not report.done
    assert "R1 was changed after the lock" in report.lock_problems[0]
    assert "criteria changed since they were locked" in render_text(report)
    assert "Criteria changed since they were locked" in render_markdown(report)


def test_narrowing_with_in_after_the_lock_is_not_done(tmp_path):
    _project(tmp_path)
    main(["lock", str(tmp_path)])
    (tmp_path / "criteria.md").write_text("- R1: doubling works [in: double]\n")
    assert not verify(tmp_path).done


def test_dropping_and_adding_criteria_are_both_flagged(tmp_path):
    _project(tmp_path)
    main(["lock", str(tmp_path)])
    (tmp_path / "criteria.md").write_text("- R2: something new\n")

    problems = verify(tmp_path).lock_problems

    assert any("R1 is in criteria.lock but no longer" in p for p in problems)
    assert any("R2 was added after the lock" in p for p in problems)


def test_locking_again_accepts_the_new_criteria(tmp_path):
    _project(tmp_path)
    main(["lock", str(tmp_path)])
    (tmp_path / "criteria.md").write_text("- R1: doubling works for small numbers\n")
    main(["lock", str(tmp_path)])
    assert verify(tmp_path).lock_problems == []


def test_an_unreadable_lock_is_a_problem_not_a_crash(tmp_path):
    _project(tmp_path)
    lock_path(tmp_path / "criteria.md").write_text("not json")
    report = verify(tmp_path)
    assert not report.done
    assert "cannot be read" in report.lock_problems[0]
