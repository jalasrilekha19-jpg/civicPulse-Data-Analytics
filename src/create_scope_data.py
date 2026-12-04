import csv
from pathlib import Path

PROJECT_DIR = Path(__file__).resolve().parent.parent
DATA_DIR = PROJECT_DIR / "data" / "processed"

def in_scope(row):
    nature = row["NATURE"].strip().upper()
    return "BILLING" not in nature and "NEW CONNECTION" not in nature

# Filter loaded records
with open(DATA_DIR / "loaded.csv", encoding="utf-8-sig", newline="") as file:
    reader = csv.DictReader(file)
    fields = reader.fieldnames
    loaded = [row for row in reader if in_scope(row)]

with open(DATA_DIR / "in_scope_loaded.csv", "w", encoding="utf-8", newline="") as file:
    writer = csv.DictWriter(file, fieldnames=fields)
    writer.writeheader()
    writer.writerows(loaded)

# Filter rejected records for the in-scope rejects file
with open(DATA_DIR / "rejects_safe.csv", encoding="utf-8-sig", newline="") as file:
    reader = csv.DictReader(file)
    reject_fields = reader.fieldnames
    rejected = [row for row in reader if in_scope(row)]

with open(DATA_DIR / "in_scope_rejects.csv", "w", encoding="utf-8", newline="") as file:
    writer = csv.DictWriter(file, fieldnames=reject_fields)
    writer.writeheader()
    writer.writerows(rejected)

print("In-scope loaded:", len(loaded))
print("In-scope rejected:", len(rejected))
print("In-scope total:", len(loaded) + len(rejected))