"""Command line interaction with users"""

# Imports

import argparse
from pathlib import Path
from s12_budget_manager.storage import load_transactions, save_transactions, load_dataframe, split_valid_invalid, export_dataframe
from s12_budget_manager.services import add_transaction, summarize, totals_by_category, filter_by_kind
from s12_budget_manager.analysis import overview, monthly_summary, expense_ranking, category_percentages, filter_transactions

# Constant

DATA_PATH = "data/transactions.csv"
EXPORT_DIR = "exports"
REPORTS = {
    "overview": overview,
    "monthly_summary": monthly_summary,
    "expense_ranking": expense_ranking,
    "category_percentages": category_percentages,
}

# Function with Menu printed

def show_menu():
    print("1) Add a transaction")
    print("2) List transactions")
    print("3) Summary of transactions")
    print("4) Exit")

# Add a new transaction from user input

def add_flow(transactions):
    raw_date = input("Date (YYYY-MM-DD): ")
    raw_kind = input("Kind (income/expense): ")
    raw_category = input("Category from defined fields: ")
    raw_amount = input("Positive amount in #.#0 format (e.g. 18.50): ")
    raw_currency = input("Currency (EUR, USD or COP): ")
    try:
        new_transaction = add_transaction(transactions, raw_date, raw_kind, raw_category, raw_amount, raw_currency)
        save_transactions(DATA_PATH, transactions)
        print(f"Added {new_transaction.id}")
    except ValueError as e:
        print(f"Error: {e}")

# Listing all transactions

def list_flow(transactions):
    if len(transactions) == 0:
        print("No transactions yet.")
    else:
        for transaction in transactions:
            print(f"{transaction.id} {transaction.date} {transaction.kind} {transaction.category} {transaction.amount} {transaction.currency}")

# Create a report

def summary_flow(transactions):
    summary = summarize(transactions)
    print(f"Income: {summary["Income"]}, Expenses: {summary["Expenses"]}, Balance: {summary["Balance"]}")
    total_by_cat = totals_by_category(filter_by_kind(transactions, "expense"))
    print("Expenses by category:")
    for category, amount in total_by_cat.items():
        print(f"{category.capitalize()}, {amount}")

# Interactive Menu

def run_menu():
    transactions, errors = load_transactions(DATA_PATH)
    if len(errors) > 0:
        print (f"Skipped {len(errors)} invalid rows")
        for e in errors:
            print(e)
    while True:
        show_menu()
        selection = input("Type the number corresponding to an option from above: ").strip()
        if selection == "1":
            add_flow(transactions)
        elif selection == "2":
            list_flow(transactions)
        elif selection == "3":
            summary_flow(transactions)
        elif selection == "4":
            print("Goodbye!")
            break
        else:
            print (f"Invalid option '{selection}'. Choose 1-4")

# Analysis Commands

def load_for_analysis(path):
    """Load and validate a CSV. Returns (valid, invalid), or None if the file cannot be read."""
    try:
        df = load_dataframe(path)
    except (FileNotFoundError, ValueError) as e:
        print(f"Error: {e}")
        return None
    valid, invalid = split_valid_invalid(df)
    print(f"Loaded '{path}': {len(df)} rows, {len(valid)} valid, {len(invalid)} invalid")
    return valid, invalid


def print_table(title, table):
    """Print a title and a DataFrame without the pandas index."""
    print(f"\n== {title} ==")
    if table.empty:
        print("(no rows)")
    else:
        print(table.to_string(index=False))


def print_denominators(valid):
    """State the denominator of the percentages: total expenses of each currency."""
    table = overview(valid)
    parts = [
        f"{currency}: {expenses}"
        for currency, expenses in zip(table["currency"], table["expenses"])
        if expenses > 0
    ]
    print("Share = category total / total expenses of the same currency (" + ", ".join(parts) + ")")


def analyse_command(args):
    data = load_for_analysis(args.file)
    if data is None:
        return
    valid, invalid = data
    print_table("Invalid rows (not used in the analysis)", invalid)
    if valid.empty:
        print("\nNo valid transactions to analyse.")
        return
    print_table("Overview per currency", overview(valid))
    print_table("Monthly summary per currency", monthly_summary(valid))
    print_table("Expense ranking per currency", expense_ranking(valid))
    print_table("Share of expenses per category (%)", category_percentages(valid))
    print_denominators(valid)


def filter_command(args):
    if args.month is None and args.category is None:
        print("Error: use --month and/or --category")
        return
    data = load_for_analysis(args.file)
    if data is None:
        return
    valid, invalid = data
    try:
        result = filter_transactions(valid, args.month, args.category)
    except ValueError as e:
        print(f"Error: {e}")
        return
    print_table(f"Transactions (month={args.month}, category={args.category})", result)
    print_table("Totals of the filtered transactions", overview(result))
    if args.export:
        parts = [Path(args.file).stem, "filtered"]
        if args.month is not None:
            parts.append(args.month.strip())
        if args.category is not None:
            parts.append(args.category.strip().lower())
        out_path = Path(EXPORT_DIR) / ("_".join(parts) + ".csv")
        export_dataframe(result, out_path, args.file)
        print(f"\nSaved {out_path} ({len(result)} rows)")


def export_command(args):
    data = load_for_analysis(args.file)
    if data is None:
        return
    valid, invalid = data
    if args.report == "all":
        names = list(REPORTS) + ["invalid_rows"]
    else:
        names = [args.report]
    for name in names:
        if name == "invalid_rows":
            table = invalid
        else:
            table = REPORTS[name](valid)
        out_path = Path(EXPORT_DIR) / f"{Path(args.file).stem}_{name}.csv"
        export_dataframe(table, out_path, args.file)
        print(f"Saved {out_path} ({len(table)} rows)")


def build_parser():
    parser = argparse.ArgumentParser(
        prog="s12-budget-manager",
        description="Personal budget manager. Without a command, opens the interactive menu.",
    )
    commands = parser.add_subparsers(dest="command")

    analyse = commands.add_parser("analyse", help="validate a CSV and print every report")
    analyse.add_argument("file", help="CSV file with transactions")
    filter_ = commands.add_parser("filter", help="show transactions of a year-month and/or category")
    filter_.add_argument("file", help="CSV file with transactions")
    filter_.add_argument("--month", help="year-month as YYYY-MM, e.g. 2026-11")
    filter_.add_argument("--category", help="category, e.g. groceries")
    filter_.add_argument("--export", action="store_true", help=f"also save the result as CSV in {EXPORT_DIR}/")
    export = commands.add_parser("export", help=f"save reports as CSV files in {EXPORT_DIR}/")
    export.add_argument("file", help="CSV file with transactions")
    export.add_argument("--report", choices=list(REPORTS) + ["invalid_rows", "all"], default="all",
                        help="report to export (default: all)")
    
    return parser

# Main Function

def main(argv=None):
    args = build_parser().parse_args(argv)
    if args.command == "analyse":
        analyse_command(args)
    elif args.command == "filter":
        filter_command(args)
    elif args.command == "export":
        export_command(args)
    else:
        run_menu()
