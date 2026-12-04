
from pathlib import Path
import pandas as pd
import hashlib
import json
import argparse

PROJECT_DIR = Path(__file__).resolve().parent.parent
SOURCE_DIR = PROJECT_DIR / "data" / "monthly_source"

def get_hash(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()

def main():
    parser = argparse.ArgumentParser()
    parser.add_argument(
        "--order",
        choices=["forward", "reverse"],
        default="forward"
    )
    args = parser.parse_args()

    OUTPUT_DIR = (
        PROJECT_DIR / "data" / "processed"
        / "order_tests" / args.order
    )
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

    loaded_file = OUTPUT_DIR / "monthly_loaded.csv"
    duplicate_file = OUTPUT_DIR / "monthly_duplicate_rows.csv"
    log_file = OUTPUT_DIR / "monthly_run_log.csv"
    state_file = OUTPUT_DIR / "monthly_loader_state.json"

    files = sorted(SOURCE_DIR.glob("VUVL_dockets_20*.csv"))

    files = [
        f for f in files
        if f.name != "VUVL_dockets_targets.csv"
    ]

    if args.order == "reverse":
        files.reverse()

    if len(files) != 12:
        raise ValueError(f"Expected 12 monthly files, found {len(files)}")

    state = (
        json.loads(state_file.read_text())
        if state_file.exists() else {}
    )

    loaded = (
        pd.read_csv(loaded_file, dtype=str).fillna("")
        if loaded_file.exists() else pd.DataFrame()
    )

    duplicates = (
        pd.read_csv(duplicate_file, dtype=str).fillna("")
        if duplicate_file.exists() else pd.DataFrame()
    )

    logs = (
        pd.read_csv(log_file, dtype=str).fillna("")
        if log_file.exists() else pd.DataFrame()
    )

    for path in files:
        digest = get_hash(path)

        if path.name in state:
            if state[path.name] != digest:
                raise ValueError(
                    f"Source file changed: {path.name}"
                )
            print(f"Skipped already loaded: {path.name}")
            continue

        df = pd.read_csv(path, dtype=str).fillna("")
        columns = list(df.columns)

        if not loaded.empty:
            existing_columns = [
                c for c in loaded.columns if c != "SOURCE_FILE"
            ]
            if columns != existing_columns:
                raise ValueError(
                    f"Column mismatch: {path.name}"
                )

        seen = set()

        if not loaded.empty:
            seen = set(
                map(tuple, loaded[columns].values.tolist())
            )

        new_rows = []
        duplicate_rows = []

        for values in df[columns].values.tolist():
            key = tuple(values)

            if key in seen:
                duplicate_rows.append(
                    values + [path.name, "EXACT_DUPLICATE_ROW"]
                )
            else:
                new_rows.append(values + [path.name])
                seen.add(key)

        loaded_part = pd.DataFrame(
            new_rows,
            columns=columns + ["SOURCE_FILE"]
        )

        duplicate_part = pd.DataFrame(
            duplicate_rows,
            columns=columns + ["SOURCE_FILE", "REASON_CODE"]
        )

        loaded = pd.concat(
            [loaded, loaded_part], ignore_index=True
        )

        duplicates = pd.concat(
            [duplicates, duplicate_part], ignore_index=True
        )

        logs = pd.concat(
            [
                logs,
                pd.DataFrame([{
                    "SOURCE_FILE": path.name,
                    "ROWS_READ": len(df),
                    "ROWS_LOADED": len(new_rows),
                    "ROWS_SET_ASIDE": len(duplicate_rows),
                    "STATUS": "LOADED"
                }])
            ],
            ignore_index=True
        )

        state[path.name] = digest

        print(
            f"{path.name}: read={len(df)}, "
            f"loaded={len(new_rows)}, "
            f"set aside={len(duplicate_rows)}"
        )

    loaded.to_csv(loaded_file, index=False)
    duplicates.to_csv(duplicate_file, index=False)
    logs.to_csv(log_file, index=False)
    state_file.write_text(json.dumps(state, indent=2))

    print("\nORDER TEST COMPLETE")
    print("Order:", args.order)
    print("Files processed:", len(state))
    print("Unique loaded rows:", len(loaded))
    print("Exact duplicate rows set aside:", len(duplicates))
    print("Run log entries:", len(logs))
    print(
        "Unique months in run log:",
        logs["SOURCE_FILE"].nunique()
    )
    print("Output folder:", OUTPUT_DIR)

if __name__ == "__main__":
    main()
