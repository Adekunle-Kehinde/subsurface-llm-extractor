from typing import Literal
from pydantic import BaseModel, Field


class LithologyInterval(BaseModel):
    top_depth_m: float = Field(..., ge=0)
    bottom_depth_m: float = Field(..., ge=0)
    rock_type: str
    confidence: Literal["low", "medium", "high"] = "medium"


class DrillingReportExtraction(BaseModel):
    well_id: str | None = None
    location: str | None = None
    total_depth_m: float | None = Field(default=None, ge=0)
    water_strike_m: float | None = Field(default=None, ge=0)
    intervals: list[LithologyInterval] = Field(default_factory=list)
    hazards_or_notes: list[str] = Field(default_factory=list)