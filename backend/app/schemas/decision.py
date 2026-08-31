from typing import Optional

from pydantic import BaseModel, Field


class DecisionRequest(BaseModel):
    crop: str = Field(
        ...,
        example="Tomato"
    )

    market: Optional[str] = Field(
        None,
        example="Guntur Market"
    )

    location: Optional[str] = Field(
        None,
        example="Guntur"
    )

    days: int = Field(
        7,
        ge=1,
        le=30,
        example=7
    )


class ForecastResponse(BaseModel):
    crop: str
    market: str
    location: str
    current_price: float
    forecast_price: float
    days: int
    trend: str
    confidence: float
    data_points_used: int


class DecisionResponse(BaseModel):
    decision: str
    reason: str
    current_price: Optional[float] = None
    forecast_price: Optional[float] = None
    percentage_change: Optional[float] = None
    trend: Optional[str] = None
    confidence: Optional[float] = None
    data_points_used: Optional[int] = None