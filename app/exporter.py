from pathlib import Path
import pandas as pd
from app.schemas import DrillingReportExtraction


def intervals_to_dataframe(extraction: DrillingReportExtraction) -> pd.DataFrame:
    """Flatten lithology intervals into a pandas DataFrame for CSV/analysis export."""
    rows = [
        {
            "well_id": extraction.well_id,
            "location": extraction.location,
            "total_depth_m": extraction.total_depth_m,
            "water_strike_m": extraction.water_strike_m,
            "top_depth_m": interval.top_depth_m,
            "bottom_depth_m": interval.bottom_depth_m,
            "thickness_m": round(interval.bottom_depth_m - interval.top_depth_m, 3),
            "rock_type": interval.rock_type,
            "confidence": interval.confidence,
            "notes": " | ".join(extraction.hazards_or_notes),
        }
        for interval in extraction.intervals
    ]

    if not rows:
        return pd.DataFrame(
            [
                {
                    "well_id": extraction.well_id,
                    "location": extraction.location,
                    "total_depth_m": extraction.total_depth_m,
                    "water_strike_m": extraction.water_strike_m,
                    "top_depth_m": None,
                    "bottom_depth_m": None,
                    "thickness_m": None,
                    "rock_type": None,
                    "confidence": None,
                    "notes": " | ".join(extraction.hazards_or_notes),
                }
            ]
        )

    return pd.DataFrame(rows)


def export_intervals_csv(extraction: DrillingReportExtraction, output_path: str | Path) -> Path:
    path = Path(output_path)
    path.parent.mkdir(parents=True, exist_ok=True)
    df = intervals_to_dataframe(extraction)
    df.to_csv(path, index=False)
    return path
    