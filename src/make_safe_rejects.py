import csv
from pathlib import Path

PROJECT_DIR = Path(__file__).resolve().parent.parent

INPUT_FILE = PROJECT_DIR / "data" / "processed" / "rejects.csv"
OUTPUT_FILE = PROJECT_DIR / "data" / "processed" / "rejects_safe.csv"

# Keep project-related fields only.
SAFE_COLUMNS = [
    "DOCKET_NO",
    "LOGGED_AT",
    "CLOSED_AT",
    "NATURE",
    "SUBDIVISION",
    "STATUS",
    "REASON_CODE",
    "REASON_DETAILS",
    "SOURCE_FILE_NAME"
]

with open(INPUT_FILE, "r", encoding="utf-8-sig", newline="") as source:
    reader = csv.DictReader(source)
    safe_rows = [
        {column: row[column] for column in SAFE_COLUMNS}
        for row in reader
    ]

with open(OUTPUT_FILE, "w", encoding="utf-8", newline="") as output:
    writer = csv.DictWriter(output, fieldnames=SAFE_COLUMNS)
    writer.writeheader()
    writer.writerows(safe_rows)

print("Safe rejects file created successfully.")
print("Records:", len(safe_rows))
print("Saved at:", OUTPUT_FILE)