import argparse
import os
import sys

from .storage import Store, ValidationError, DATA_FILE


def default_data_dir():
    return os.environ.get("RENTAL_CLI_DATA_DIR", "data")


def data_path(data_dir):
    return os.path.join(data_dir, DATA_FILE)


def build_parser():
    parent = argparse.ArgumentParser(add_help=False)
    parent.add_argument("--data-dir", default=default_data_dir(),
                        help="directory for local JSON storage (default: data)")

    parser = argparse.ArgumentParser(prog="rental-cli",
                                     description="Log landlord messages, repair requests, payments, and deposit details locally.")
    parser.add_argument("--data-dir", default=default_data_dir(),
                        help="directory for local JSON storage (default: data)")
    sub = parser.add_subparsers(dest="command", required=True)

    p = sub.add_parser("add-message", parents=[parent], help="log a landlord message")
    p.add_argument("--landlord", required=True)
    p.add_argument("--text", required=True)
    p.add_argument("--direction", choices=["in", "out"], default="in")
    p.add_argument("--date")

    p = sub.add_parser("add-repair", parents=[parent], help="log a repair request")
    p.add_argument("--description", required=True)
    p.add_argument("--status", choices=["open", "fixed", "pending"], default="open")
    p.add_argument("--date-requested")
    p.add_argument("--date-resolved")

    p = sub.add_parser("add-payment", parents=[parent], help="log a rent payment")
    p.add_argument("--amount", required=True)
    p.add_argument("--date")
    p.add_argument("--note", default="")

    p = sub.add_parser("add-deposit", parents=[parent], help="log a deposit detail")
    p.add_argument("--amount", required=True)
    p.add_argument("--date")
    p.add_argument("--note", default="")

    p = sub.add_parser("list", parents=[parent], help="list stored entries")
    p.add_argument("--type", choices=["message", "repair", "payment", "deposit"])

    p = sub.add_parser("export", parents=[parent], help="export entries to CSV")
    p.add_argument("--output", required=True)

    return parser


def main(argv=None):
    parser = build_parser()
    args = parser.parse_args(argv)
    store = Store(data_path(args.data_dir))

    try:
        if args.command == "add-message":
            entry = store.add_entry("message", {
                "landlord": args.landlord,
                "text": args.text,
                "direction": args.direction,
                "date": args.date,
            })
        elif args.command == "add-repair":
            entry = store.add_entry("repair", {
                "description": args.description,
                "status": args.status,
                "date_requested": args.date_requested,
                "date_resolved": args.date_resolved,
            })
        elif args.command == "add-payment":
            entry = store.add_entry("payment", {
                "amount": args.amount,
                "date": args.date,
                "note": args.note,
            })
        elif args.command == "add-deposit":
            entry = store.add_entry("deposit", {
                "amount": args.amount,
                "date": args.date,
                "note": args.note,
            })
        elif args.command == "list":
            entries = store.list_entries(args.type)
            if not entries:
                print("No entries found.")
                return 0
            for entry in entries:
                fields = " | ".join(f"{k}={v}" for k, v in entry.items() if k not in ("id", "type", "created_at") and v is not None)
                print(f"[{entry['id']}] {entry['type']} {entry.get('date', '')}: {fields}")
            return 0
        elif args.command == "export":
            store.export_csv(args.output)
            print(f"Exported {len(store.entries)} entries to {args.output}")
            return 0
        print(f"Added entry id {entry['id']} ({entry['type']})")
        return 0
    except ValidationError as error:
        print(f"error: {error}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    sys.exit(main())
