# Budget Manager

A Python program to record income and expenses (Practice 1) and to analyse a CSV of transactions with pandas (Practice 2).

## Setup

Requires Python 3.14 and [uv](https://docs.astral.sh/uv/).

```
uv sync
```

This installs the dependencies (pandas, and pytest for the tests).

## Commands

Run every command from the project folder.

| Command | What it does |
|---|---|
| `uv run s12-budget-manager analyse FILE` | Validates the CSV, lists invalid rows with their reason, and prints the overview, monthly summary, expense ranking and category percentages, all per currency |
| `uv run s12-budget-manager filter FILE --month YYYY-MM --category NAME` | Shows the transactions of a year-month and/or a category, with their totals. Add `--export` to save the result |
| `uv run s12-budget-manager export FILE --report NAME` | Saves a report as CSV in `exports/`. `NAME` is `overview`, `monthly_summary`, `expense_ranking`, `category_percentages`, `invalid_rows` or `all` (default) |
| `uv run s12-budget-manager` | Practice 1 interactive menu (add, list, summary) on `data/transactions.csv` |
| `uv run s12-budget-manager --help` | Help for all commands |

The input CSV is only read, never modified. Exported files are named `exports/<source>_<report>.csv` and the folder is ignored by git.

## Data

The CSV must have the columns `id,date,kind,category,amount,currency`. A row is valid when:

- `id` is `T` followed by digits and is not repeated (if an id appears twice, **both** rows are invalid);
- `date` is a real date in `YYYY-MM-DD` format;
- `kind` is `income` or `expense`, and `category` belongs to that kind;
- `amount` is greater than 0 with at most 2 decimals;
- `currency` is `EUR`, `USD` or `COP`.

Sample files:

| File | Content |
|---|---|
| `data/sample_valid.csv` | 24 valid rows, November 2026 to January 2027. Salary and gifts in COP, financial income in USD, expenses in EUR |
| `data/sample_invalid.csv` | 12 rows: 3 valid and 9 invalid (duplicate id, impossible date, wrong date format, negative, non-numeric and empty amounts, unknown category, unsupported currency) |
| `data/sample_transactions.csv` | Practice 1 sample |

## Examples

```
$ uv run s12-budget-manager analyse data/sample_invalid.csv
Loaded 'data/sample_invalid.csv': 12 rows, 3 valid, 9 invalid

== Invalid rows (not used in the analysis) ==
 row_number   id                                           reason
          4 T003                  duplicate id 'T003' (rows 4, 5)
          5 T003                  duplicate id 'T003' (rows 4, 5)
          6 T004  date '2026-11-31' is not valid in YYYY-MM-DD format
...
```

```
$ uv run s12-budget-manager filter data/sample_valid.csv --month 2027-01 --category groceries --export
Loaded 'data/sample_valid.csv': 24 rows, 24 valid, 0 invalid

== Transactions (month=2027-01, category=groceries) ==
 row_number   id       date    kind  category amount currency
         20 T019 2027-01-08 expense groceries  55.60      EUR
         24 T023 2027-01-24 expense groceries  39.95      EUR

== Totals of the filtered transactions ==
currency  transactions income expenses balance
     EUR             2      0    95.55  -95.55

Saved exports/sample_valid_filtered_2027-01_groceries.csv (2 rows)
```

```
$ uv run s12-budget-manager export data/sample_valid.csv
Loaded 'data/sample_valid.csv': 24 rows, 24 valid, 0 invalid
Saved exports/sample_valid_overview.csv (3 rows)
Saved exports/sample_valid_monthly_summary.csv (8 rows)
Saved exports/sample_valid_expense_ranking.csv (7 rows)
Saved exports/sample_valid_category_percentages.csv (9 rows)
Saved exports/sample_valid_invalid_rows.csv (0 rows)
```

## Tests

```
uv run pytest -v
```

24 tests, all expected to pass:

| File | What it covers |
|---|---|
| `tests/test_validation.py` | Practice 1 validation rules |
| `tests/test_services.py` | Practice 1 ids and summaries |
| `tests/test_analysis.py` | Normal summary, filter, boundary cases (header-only, missing and empty files), invalid data, export and read-back |
| `tests/test_cli.py` | `analyse`, `filter` and `export` commands, and that the original file is not modified |

## Interpretation (`data/sample_valid.csv`)

1. **Rent dominates spending.** Rent is 2550 of the 3281.50 EUR of expenses, **77.71%**. The next category, groceries, is only 8.47%.
2. **December was the most expensive month.** EUR expenses were 1061.35 in November, **1191.20** in December and 1028.95 in January. December includes 120 EUR of gifts that the other months do not have.

**Limitation:** income arrives in COP (29,300,000) and expenses are paid in EUR (3281.50). Without exchange rates the program cannot combine them, so the EUR balance is −3281.50 and it is not possible to say whether this person saved money overall.

## Known limitations

- Totals are never converted between currencies; there is no overall balance.
- Percentages are rounded one by one, so they can sum to 100.01 instead of 100 (as in the EUR sample).
- Only the first error of each row is reported.
- When an id is duplicated, every row with that id is excluded; the user must fix the file.
- The category filter does not distinguish kind: `gifts` and `other` return both income and expenses.
- Amounts in scientific notation (e.g. `1e30`) and dates without dashes (e.g. `20260904`) are accepted.
- If day and month are swapped and both are ≤ 12, the date is accepted as typed.
- Practice 1 menu: duplicate ids in `data/transactions.csv` are not detected (the `analyse` command does detect them), invalid rows are dropped on the next save, and all fields are requested before validating.

## Submitted version

Commit: `<commit-id>` (tag `practice-2-final`)

## Practice 1

### Interactive menu

```
uv run s12-budget-manager
```

Optional sample data: `cp data/sample_transactions.csv data/transactions.csv`

### Exit ticket

- What did you verify? The amount test fails when given a valid value ("12"): the safety net works.
- Which boundary changed your design? `2026-02-30`: correct format but impossible date; the error message was changed because it wrongly said the format was wrong.
- What would you refactor next? In Release 2, validate each field as soon as it is typed in `add_flow`, so the user only re-enters the wrong value instead of all five.