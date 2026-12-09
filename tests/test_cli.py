"""Tests for the Practice 2 terminal commands."""

# Imports

from pathlib import Path

from s12_budget_manager.cli import main

# Path to the sample file, independent of the folder where pytest is run

VALID_SAMPLE = Path(__file__).parent.parent / "data" / "sample_valid.csv"


def test_analyse_command_prints_reports(capsys):
    main(["analyse", str(VALID_SAMPLE)])
    output = capsys.readouterr().out
    assert "24 valid, 0 invalid" in output
    assert "77.71" in output
    assert "(EUR: 3281.50)" in output


def test_filter_command_needs_an_option(capsys):
    main(["filter", str(VALID_SAMPLE)])
    assert "use --month and/or --category" in capsys.readouterr().out


def test_missing_file_shows_a_message(capsys, tmp_path):
    main(["analyse", str(tmp_path / "does_not_exist.csv")])
    assert "File not found" in capsys.readouterr().out


def test_export_command_keeps_the_original(tmp_path, monkeypatch):
    original = VALID_SAMPLE.read_bytes()
    monkeypatch.chdir(tmp_path)
    main(["export", str(VALID_SAMPLE)])
    assert (tmp_path / "exports" / "sample_valid_overview.csv").exists()
    assert len(list((tmp_path / "exports").glob("*.csv"))) == 5
    assert VALID_SAMPLE.read_bytes() == original