"""Read SocketSpot observations from a UTF-8 CSV file."""

import csv
from datetime import datetime

REQUIRED = (
    "seat_id", "observation_date", "observation_time_ist",
    "charging_access", "occupied", "laptop_user", "socket_in_use",
)


def _snapshot_key(row):
    """Normalize seat and time before checking duplicates."""
    for field in ("seat_id", "observation_date", "observation_time_ist"):
        if not row[field]:
            raise ValueError(f"Missing {field}")

    row["seat_id"] = row["seat_id"].upper()
    stamp = f"{row['observation_date']} {row['observation_time_ist']}"
    try:
        observed = datetime.strptime(stamp, "%Y-%m-%d %H:%M")
    except ValueError as exc:
        raise ValueError(f"Invalid date or IST time: {stamp!r} (expected YYYY-MM-DD HH:MM)") from exc

    row["observation_date"] = observed.date().isoformat()
    row["observation_time_ist"] = observed.strftime("%H:%M")

    return row["seat_id"], row["observation_date"], row["observation_time_ist"]


def _parse_row(row):
    """Convert observation flags to booleans, reserving None for N/A."""
    for field in ("charging_access", "occupied", "laptop_user", "socket_in_use"):
        value = row[field].lower()
        if not value:
            raise ValueError(f"Missing {field}")
        if field == "socket_in_use" and not row["charging_access"]:
            if value != "n/a":
                raise ValueError("socket_in_use must be N/A without charging access")
            row[field] = None
        elif value in ("yes", "no"):
            row[field] = value == "yes"
        else:
            raise ValueError(f"{field} must be Yes or No, got {row[field]!r}")

    if row["laptop_user"] and not row["occupied"]:
        raise ValueError("A laptop user requires an occupied seat")
    return row


def load_data(path):
    """Return (valid rows, errors, warnings), with line numbers in messages.

    Raise ValueError for unreadable CSV structure or encoding. File system
    errors propagate as OSError. Exclude every copy of a duplicate seat
    within a snapshot, even when one copy has invalid observation values.
    """
    errors = []
    warnings = []
    seats = {}
    first_lines = {}
    reader = None
    try:
        with open(path, encoding="utf-8-sig", newline="") as source:
            reader = csv.reader(source, strict=True)
            columns = [name.strip().lower() for name in next(reader, [])]
            if not columns:
                raise ValueError("Empty CSV or missing header")
            if "" in columns or len(columns) != len(set(columns)):
                raise ValueError("Blank or duplicate column name")
            missing = [field for field in REQUIRED if field not in columns]
            if missing:
                raise ValueError("Missing columns: " + ", ".join(missing))

            for values in reader:
                line = reader.line_num
                if not values:
                    continue
                if len(values) != len(columns):
                    errors.append(f"Line {line}: expected {len(columns)} fields, got {len(values)}")
                    continue
                row = dict(zip(columns, (value.strip() for value in values)))
                try:
                    key = _snapshot_key(row)
                except ValueError as exc:
                    errors.append(f"Line {line}: {exc}")
                    continue

                if key in first_lines:
                    errors.append(f"Lines {first_lines[key]} and {line}: duplicate {key[0]} "
                                  f"at {key[1]} {key[2]} IST, all copies excluded")
                    seats.pop(key, None)
                    continue
                first_lines[key] = line
                try:
                    seats[key] = _parse_row(row)
                except ValueError as exc:
                    errors.append(f"Line {line}: {exc}")
    except UnicodeDecodeError as exc:
        raise ValueError("CSV must be encoded as UTF-8") from exc
    except csv.Error as exc:
        raise ValueError(f"Malformed CSV near line {reader.line_num}: {exc}") from exc

    if not first_lines and not errors:
        raise ValueError("CSV contains no observations")
    for key, seat in seats.items():
        if not seat["occupied"] and seat["socket_in_use"]:
            warnings.append(f"Line {first_lines[key]}: {key[0]} is empty but its socket is in use")
    return list(seats.values()), errors, warnings
