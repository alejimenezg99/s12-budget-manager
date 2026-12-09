"""Pandas analysis of valid transactions: overview, monthly summary, ranking, percentages and filters.

Every monetary total is calculated separately for each currency.
"""

# Imports

from decimal import Decimal
import pandas as pd
from s12_budget_manager.validation import validate_year_month, validate_filter_category

# Constant

ZERO = Decimal("0")

# Helper: columns used by several reports

def add_analysis_columns(valid):
    """Return a copy of the valid transactions with year_month, income and expenses columns."""
    df = valid.copy()
    df["year_month"] = pd.to_datetime(df["date"]).dt.strftime("%Y-%m")
    df["income"] = df["amount"].where(df["kind"] == "income", ZERO)
    df["expenses"] = df["amount"].where(df["kind"] == "expense", ZERO)
    return df

# Report 1: overview

def overview(valid):
    """Number of transactions, total income, total expenses and balance per currency."""
    df = add_analysis_columns(valid)
    table = df.groupby("currency").agg(
        transactions=("id", "count"),
        income=("income", "sum"),
        expenses=("expenses", "sum"),
    ).reset_index()
    table["balance"] = table["income"] - table["expenses"]
    return table

# Report 2: monthly summary

def monthly_summary(valid):
    """Income, expenses and balance for each year-month and currency."""
    df = add_analysis_columns(valid)
    table = df.groupby(["year_month", "currency"]).agg(
        income=("income", "sum"),
        expenses=("expenses", "sum"),
    ).reset_index()
    table["balance"] = table["income"] - table["expenses"]
    return table

# Report 3: expense ranking

def expense_ranking(valid):
    """Total spent per category and currency, from highest to lowest."""
    expenses = valid[valid["kind"] == "expense"]
    table = expenses.groupby(["currency", "category"])["amount"].sum().reset_index(name="total")
    return table.sort_values(["currency", "total"], ascending=[True, False], ignore_index=True)


# Report 4: category percentages

def percentage(part, whole):
    """part / whole * 100, rounded to 2 decimals."""
    return (part / whole * 100).quantize(Decimal("0.01"))


def category_percentages(valid):
    """Share of each expense category over the total expenses of its currency.

    Denominator: total expenses of the same currency.
    A currency with no expenses gets one row with share 'N/A' (no division by zero).
    """
    table = expense_ranking(valid)
    totals = table.groupby("currency")["total"].sum()
    denominators = table["currency"].map(totals)
    table["share_pct"] = [
        percentage(part, whole)
        for part, whole in zip(table["total"], denominators)
    ]
    no_expenses = sorted(set(valid["currency"]) - set(table["currency"]))
    na_rows = pd.DataFrame({
        "currency": no_expenses,
        "category": "(no expenses)",
        "total": ZERO,
        "share_pct": "N/A",
    })
    return pd.concat([table, na_rows], ignore_index=True)

# Report 5: filtered view

def filter_transactions(valid, year_month=None, category=None):
    """Valid transactions of one year-month and/or one category. None means no filter."""
    mask = pd.Series(True, index=valid.index)
    if year_month is not None:
        year_month = validate_year_month(year_month)
        mask &= add_analysis_columns(valid)["year_month"] == year_month
    if category is not None:
        category = validate_filter_category(category)
        mask &= valid["category"] == category
    return valid[mask]
