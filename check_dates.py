
import csv
from datetime import datetime

file_path = "data/raw/VUVL_dockets_2025_11.csv"

formats = [
    "%d-%m-%Y %H:%M",
    "%d/%m/%Y %H:%M",
    "%Y-%m-%d %H:%M:%S",
    "%Y-%m-%dT%H:%M:%S",
    "%d/%m/%y %I:%M %p",
    "%d-%m-%y %I:%M %p",
    "%d/%m/%Y %I:%M %p",
    "%d-%m-%Y %I:%M %p"
]

def valid_date(value):
    for fmt in formats:
        try:
            datetime.strptime(value.strip(), fmt)
            return True
        except ValueError:
            pass
    return False

with open(file_path, encoding="utf-8-sig") as file:
    rows = list(csv.DictReader(file))

missing_logged = 0
missing_closed = 0
invalid_logged = 0
invalid_closed = 0

for row in rows:
    logged = row["LOGGED_AT"].strip()
    closed = row["CLOSED_AT"].strip()

    if not logged:
        missing_logged += 1
    elif not valid_date(logged):
        invalid_logged += 1

    if not closed:
        missing_closed += 1
    elif not valid_date(closed):
        invalid_closed += 1

print("Total records:", len(rows))
print("Missing LOGGED_AT:", missing_logged)
print("Invalid LOGGED_AT:", invalid_logged)
print("Missing CLOSED_AT:", missing_closed)
print("Invalid CLOSED_AT:", invalid_closed)
