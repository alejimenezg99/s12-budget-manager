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