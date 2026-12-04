
import csv
from collections import Counter

file_path = "data/raw/VUVL_dockets_2025_11.csv"

logged_formats = Counter()
closed_formats = Counter()

with open(file_path, encoding="utf-8-sig", newline="") as file:
    reader = csv.DictReader(file)

    for row in reader:
        logged_formats[row["LOGGED_AT"].strip()] += 1
        closed_formats[row["CLOSED_AT"].strip()] += 1

print("LOGGED_AT examples:")
for value, count in logged_formats.most_common(10):
    print(repr(value), ":", count)

print("\nCLOSED_AT examples:")
for value, count in closed_formats.most_common(10):
    print(repr(value), ":", count)
