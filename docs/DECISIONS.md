# Decision log – Practice 2

## Step 0 – Setup

| Decision | Chosen | Alternatives considered | Why |
|---|---|---|---|
| Currencies | EUR, USD, COP | EUR+USD only; any 3-letter code | COP matches my real income; a closed list rejects typos such as "EUU" instead of creating a fake currency |
| Amount type in pandas | `Decimal` | float; integer cents | Exact sums (no 0.1 + 0.2 errors) and reuses the Practice 1 validators; slower but fine for a personal budget |
| Original file | Analysis is read-only | Also change the P1 menu to keep invalid rows | The brief forbids deleting records from the original file; the P1 menu is left as a documented limitation |
| Tests | pytest | Plain assert scripts (Practice 1 style) | One command runs all tests and reports each one by name; a failure does not hide the others |

## Step 1 – Sample data

| Decision | Chosen | Alternatives considered | Why |
|---|---|---|---|
| Period | Nov 2026 – Jan 2027 | 2 or 3 months within one year | Crossing a year boundary checks that 2026-12 and 2027-01 are grouped as different months |
| Currency mix | Income in COP, expenses in EUR, financial income in USD | All three currencies with income and expenses | Realistic for my situation; COP and USD have zero expenses, which demonstrates the required N/A percentage |
| Invalid sample | Valid rows mixed with one-error-per-row invalid rows | Only invalid rows; only the 3 required cases | Shows that valid rows are still analysed while each invalid row is explained |

## Challenges

| Problem | How it was solved | Lesson |
|---|---|---|
| Terminal opened in the parent folder: git showed my whole home folder | `cd s12_budget_manager` before any git/uv command | Always check the prompt ends in the project folder |
| IndentationError after editing `validate_currency` | Aligned both lines of the `if` block to the same level | Lines inside the same block must start at the same column |
| Practice 1 loaded both rows with id T003 | `duplicated(keep=False)` marks every row that shares an id; the report lists all their row numbers | A rule that was a "known limitation" in Release 1 became a requirement in Release 2 |
| `UnboundLocalError` in `filter` without `--export` | The export block was only partly indented under `if args.export:`, so it always ran | Indented the whole block; tested the command with and without the flag |
| pytest found 9 tests instead of 10 | Two test functions had the same name, so the second silently replaced the first | Renamed them; always check the number of collected tests |
| CLI tests failed with `TypeError: main() takes 0 positional arguments` | Tests pass the arguments as a list, but `main` only read them from the terminal | Added `argv=None` to `main` and passed it to `parse_args` |

## Step 2 – Data quality

| Decision | Chosen | Alternatives considered | Why |
|---|---|---|---|
| ID rule | Uppercase `T` + one or more digits | `T` + exactly 3 digits; any non-empty text | Matches how Practice 1 generates and reads IDs (`int(id[1:])`), still allows T1000, and rejects `t003` instead of silently merging it with `T003` |
| Duplicate IDs | Flag all occurrences as invalid | Keep the first; keep all and warn | We cannot know which row is correct, so none is guessed and no transaction is counted twice |
| Row validation | Reuse `build_transaction` from Practice 1 | Rewrite the rules with vectorised pandas operations | One set of rules and messages for the menu and the analysis; the rules cannot drift apart |
| Module | Extend `storage.py` | New `quality.py` module | Keeps all file reading in one place |
| Invalid-rows report | DataFrame with `row_number`, `id`, `reason` | List of text messages | Easy to print, test and export as CSV |
| Reading the CSV | `dtype=str`, `keep_default_na=False` | pandas defaults (automatic numbers and NaN) | Values reach the validators exactly as written: `62.40` keeps its digits for `Decimal`, and empty or "NA" cells are rejected with a clear message instead of silently becoming NaN |

## Step 3 – Analysis

