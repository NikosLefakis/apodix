"""A project with criteria but no tests is a normal starting point: every criterion is missing, not an error."""

import textwrap

import pytest

from apodix.cli import main
from apodix.verify import verify


@pytest.fixture
def fresh_project(tmp_path):
    (tmp_path / "criteria.md").write_text("- R1: first\n- R2: second\n", encoding="utf-8")
    (tmp_path / "tests").mkdir()
    (tmp_path / "pkg.py").write_text("def f():\n    return 1\n", encoding="utf-8")
    return tmp_path


def test_no_tests_means_every_criterion_is_missing(fresh_project):
    report = verify(fresh_project)
    assert [r.verdict for r in report.results] == ["missing", "missing"]
    assert not report.done


def test_cli_reports_missing_and_exits_1(fresh_project, capsys):
    assert main(["verify", str(fresh_project)]) == 1
    out = capsys.readouterr().out
    assert "No tests found yet" in out
    assert "Not done yet" in out


def test_a_collection_error_is_reported_as_a_failing_test_not_as_a_clean_start(fresh_project):
    (fresh_project / "tests" / "test_broken.py").write_text(
        textwrap.dedent("import module_that_does_not_exist\n\ndef test_x():\n    pass\n"), encoding="utf-8")
    report = verify(fresh_project)
    assert report.tests_total > report.tests_passed
