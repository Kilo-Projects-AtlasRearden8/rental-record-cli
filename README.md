# rental-record-cli

A local-first Python CLI for renters to log landlord messages, repair requests, rent payments, and security deposit details. Data stays on your machine in a JSON file, and you can export everything to CSV for deposit disputes, housing authorities, or small-claims court. No accounts, no API keys, no network access.

Built and maintained by Asdale Dynamics, LLC (Indiana) — beginner-friendly tools and guides, plain English, tested, local-first.

## Usage

Clone or copy this folder, then run the CLI with Python 3.8+:

```bash
python3 -m rental_cli add-message --landlord "Ms. Landlord" --text "Ceiling is leaking in the bathroom." --direction in --date 2026-10-05
python3 -m rental_cli add-repair --description "Fix bathroom ceiling leak" --status open
python3 -m rental_cli add-payment --amount 1200 --date 2026-10-01 --note "October rent"
python3 -m rental_cli add-deposit --amount 800 --note "Security deposit paid"
python3 -m rental_cli list
python3 -m rental_cli export --output rental-records.csv
```

Store data somewhere other than the default `data/` folder:

```bash
RENTAL_CLI_DATA_DIR=/tmp/rental-data python3 -m rental_cli add-message --landlord "L" --text "t"
```

or pass `--data-dir` on every command:

```bash
python3 -m rental_cli --data-dir /tmp/rental-data list
```

## Commands

| Command | Purpose |
|---------|---------|
| `add-message` | Log a message to or from your landlord (`--direction in` or `out`) |
| `add-repair` | Log a repair request (`--status open`, `fixed`, or `pending`) |
| `add-payment` | Log a rent payment (`--amount`, `--date`, `--note`) |
| `add-deposit` | Log a security deposit detail (`--amount`, `--date`, `--note`) |
| `list` | Show all entries, optionally `--type message\|repair\|payment\|deposit` |
| `export` | Write all entries to a CSV file with `--output` |

Dates use `YYYY-MM-DD` and default to today. Amounts must be greater than zero. Every entry is validated before it is saved, so bad dates and amounts never enter your file.

## Storage

Entries are stored in `<data-dir>/records.json` as plain JSON — editable by hand, easy to back up, easy to inspect. The default data directory is `data/` in your current folder. Set `RENTAL_CLI_DATA_DIR` to keep records elsewhere (for example inside your documents folder or a synced folder).

## Tests

```bash
python3 -m pytest
python3 -m unittest discover -s tests -v
```

Tests cover entry validation (dates, amounts, required text), persistence across reloads, CSV export, and CLI behavior. They run entirely offline with no dependencies beyond Python's standard library plus pytest.

## License

MIT License. Copyright (c) 2026 Asdale Dynamics, LLC.

Credit: Asdale Dynamics, LLC — beginner-friendly AI education, books, guides, and practical tools (dylanasdale.github.io).
