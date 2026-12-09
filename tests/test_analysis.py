"""Tests for Practice 2: loading, validation and analysis with pandas."""

# Imports

from decimal import Decimal
from pathlib import Path

import pandas as pd
import pytest

from s12_budget_manager.storage import load_dataframe, split_valid_invalid, export_dataframe
from s12_budget_manager.analysis import overview, monthly_summary, category_percentages, filter_transactions

# Paths to the sample files, independent of the folder where pytest is run

DATA_DIR = Path(__file__).parent.parent / "data"
VALID_SAMPLE = DATA_DIR / "sample_valid.csv"
INVALID_SAMPLE = DATA_DIR / "sample_invalid.csv"
HEADER = "id,date,kind,category,amount,currency\n"


def load_valid(path):
    """Load a CSV and return only the valid transactions."""
    valid, invalid = split_valid_invalid(load_dataframe(path))
    return valid


# 1. Normal summary

def test_overview_per_currency():
    table = overview(load_valid(VALID_SAMPLE)).set_index("currency")
    assert table.loc["EUR", "transactions"] == 18
    assert table.loc["EUR", "expenses"] == Decimal("3281.50")
    assert table.loc["EUR", "balance"] == Decimal("-3281.50")
    assert table.loc["COP", "income"] == Decimal("29300000")
    assert table.loc["USD", "income"] == Decimal("219.25")


def test_monthly_summary_crosses_the_year():
    table = monthly_summary(load_valid(VALID_SAMPLE))
    assert len(table) == 8
    november_eur = table[(table["year_month"] == "2026-11") & (table["currency"] == "EUR")]
    assert november_eur["expenses"].iloc[0] == Decimal("1061.35")
    assert "2027-01" in set(table["year_month"])


def test_category_percentages():
    table = category_percentages(load_valid(VALID_SAMPLE))
    rent = table[(table["currency"] == "EUR") & (table["category"] == "rent")]
    assert rent["share_pct"].iloc[0] == Decimal("77.71")
    cop = table[table["currency"] == "COP"]
    assert cop["share_pct"].iloc[0] == "N/A"


# 2. Filter

def test_filter_by_month_and_category():
    result = filter_transactions(load_valid(VALID_SAMPLE), year_month="2027-01", category=" Groceries ")
    assert list(result["id"]) == ["T019", "T023"]


def test_filter_rejects_invalid_values():
    valid = load_valid(VALID_SAMPLE)
    with pytest.raises(ValueError, match="YYYY-MM"):
        filter_transactions(valid, year_month="2026-13")
    with pytest.raises(ValueError, match="not valid"):
        filter_transactions(valid, category="cinema")


# 3. Boundary cases

def test_header_only_file_gives_empty_reports(tmp_path):
    path = tmp_path / "header_only.csv"
    path.write_text(HEADER)
    valid = load_valid(path)
    assert valid.empty
    assert overview(valid).empty
    assert category_percentages(valid).empty


def test_missing_and_empty_files(tmp_path):
    with pytest.raises(FileNotFoundError):
        load_dataframe(tmp_path / "does_not_exist.csv")
    empty = tmp_path / "empty.csv"
    empty.write_text("")
    with pytest.raises(ValueError, match="empty"):
        load_dataframe(empty)


# 4. Invalid data

def test_invalid_rows_are_reported_with_reasons():
    valid, invalid = split_valid_invalid(load_dataframe(INVALID_SAMPLE))
    assert len(valid) == 3
    assert len(invalid) == 9
    duplicates = invalid[invalid["id"] == "T003"]
    assert list(duplicates["row_number"]) == [4, 5]
    reasons = " ".join(invalid["reason"])
    assert "2026-11-31" in reasons
    assert "GBP" in reasons


# 5. Export and read back

def test_export_and_read_back(tmp_path):
    table = monthly_summary(load_valid(VALID_SAMPLE))
    out_path = tmp_path / "monthly_summary.csv"
    export_dataframe(table, out_path, VALID_SAMPLE)
    read_back = pd.read_csv(out_path, dtype=str)
    assert list(read_back.columns) == ["year_month", "currency", "income", "expenses", "balance"]
    assert len(read_back) == 8
    assert read_back.loc[1, "expenses"] == "1061.35"


def test_export_never_overwrites_the_source(tmp_path):
    source = tmp_path / "source.csv"
    source.write_text(HEADER)
    with pytest.raises(ValueError, match="Refusing"):
        export_dataframe(pd.DataFrame(), source, source)
    assert source.read_text() == HEADER