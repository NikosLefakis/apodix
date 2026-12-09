"""`apodix init` creates a starter criteria file, never overwrites one, and the starter is a valid criteria file."""

from apodix.cli import main
from apodix.criteria import load_criteria


def test_init_creates_a_valid_starter_file(tmp_path, capsys):
    assert main(["init", str(tmp_path)]) == 0
    criteria = load_criteria(tmp_path / "criteria.md")
    assert [c.id for c in criteria] == ["R1"]
    assert "apodix verify" in capsys.readouterr().out


def test_init_never_overwrites_an_existing_file(tmp_path, capsys):
    (tmp_path / "criteria.md").write_text("- R1: my own criterion\n", encoding="utf-8")
    assert main(["init", str(tmp_path)]) == 0
    assert (tmp_path / "criteria.md").read_text(encoding="utf-8") == "- R1: my own criterion\n"
    assert "already exists" in capsys.readouterr().out


def test_init_on_a_missing_folder_is_an_error(tmp_path, capsys):
    assert main(["init", str(tmp_path / "nope")]) == 2
    assert "not a directory" in capsys.readouterr().err
