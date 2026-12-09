# Design rationale

## Practice 2

### Cleaning decision: validate, report and exclude; never correct

The CSV is read with every column as text (`dtype=str, keep_default_na=False`), and each row goes through the same `build_transaction` used by the Practice 1 menu. A row that breaks any rule is excluded from the analysis and reported with its row number and the reason (for example `date '2026-11-31' is not valid in YYYY-MM-DD format`). Nothing is guessed or corrected: an empty amount is not turned into 0, an unknown category is not mapped to `other`, and when two rows share an id, both are excluded, because there is no way to know which one is right. The original file is never modified.

I chose this because a silent correction changes the totals without the user knowing, while a clear report lets them fix the source. Reading as text matters for this: with pandas defaults, `62.40` would become the float `62.4` and an empty cell would become `NaN`, so the validators would no longer see the value as it was written.

### Architectural choice: separate layers for reading, calculating and showing

Practice 2 adds a new module, `analysis.py`, instead of extending `services.py`, and keeps a clear role for each layer:

- `storage.py` reads and writes files: `load_dataframe`, `split_valid_invalid` and `export_dataframe` (which refuses to write over the source file).
- `analysis.py` only calculates: each report takes the valid transactions and returns a new DataFrame. It never prints or touches files.
- `cli.py` reads the command-line arguments, calls the other layers and prints the results or the error messages.

Because each report is a function that returns a table, the same result can be printed, exported to CSV or checked in a test without changing it, and reports can reuse each other (`category_percentages` builds on `expense_ranking`; `filter` shows its totals with `overview`). Every report groups by `currency`, since the data has no exchange rates and adding COP to EUR would be meaningless.

The full list of decisions, with the alternatives considered, is in `docs/DECISIONS.md`.

## Practice 1

All validation rules live in one module, `validation.py`, and every transaction is created through a single entry point, `build_transaction`, whether it comes from the user typing in the CLI or from a row in the CSV file. I chose this because validation scattered across several functions tends to produce inconsistent rules: the same amount could be accepted from the menu and rejected from the file. With one entry point, an invalid value is rejected in the same way and with the same actionable message wherever it comes from, and the rules can be tested in one place without the menu or any file. The other layers stay simple: `services.py` applies business logic only to transactions that are already valid, `storage.py` only reads and writes the file, and `cli.py` only asks for input and shows results or error messages.

### Other decisions

* `Decimal` instead of `float` for money (avoids 0.1 + 0.2 errors).
* Unknown categories are rejected, never silently mapped to `other` (never silently correct ambiguous data).
* Separate category sets for income and expense; category validation depends on kind.
* `totals_by_category` receives an already filtered list so income and expense categories (e.g. `gifts`) are not mixed.
* The CLI writes to `data/transactions.csv`, so the sample file is never overwritten.
* `restval=""` in `DictReader` so incomplete rows produce a validation message instead of a crash.