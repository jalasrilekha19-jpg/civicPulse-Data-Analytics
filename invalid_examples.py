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

print("Invalid LOGGED_AT examples:")
count = 0

for row in rows:
    value = row["LOGGED_AT"]
    if value.strip() and not valid_date(value):
        print(row["DOCKET_NO"], repr(value))
        count += 1
        if count == 10:
            break

print("\nInvalid CLOSED_AT examples:")
count = 0

for row in rows:
    value = row["CLOSED_AT"]
    if value.strip() and not valid_date(value):
        print(row["DOCKET_NO"], repr(value))
        count += 1
        if count == 10:
            break