| Decision | Chosen | Alternatives considered | Why |
|---|---|---|---|
| Module | New `analysis.py` | Extend `services.py` | `services.py` keeps the Practice 1 logic on lists; the DataFrame reports live apart, so storage reads, analysis calculates and cli shows |
| Currency separation | `groupby("currency")` in every report | Convert everything to one currency | No exchange rates are available; adding COP and EUR would give a meaningless number |
| Income/expenses | Two derived columns with `where`, zero-filled with `Decimal("0")` | Filter by kind inside each report | Each total is a simple sum and stays an exact `Decimal` |
| Monthly summary shape | One row per year-month and currency | Wide table with one column per currency | Easy to filter, sort and export; works for any number of currencies |
| No expenses in a currency | Row with share `N/A` | Printed message only | The N/A is visible in the output and in the exported CSV |
| Invalid filter values | Rejected with a message | Return an empty result | A typo such as "grocerie" must not look like a month without spending |
| Percentage denominator | Total expenses of the same currency | Total income; total of all currencies | Shares of spending only make sense within one currency; income arrives in another currency |
| Showing the denominator | Stated once in the CLI output, not as a column | A `total_expenses` column on every row | Less repetition in the table; the requirement is still met |
| Rounding | Each share rounded to 2 decimals | Adjust the largest share so they sum to 100 | Simple and honest; EUR shares sum to 100.01, documented as a limitation |
| Filter validators location | `validation.py` (`validate_year_month`, `validate_filter_category`) | Inside `analysis.py` | All input rules live in one module, same pattern as Practice 1 |
| Combining filters | Optional arguments joined with a boolean mask (`&`) | Separate functions per filter | One function covers month, category or both ("and/or") |
| Valid month with no data | Empty table, no error | Error message | `2025-01` is a correct input; only malformed input is an error |

## Step 4 – Command line

| Decision | Chosen | Alternatives considered | Why |
|---|---|---|---|
| Command style | `argparse` subcommands; no command opens the Practice 1 menu | Only subcommands; new options in the menu | Real terminal commands as required, and Practice 1 keeps working unchanged |
| Module | Extend `cli.py` | New `analysis_cli.py` | One entry point; everything that prints lives in one module |
| File errors | Caught in the CLI and shown as one-line messages | Let the traceback show | The user sees what went wrong, not Python internals |
| No valid rows | Message "No valid transactions to analyse." | Print empty tables | Clear for the user and for the demo |
| Filter with no options | Error "use --month and/or --category" | Show all rows | A filter without criteria is probably a mistake; `analyse` already shows everything |
| Filter output | Matching rows plus their `overview` totals | Rows only | Reuses an existing report and answers "how much?" directly |
| What export saves | `--report` with one report or `all` (default) | Always everything; one report only | One command for the demo, and control when only one table is needed |
| Export location and names | `exports/<source>_<report>.csv`, ignored by git | Next to the source in `data/`; timestamped folders | Never touches the original; names say where the data came from and what it is; files can be regenerated |
| Writing files | `export_dataframe` in `storage.py`, refuses the source path | `to_csv` directly in the CLI | All file reading and writing stays in the storage layer |
| Filtered export | `filter ... --export` | A separate export option | The filter values are already there; the file name records them |


## Step 5 – Tests

| Decision | Chosen | Alternatives considered | Why |
|---|---|---|---|
| Practice 1 tests | Wrapped each block in a `test_` function | Keep them as plain scripts | One command (`uv run pytest`) runs everything and reports each test by name |
| Test data | Sample files for normal and invalid cases; `tmp_path` for boundary and export cases | Small DataFrames built inside each test | Tests use the same files we verified by hand; temporary files never touch `data/` or `exports/` |
| Scope | Storage and analysis functions, plus the CLI commands | Functions only | Also checks what the user actually sees and that the original file is not modified |
| Testing the CLI | `main(argv=None)` receives the arguments; `capsys` captures the output | Run the program as a subprocess | Fast, no extra tools, and the program behaves the same from the terminal |
| Export test location | `monkeypatch.chdir(tmp_path)` | Write to the real `exports/` and delete afterwards | The real folders are never touched, even if a test fails |