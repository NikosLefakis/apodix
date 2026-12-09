"""The summary counts come from pytest's last line only, and a narrowed scope is visible in the report."""

from textwrap import dedent

from apodix.report import render_markdown, render_text
from apodix.runner import count_tests
from apodix.verify import verify


def test_counts_ignore_numbers_a_test_printed_earlier():
    output = "99 passed, 99 failed (printed by a test)\n.F\n1 failed, 3 passed, 1 skipped in 0.12s\n"
    assert count_tests(output) == (4, 3)


def test_counts_do_not_treat_xfailed_as_failed():
    assert count_tests("5 passed, 2 xfailed in 1.00s\n") == (5, 5)


def test_a_criterion_with_named_functions_shows_its_scope(tmp_path):
    (tmp_path / "calc.py").write_text("def double(x):\n    return x * 2\n\ndef triple(x):\n    return x * 3\n")
    (tmp_path / "test_calc.py").write_text(dedent("""\
        import pytest
        from calc import double

        @pytest.mark.covers("R1")
        def test_double():
            assert double(4) == 8
    """))
    (tmp_path / "criteria.md").write_text("- R1: doubling works [in: double]\n")

    report = verify(tmp_path)

    assert report.results[0].scope == ["double"]
    assert "only double was judged" in render_text(report)
    assert "Scope: only double was judged" in render_markdown(report)
