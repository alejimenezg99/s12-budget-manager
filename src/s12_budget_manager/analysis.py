"""Pandas analysis of valid transactions: overview, monthly summary, ranking, percentages and filters.

Every monetary total is calculated separately for each currency.
"""

# Imports

from decimal import Decimal
import pandas as pd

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
