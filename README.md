# rental-record-cli

A friendly, local-first Python CLI for renters who want to keep a dated, searchable log of landlord messages, repair requests, rent payments, and security deposit details. Your records stay on your machine in a plain JSON file, and you can export them to CSV whenever you need evidence for a deposit dispute, a housing authority, or small-claims court. No accounts, no API keys, no network access.

Built by Asdale Dynamics, LLC (Indiana) — beginner-friendly tools and guides, explained plain English, step by step, never condescending.

## Who this is for

You rent your home and manage your tenancy yourself, without a property manager. You keep text screenshots, emails, and memory — and you worry that if a dispute comes up, you won't be able to prove when you asked for a repair, when you paid rent, or how much your deposit was. This tool gives you one structured place to log it all, so you're never scrambling to remember dates and amounts.

Real example: you text your landlord that the bathroom ceiling is leaking. They verbally promise to fix it. At move-out, they claim no repair was ever requested and deduct $400 from your deposit. With a dated log from this tool, you have proof to dispute the charge.

## Usage

You need Python 3.8 or newer. Nothing else to install.

Copy this folder onto your computer, then run the commands below from inside it.

**Log a message to or from your landlord:**

```bash
python3 -m rental_cli add-message --landlord "Ms. Landlord" \
  --text "Ceiling is leaking in the bathroom." --direction in --date 2026-10-05
```

**Log a repair request:**

```bash
python3 -m rental_cli add-repair --description "Fix bathroom ceiling leak" \
  --status open --date-requested 2026-10-05
```

**Log a rent payment:**

```bash
python3 -m rental_cli add-payment --amount 1200 --date 2026-10-01 \
  --note "October rent"
```

**Log your security deposit:**

```bash
python3 -m rental_cli add-deposit --amount 800 --note "Security deposit paid"
```

**See all your entries:**

```bash
python3 -m rental_cli list
```

**Export everything to CSV for a dispute:**

```bash
python3 -m rental_cli export --output rental-records.csv
```

Dates use `YYYY-MM-DD` and default to today if you leave them out. Amounts must be greater than zero. Every entry is validated before it is saved, so bad dates and amounts never enter your file.

### Where your data lives

Entries are stored in `data/records.json` (plain JSON, editable by hand, easy to back up). To keep your records somewhere else:

```bash
# Using an environment variable (set once for your session)
RENTAL_CLI_DATA_DIR=/path/to/your/folder python3 -m rental_cli add-message \
  --landlord "L" --text "t"

# Or pass it on any command
python3 -m rental_cli --data-dir /path/to/your/folder list
```

## Commands at a glance

| Command | What it does | Key options |
|---------|--------------|-------------|
| `add-message` | Log a message to or from your landlord | `--landlord`, `--text`, `--direction in\|out`, `--date` |
| `add-repair` | Log a repair request | `--description`, `--status open\|fixed\|pending`, `--date-requested`, `--date-resolved` |
| `add-payment` | Log a rent payment | `--amount`, `--date`, `--note` |
| `add-deposit` | Log a security deposit detail | `--amount`, `--date`, `--note` |
| `list` | Show all entries | `--type message\|repair\|payment\|deposit` |
| `export` | Write all entries to a CSV file | `--output` |

## Example: building a dispute package

If you ever need to dispute a deposit deduction:

1. `python3 -m rental_cli list` — review your dated log of messages, repairs, and payments.
2. `python3 -m rental_cli export --output dispute-package.csv` — export everything to CSV.
3. Open `dispute-package.csv` in a spreadsheet, print it, and attach it to your dispute letter or small-claims filing.

## Tests

Run the test suite entirely offline:

```bash
python3 -m pytest
python3 -m unittest discover -s tests -v
```

Tests cover entry validation (dates, amounts, required text), repair date ordering, persistence across reloads, CSV export, and CLI behavior. No dependencies beyond Python's standard library plus pytest.

## License

MIT License. Copyright (c) 2026 Asdale Dynamics, LLC.

Credit: Asdale Dynamics, LLC — beginner-friendly AI education, books, guides, and practical tools (dylanasdale.github.io).
