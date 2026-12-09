"""Load and save CSV files with transactions"""

# Imports
import csv
from pathlib import Path
import pandas as pd
from s12_budget_manager.validation import build_transaction

# Define a constant that has the attributes of a Transaction

FIELDNAMES = ["id", "date", "kind", "category", "amount", "currency"]

# Define a function that save transactions into a csv

def save_transactions(path, transactions):
    with open (path, "w", newline="", encoding="utf-8") as f:
        writer = csv.writer(f)
        writer.writerow(FIELDNAMES)
        for transaction in transactions:
            writer.writerow([transaction.id, transaction.date, transaction.kind, transaction.category, transaction.amount, transaction.currency])

# Define a function that reads a csv of transactions

def load_transactions(path):
    transactions = []
    errors = []
    if not Path(path).exists():
        return transactions, errors
    with open (path, "r", newline="", encoding="utf-8") as f:
        reader = csv.DictReader(f, restval="")
        for row_number, row in enumerate(reader, start=2):
            try:
                new_transaction = build_transaction(row["id"], row["date"], row["kind"], row["category"], row["amount"], row["currency"])
                transactions.append(new_transaction)
            except ValueError as e:
                errors.append(f"Row {row_number}: {e}")
    return transactions, errors

# Practice 2: pandas loading for the analysis.
# Read-only: these functions never write to the original file.

def load_dataframe(path):
    """Read the CSV into a DataFrame of text values and check the schema."""
    if not Path(path).exists():
        raise FileNotFoundError(f"File not found: '{path}'")
    try:
        df = pd.read_csv(path, dtype=str, keep_default_na=False)
    except pd.errors.EmptyDataError:
        raise ValueError(f"File '{path}' is empty: it has no header and no rows") from None
    missing = [column for column in FIELDNAMES if column not in df.columns]
    if missing:
        raise ValueError(
            f"File '{path}' is missing columns: {', '.join(missing)}. "
            f"Expected: {', '.join(FIELDNAMES)}"
        )
    return df

def split_valid_invalid(df):
    """Split rows into valid transactions and a report of invalid rows.

    Duplicate ids: every row that shares an id is invalid (none is guessed).
    The DataFrame and the original file are not modified.
    """
    row_numbers = df.index + 2
    ids = df["id"].str.strip()
    is_duplicate = ids.duplicated(keep=False)

    valid_records = []
    problems = []
    for index, row in df.iterrows():
        row_number = index + 2
        if is_duplicate[index]:
            same_id_rows = row_numbers[ids == ids[index]]
            rows_text = ", ".join(str(number) for number in same_id_rows)
            problems.append({
                "row_number": row_number,
                "id": row["id"],
                "reason": f"duplicate id '{ids[index]}' (rows {rows_text})",
            })
            continue
        try:
            transaction = build_transaction(
                row["id"], row["date"], row["kind"],
                row["category"], row["amount"], row["currency"],
            )
        except ValueError as e:
            problems.append({"row_number": row_number, "id": row["id"], "reason": str(e)})
            continue
        valid_records.append({
            "row_number": row_number,
            "id": transaction.id,
            "date": transaction.date,
            "kind": transaction.kind,
            "category": transaction.category,
            "amount": transaction.amount,
            "currency": transaction.currency,
        })

    valid = pd.DataFrame(valid_records, columns=["row_number"] + FIELDNAMES)
    invalid = pd.DataFrame(problems, columns=["row_number", "id", "reason"])
    return valid, invalid

def export_dataframe(table, out_path, source_path):
    """Write a report to CSV. Never writes over the source file."""
    out_path = Path(out_path)
    if out_path.resolve() == Path(source_path).resolve():
        raise ValueError(f"Refusing to overwrite the source file '{source_path}'")
    out_path.parent.mkdir(parents=True, exist_ok=True)
    table.to_csv(out_path, index=False)
    