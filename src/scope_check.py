import csv
from pathlib import Path

PROJECT_DIR = Path(__file__).resolve().parent.parent

for filename in ["loaded.csv", "rejects.csv"]:
    path = PROJECT_DIR / "data" / "processed" / filename

    with open(path, encoding="utf-8-sig", newline="") as file:
        rows = list(csv.DictReader(file))

    out_of_scope = [
        row for row in rows
        if "BILLING" in row["NATURE"].upper()
        or "NEW CONNECTION" in row["NATURE"].upper()
    ]

    print(filename)
    print("Out-of-scope records:", len(out_of_scope))
    print()