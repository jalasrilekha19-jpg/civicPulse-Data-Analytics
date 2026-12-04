
from pathlib import Path
import pandas as pd

PROJECT_DIR = Path(__file__).resolve().parent.parent
INPUT_FILE = PROJECT_DIR / "data" / "processed" / "monthly_loaded.csv"
OUTPUT_DIR = PROJECT_DIR / "data" / "processed"

def main():
    if not INPUT_FILE.exists():
        print("Error: monthly_loaded.csv not found.")
        return

    df = pd.read_csv(INPUT_FILE, dtype=str)

    # Keep records that contain feeder information
    df = df[df["FEEDER"].notna()].copy()

    # Parse mixed date formats
    df["LOGGED_DT"] = pd.to_datetime(
        df["LOGGED_AT"],
        format="mixed",
        dayfirst=True,
        errors="coerce"
    )

    invalid_dates = df["LOGGED_DT"].isna().sum()
    df = df.dropna(subset=["LOGGED_DT"])
    df["DATE"] = df["LOGGED_DT"].dt.date

    # Group dockets by feeder and date
    candidates = (
        df.groupby(["FEEDER", "DATE"])
        .agg(
            DOCKET_COUNT=("DOCKET_NO", "size"),
            FIRST_LOGGED=("LOGGED_DT", "min"),
            LAST_LOGGED=("LOGGED_DT", "max"),
            SUBDIVISIONS=(
                "SUBDIVISION",
                lambda x: "; ".join(sorted(x.dropna().unique()))
            ),
            OPEN_COUNT=(
                "STATUS",
                lambda x: (x.str.upper() == "OPEN").sum()
            ),
            CLOSED_COUNT=(
                "STATUS",
                lambda x: (x.str.upper() == "CLOSED").sum()
            )
        )
        .reset_index()
    )

    candidates["DURATION_MINUTES"] = (
        candidates["LAST_LOGGED"] - candidates["FIRST_LOGGED"]
    ).dt.total_seconds() / 60

    candidates["REVIEW_STATUS"] = (
        "PROVISIONAL - CLIENT CONFIRMATION REQUIRED"
    )

    # Save all feeder-date candidates
    candidates.to_csv(
        OUTPUT_DIR / "feeder_date_candidates.csv",
        index=False
    )

    # Save groups with at least 10 dockets for review
    review = candidates[
        candidates["DOCKET_COUNT"] >= 10
    ].sort_values("DOCKET_COUNT", ascending=False)

    review.to_csv(
        OUTPUT_DIR / "feeder_event_review.csv",
        index=False
    )

    print("FEEDER EVENT ANALYSIS")
    print("---------------------")
    print("Loaded records:", len(pd.read_csv(INPUT_FILE, dtype=str)))
    print("Records with feeder:", len(df))
    print("Invalid dates:", invalid_dates)
    print("Candidate groups:", len(candidates))
    print("Groups with 10+ dockets:", len(review))
    print("Groups with 50+ dockets:", (candidates["DOCKET_COUNT"] >= 50).sum())
    print("Total dockets:", candidates["DOCKET_COUNT"].sum())
    print("\nTop 5 candidates:")
    print(
        review[
            ["FEEDER", "DATE", "DOCKET_COUNT", "DURATION_MINUTES"]
        ].head(5).to_string(index=False)
    )
    print("\nAnalysis completed. Candidate groups are not confirmed faults.")

if __name__ == "__main__":
    main()
