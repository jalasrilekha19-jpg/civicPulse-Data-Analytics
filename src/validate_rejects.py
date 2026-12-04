
import csv
from pathlib import Path
from datetime import datetime

PROJECT_DIR = Path(__file__).resolve().parent.parent

RAW_FILE = PROJECT_DIR / "data" / "raw" / "VUVL_dockets_2025_11.csv"
OUTPUT_DIR = PROJECT_DIR / "data" / "processed"

OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

DATE_FORMATS = [
    "%d-%m-%Y %H:%M",
    "%d/%m/%Y %H:%M",
    "%Y-%m-%d %H:%M:%S",
    "%Y-%m-%dT%H:%M:%S",
    "%d/%m/%y %I:%M %p",
    "%d-%m-%y %I:%M %p",
    "%d/%m/%Y %I:%M %p",
    "%d-%m-%Y %I:%M %p"
]

def parse_date(value):
    value = value.strip()

    if not value:
        return None

    for fmt in DATE_FORMATS:
        try:
            return datetime.strptime(value, fmt)
        except ValueError:
            continue

    return None

loaded = []
rejected = []

with open(RAW_FILE, "r", encoding="utf-8-sig", newline="") as file:
    reader = csv.DictReader(file)

    for row in reader:
        logged = parse_date(row["LOGGED_AT"])
        closed = parse_date(row["CLOSED_AT"])

        if logged and closed and closed < logged:
            rejected_row = row.copy()
            rejected_row["REASON_CODE"] = "CLOSED_BEFORE_LOGGED"
            rejected_row["REASON_DETAILS"] = (
                "Closing time is earlier than logging time"
            )
            rejected_row["SOURCE_FILE_NAME"] = RAW_FILE.name
            rejected.append(rejected_row)
        else:
            loaded.append(row)

def save_csv(filename, rows):
    if not rows:
        print(filename, "has no records.")
        return

    with open(
        OUTPUT_DIR / filename,
        "w",
        encoding="utf-8",
        newline=""
    ) as file:
        writer = csv.DictWriter(file, fieldnames=rows[0].keys())
        writer.writeheader()
        writer.writerows(rows)

save_csv("loaded.csv", loaded)
save_csv("rejects.csv", rejected)

print("Raw rows:", len(loaded) + len(rejected))
print("Loaded rows:", len(loaded))
print("Rejected rows:", len(rejected))
print("Total check:", len(loaded) + len(rejected))
