
from pathlib import Path
import pandas as pd
import hashlib
import json

PROJECT_DIR = Path(__file__).resolve().parent.parent
SOURCE_DIR = PROJECT_DIR / "data" / "monthly_source"
OUTPUT_DIR = PROJECT_DIR / "data" / "processed"

LOADED_FILE = OUTPUT_DIR / "monthly_loaded.csv"
DUPLICATES_FILE = OUTPUT_DIR / "monthly_duplicate_rows.csv"
RUN_LOG_FILE = OUTPUT_DIR / "monthly_run_log.csv"
STATE_FILE = OUTPUT_DIR / "monthly_loader_state.json"

OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

def file_hash(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()

def main():
    state = json.loads(STATE_FILE.read_text()) if STATE_FILE.exists() else {}
    loaded = pd.read_csv(LOADED_FILE, dtype=str).fillna("") if LOADED_FILE.exists() else pd.DataFrame()
    duplicates = pd.read_csv(DUPLICATES_FILE, dtype=str).fillna("") if DUPLICATES_FILE.exists() else pd.DataFrame()
    logs = pd.read_csv(RUN_LOG_FILE, dtype=str).fillna("") if RUN_LOG_FILE.exists() else pd.DataFrame()

    files = sorted(SOURCE_DIR.glob("VUVL_dockets_20*.csv"))
    files = [f for f in files if f.name != "VUVL_dockets_targets.csv"]

    if len(files) != 12:
        raise ValueError(f"Expected 12 monthly files, found {len(files)}")

    for path in files:
        digest = file_hash(path)

        if path.name in state:
            if state[path.name] != digest:
                raise ValueError(f"{path.name} changed after loading. Stop and check the source file.")
            logs = pd.concat([logs, pd.DataFrame([{
                "SOURCE_FILE": path.name,
                "ROWS_READ": 0,
                "ROWS_LOADED": 0,
                "ROWS_SET_ASIDE": 0,
                "STATUS": "SKIPPED_ALREADY_LOADED"
            }])], ignore_index=True)
            print(f"Skipped already loaded: {path.name}")
            continue

        df = pd.read_csv(path, dtype=str).fillna("")
        if not loaded.empty and list(df.columns) != [c for c in loaded.columns if c != "SOURCE_FILE"]:
            raise ValueError(f"Column mismatch in {path.name}")

        columns = list(df.columns)
        seen = set()
        if not loaded.empty:
            seen = set(map(tuple, loaded[columns].fillna("").values.tolist()))

        new_rows = []
        duplicate_rows = []

        for values in df[columns].values.tolist():
            key = tuple(values)
            if key in seen:
                duplicate_rows.append(values + [path.name, "EXACT_DUPLICATE_ROW"])
            else:
                new_rows.append(values + [path.name])
                seen.add(key)

        loaded_part = pd.DataFrame(new_rows, columns=columns + ["SOURCE_FILE"])
        duplicate_part = pd.DataFrame(
            duplicate_rows,
            columns=columns + ["SOURCE_FILE", "REASON_CODE"]
        )

        loaded = pd.concat([loaded, loaded_part], ignore_index=True)
        duplicates = pd.concat([duplicates, duplicate_part], ignore_index=True)

        logs = pd.concat([logs, pd.DataFrame([{
            "SOURCE_FILE": path.name,
            "ROWS_READ": len(df),
            "ROWS_LOADED": len(new_rows),
            "ROWS_SET_ASIDE": len(duplicate_rows),
            "STATUS": "LOADED"
        }])], ignore_index=True)

        state[path.name] = digest
        print(f"{path.name}: read={len(df)}, loaded={len(new_rows)}, set aside={len(duplicate_rows)}")

    loaded.to_csv(LOADED_FILE, index=False)
    duplicates.to_csv(DUPLICATES_FILE, index=False)
    logs.to_csv(RUN_LOG_FILE, index=False)
    STATE_FILE.write_text(json.dumps(state, indent=2))

    print("\nMONTHLY LOAD COMPLETE")
    print("Files processed:", len(state))
    print("Unique rows loaded:", len(loaded))
    print("Exact duplicate rows set aside:", len(duplicates))
    print("Run log:", RUN_LOG_FILE)

if __name__ == "__main__":
    main()
