# STATUS

## What was built

`rental-record-cli` — a local-first Python CLI for renters to log landlord messages, repair requests, rent payments, and security deposit details. Records live in a plain JSON file on your machine and can be exported to CSV for deposit disputes, housing authorities, or small-claims court. No accounts, no API keys, no network access.

Files:
- `rental_cli/__init__.py` — package marker, version 1.0.0
- `rental_cli/storage.py` — JSON store with entry validation (dates `YYYY-MM-DD`, positive amounts, required text, direction/status enums, repair date ordering) and CSV export; recovers gracefully from corrupt JSON
- `rental_cli/cli.py` — argparse CLI: `add-message`, `add-repair`, `add-payment`, `add-deposit`, `list`, `export`; `--data-dir` works before or after the subcommand
- `rental_cli/__main__.py` — enables `python3 -m rental_cli`
- `tests/test_storage.py` — validation and persistence tests (unittest)
- `tests/test_cli.py` — CLI subprocess tests (unittest)
- `tests/test_pytest_style.py` — pytest-style entry point tests
- `README.md` — beginner-friendly usage with copy-paste commands, example dispute workflow, credits Asdale Dynamics, LLC
- `LICENSE` — MIT, Copyright (c) 2026 Asdale Dynamics, LLC
- `idea.md` — problem framing with VERDICT: BUILD
- `STATUS.md` — this file
- `.gitignore` — excludes `__pycache__`, `*.pyc`, `data/`

## How to run it

```bash
python3 -m rental_cli add-message --landlord "Ms. Landlord" \
  --text "Ceiling is leaking in the bathroom." --direction in --date 2026-10-05
python3 -m rental_cli add-repair --description "Fix bathroom ceiling leak" \
  --status open --date-requested 2026-10-05
python3 -m rental_cli add-payment --amount 1200 --date 2026-10-01 \
  --note "October rent"
python3 -m rental_cli add-deposit --amount 800 --note "Security deposit paid"
python3 -m rental_cli list
python3 -m rental_cli export --output rental-records.csv
```

Default storage: `data/records.json` (plain JSON in the current folder). Override with `RENTAL_CLI_DATA_DIR` or `--data-dir` (works before or after the subcommand).

## Verification results

- `python3 -m pytest`: 29 passed
- `python3 -m unittest discover -s tests -v`: 27 tests, OK
- Manual smoke test: all six commands work; `--data-dir` works before and after the subcommand; corrupt `records.json` recovers to an empty store; invalid `date_resolved` (before `date_requested`) is rejected with a nonzero exit; CSV export produces a valid file with header row and entry rows
- Invalid input (bad dates, zero/negative amounts, non-numeric amounts, empty required text, bad direction/status) exits nonzero with an error message

No external dependencies beyond Python 3 standard library and pytest for running tests. No network access, no API keys, no secrets, no personal data stored in the repository.

## Known gaps

- No GUI; CLI only.
- CSV export flattens all entry types into one row set with empty cells for type-specific fields.
- Dates are not range-checked beyond format validity (a future date is accepted if formatted correctly).
- No entry edit or delete commands; entries are append-only (edit `data/records.json` by hand if needed).
- No `.github/workflows` files, per project constraints.
