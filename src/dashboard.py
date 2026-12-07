
"""Dashboard data source for CivicPulse."""

import pandas as pd

from src.measures import (
    calculate_volume,
    calculate_median_time_to_close,
    calculate_p90_time_to_close,
    calculate_open_backlog,
    calculate_share_closed_within_allowed_time,
)


def get_dashboard_metrics(data_path="data/processed/monthly_loaded.csv",
                          standards=None):
    """Return dashboard values from the central measures module."""
    rows = pd.read_csv(data_path)

    metrics = {
        "volume": calculate_volume(rows),
        "median_time_to_close_hours": calculate_median_time_to_close(rows),
        "p90_time_to_close_hours": calculate_p90_time_to_close(rows),
        "open_backlog": calculate_open_backlog(rows),
        "share_closed_within_allowed_time_percent": None,
        "compliance_note": "Pending approved Urban/Rural classification",
    }

    if standards is not None and "AREA_TYPE" in rows.columns:
        metrics["share_closed_within_allowed_time_percent"] = (
            calculate_share_closed_within_allowed_time(rows, standards)
        )
        metrics["compliance_note"] = "Calculated using supplied standards"

    return metrics
