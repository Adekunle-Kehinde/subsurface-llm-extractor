from unittest.mock import MagicMock
import pytest
from pydantic import ValidationError

from app.exporter import export_intervals_csv, intervals_to_dataframe
from app.extractor import LocalReportExtractor
from app.schemas import DrillingReportExtraction


def test_valid_extraction_schema():
    payload = {
        "well_id": "BH-04",
        "location": "Ikorodu Sector B, Lagos State",
        "total_depth_m": 42.0,
        "water_strike_m": 24.0,
        "intervals": [
            {
                "top_depth_m": 0.0,
                "bottom_depth_m": 4.5,
                "rock_type": "silty topsoil",
                "confidence": "high",
            },
            {
                "top_depth_m": 18.0,
                "bottom_depth_m": 31.5,
                "rock_type": "quartz sand",
                "confidence": "medium",
            },
        ],
        "hazards_or_notes": ["Slight hole caving between 22m and 27m"],
    }
    parsed = DrillingReportExtraction.model_validate(payload)
    assert parsed.well_id == "BH-04"
    assert len(parsed.intervals) == 2


def test_invalid_confidence_rejected():
    with pytest.raises(ValidationError):
        DrillingReportExtraction.model_validate(
            {
                "intervals": [
                    {
                        "top_depth_m": 0.0,
                        "bottom_depth_m": 5.0,
                        "rock_type": "clay",
                        "confidence": "certain",
                    }
                ]
            }
        )


def test_exporter_dataframe_and_csv(tmp_path):
    extraction = DrillingReportExtraction(
        well_id="BH-04",
        location="Lagos",
        total_depth_m=30.0,
        intervals=[
            {
                "top_depth_m": 0.0,
                "bottom_depth_m": 10.0,
                "rock_type": "clay",
                "confidence": "high",
            }
        ],
        hazards_or_notes=["None"],
    )
    df = intervals_to_dataframe(extraction)
    assert df.loc[0, "thickness_m"] == 10.0

    csv_path = export_intervals_csv(extraction, tmp_path / "intervals.csv")
    assert csv_path.exists()
    content = csv_path.read_text(encoding="utf-8")
    assert "quartz sand" not in content
    assert "clay" in content


def test_extractor_retries_on_invalid_json_then_succeeds():
    extractor = LocalReportExtractor(model="llama3.2:3b")
    mock_client = MagicMock()

    bad_resp = MagicMock()
    bad_resp.message.content = '{"well_id": "BH-04", "total_depth_m": "not-a-number"}'

    good_resp = MagicMock()
    good_resp.message.content = (
        '{"well_id": "BH-04", "location": "Lagos", "total_depth_m": 42.0, '
        '"water_strike_m": 24.0, "intervals": [], "hazards_or_notes": []}'
    )

    mock_client.chat.side_effect = [bad_resp, good_resp]
    extractor.client = mock_client

    result = extractor.extract("Sample report", max_retries=2)
    assert result.attempts == 2
    assert result.data.total_depth_m == 42.0