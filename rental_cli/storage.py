import json
import os
from datetime import date, datetime

VALID_TYPES = {"message", "repair", "payment", "deposit"}
DATA_FILE = "records.json"


class ValidationError(ValueError):
    pass


def parse_date(value):
    if value is None or value == "":
        return date.today().isoformat()
    if isinstance(value, date) and not isinstance(value, datetime):
        return value.isoformat()
    try:
        return datetime.strptime(str(value), "%Y-%m-%d").date().isoformat()
    except (TypeError, ValueError):
        raise ValidationError(f"invalid date: {value!r} (use YYYY-MM-DD)")


def parse_amount(value):
    try:
        amount = float(value)
    except (TypeError, ValueError):
        raise ValidationError(f"invalid amount: {value!r}")
    if amount <= 0:
        raise ValidationError("amount must be greater than zero")
    return round(amount, 2)


def require_text(value, field):
    if not value or not str(value).strip():
        raise ValidationError(f"{field} must not be empty")
    return str(value).strip()


class Store:
    def __init__(self, path):
        self.path = path
        self.entries = []
        self._next_id = 1
        self.load()

    def load(self):
        if not os.path.exists(self.path):
            return
        try:
            with open(self.path, "r", encoding="utf-8") as handle:
                data = json.load(handle)
        except (json.JSONDecodeError, OSError):
            self.entries = []
            self._next_id = 1
            return
        if isinstance(data, dict):
            data = data.get("entries", [])
        self.entries = list(data)
        if self.entries:
            self._next_id = max(int(entry.get("id", 0)) for entry in self.entries) + 1

    def save(self):
        directory = os.path.dirname(os.path.abspath(self.path))
        if directory:
            os.makedirs(directory, exist_ok=True)
        with open(self.path, "w", encoding="utf-8") as handle:
            json.dump(self.entries, handle, indent=2)

    def add_entry(self, kind, fields):
        if kind not in VALID_TYPES:
            raise ValidationError(f"unknown entry type: {kind}")
        entry = {"id": self._next_id, "type": kind, "created_at": datetime.now().isoformat()}
        entry.update(fields)
        self._validate(entry)
        self.entries.append(entry)
        self._next_id += 1
        self.save()
        return entry

    def _validate(self, entry):
        kind = entry["type"]
        if kind == "message":
            entry["landlord"] = require_text(entry.get("landlord", ""), "landlord")
            entry["text"] = require_text(entry.get("text", ""), "text")
            entry["direction"] = entry.get("direction", "in")
            if entry["direction"] not in ("in", "out"):
                raise ValidationError("direction must be 'in' or 'out'")
            entry["date"] = parse_date(entry.get("date"))
        elif kind == "repair":
            entry["description"] = require_text(entry.get("description", ""), "description")
            entry["status"] = entry.get("status", "open")
            if entry["status"] not in ("open", "fixed", "pending"):
                raise ValidationError("status must be open, fixed, or pending")
            entry["date_requested"] = parse_date(entry.get("date_requested"))
            if entry.get("date_resolved"):
                entry["date_resolved"] = parse_date(entry["date_resolved"])
                if entry["date_resolved"] < entry["date_requested"]:
                    raise ValidationError("date_resolved cannot be before date_requested")
        elif kind in ("payment", "deposit"):
            entry["amount"] = parse_amount(entry.get("amount"))
            entry["date"] = parse_date(entry.get("date"))
            note = entry.get("note", "")
            entry["note"] = require_text(note, "note") if note else ""

    def list_entries(self, kind=None):
        if kind:
            return [e for e in self.entries if e.get("type") == kind]
        return list(self.entries)

    def export_csv(self, path):
        import csv

        columns = [
            "id", "type", "created_at", "date", "date_requested", "date_resolved",
            "landlord", "direction", "text", "description", "status", "amount", "note",
        ]
        extra = []
        for entry in self.entries:
            for key in entry:
                if key not in columns and key not in extra:
                    extra.append(key)
        fieldnames = columns + extra
        directory = os.path.dirname(os.path.abspath(path))
        if directory:
            os.makedirs(directory, exist_ok=True)
        with open(path, "w", encoding="utf-8", newline="") as handle:
            writer = csv.DictWriter(handle, fieldnames=fieldnames, extrasaction="ignore")
            writer.writeheader()
            for entry in self.entries:
                writer.writerow(entry)
        return fieldnames
