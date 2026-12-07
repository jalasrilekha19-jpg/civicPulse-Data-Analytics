
"""Central module for CivicPulse service performance measures."""

import pandas as pd
import numpy as np

EXCLUDED = {"BILLING", "NEW CONNECTION", "TEST"}


def eligible_rows(rows):
    """Keep eligible records and count each docket only once."""
    records = rows.to_dict("records") if isinstance(rows, pd.DataFrame) else list(rows)

    result = []
    seen = set()

    for row in records:
        nature = str(row.get("NATURE", "")).strip().upper()
        docket = str(row.get("DOCKET_NO", "")).strip()

        if nature in EXCLUDED or not docket or docket == "nan":
            continue

        if docket not in seen:
            seen.add(docket)
            result.append(row)

    return result


def status(row):
    return str(row.get("STATUS", "")).strip().upper()


def duration_hours(row):
    logged = pd.to_datetime(
        row.get("LOGGED_AT"), format="mixed",
        dayfirst=True, errors="coerce"
    )
    closed = pd.to_datetime(
        row.get("CLOSED_AT"), format="mixed",
        dayfirst=True, errors="coerce"
    )

    if pd.isna(logged) or pd.isna(closed):
        return None

    hours = (closed - logged).total_seconds() / 3600
    return hours if hours >= 0 else None


def closed_durations(rows):
    durations = []

    for row in eligible_rows(rows):
        if status(row) == "CLOSED":
            hours = duration_hours(row)
            if hours is not None:
                durations.append(hours)

    return durations


def calculate_volume(rows):
    """Count unique in-scope service dockets."""
    return len(eligible_rows(rows))


def calculate_median_time_to_close(rows):
    """Calculate median closure time in hours."""
    values = closed_durations(rows)
    return float(np.median(values)) if values else None


def calculate_p90_time_to_close(rows):
    """Calculate P90 closure time in hours."""
    values = closed_durations(rows)
    return float(np.percentile(values, 90)) if values else None


def calculate_open_backlog(rows):
    """Count unique open and in-progress dockets."""
    return sum(
        1 for row in eligible_rows(rows)
        if status(row) in {"OPEN", "IN PROGRESS"}
    )


def calculate_share_closed_within_allowed_time(rows, standards):
    """Calculate percentage closed within approved standards."""
    eligible_closed = []

    for row in eligible_rows(rows):
        if status(row) != "CLOSED":
            continue

        hours = duration_hours(row)
        if hours is None:
            continue

        nature = str(row.get("NATURE", "")).strip().upper()
        area = str(row.get("AREA_TYPE", "")).strip().upper()
        key = (nature, area)

        if key not in standards:
            raise ValueError(f"Missing approved standard for {key}")

        eligible_closed.append((hours, float(standards[key])))

    if not eligible_closed:
        return None

    within = sum(
        hours <= allowed
        for hours, allowed in eligible_closed
    )

    return within / len(eligible_closed) * 100
