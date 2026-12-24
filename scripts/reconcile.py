"""Streaming comparison of consistently exported synthetic migration CSVs."""
import argparse
import csv
from decimal import Decimal, InvalidOperation
from itertools import dropwhile
from pathlib import Path

SCHEMAS = {
    "customers": ("customer_id", "customer_name", "notes_is_null", "notes", "created_at"),
    "orders": ("order_id", "customer_id", "amount", "status", "created_at"),
    "migration_marker": ("marker_id", "label"),
}


def rows(path, fields):
    with path.open(encoding="utf-8-sig", newline="") as stream:
        # Tolerate blank lines before an export header.
        reader = csv.DictReader(dropwhile(lambda line: not line.strip(), stream))
        if tuple(reader.fieldnames or ()) != fields:
            raise ValueError(f"Unexpected header in {path.name}")
        previous = None
        for row in reader:
            if None in row or any(value is None for value in row.values()):
                raise ValueError(f"Malformed CSV row in {path.name}")
            key = int(row[fields[0]])
            if previous is not None and key <= previous:
                raise ValueError(f"Duplicate or unsorted key in {path.name}")
            previous = key
            values = []
            for col in fields:
                value = row[col]
                if col.endswith("_id") or col == "notes_is_null":
                    value = int(value)
                    if col == "notes_is_null" and value not in (0, 1):
                        raise ValueError("Invalid null flag")
                elif col == "amount":
                    value = Decimal(value)
                    if not value.is_finite():
                        raise ValueError("Non-finite amount")
                values.append(value)
            yield key, tuple(values)


def compare(source, target, fields):
    # Merge by key so one missing record does not shift every subsequent row.
    left = iter(rows(source, fields))
    right = iter(rows(target, fields))
    a, b = next(left, None), next(right, None)
    result = dict(matched=0, changed=0, missing=0, extra=0)
    while a is not None or b is not None:
        if b is None or (a is not None and a[0] < b[0]):
            result["missing"] += 1
            a = next(left, None)
        elif a is None or b[0] < a[0]:
            result["extra"] += 1
            b = next(right, None)
        else:
            result["matched" if a[1] == b[1] else "changed"] += 1
            a, b = next(left, None), next(right, None)
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--source", required=True, type=Path)
    parser.add_argument("--target", required=True, type=Path)
    args = parser.parse_args()
    failed = False
    for table, fields in SCHEMAS.items():
        try:
            result = compare(args.source / (table + ".csv"),
                             args.target / (table + ".csv"), fields)
            print(f"{table}: {result}")
            failed |= any(result[k] for k in ("changed", "missing", "extra"))
        except (OSError, ValueError, InvalidOperation, csv.Error) as exc:
            # Don't print field content; conversion errors can include row data.
            print(f"{table}: validation error ({type(exc).__name__})")
            failed = True
    return int(failed)


if __name__ == "__main__":
    raise SystemExit(main())
