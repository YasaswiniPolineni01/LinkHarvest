from typing import List, Optional

from pydantic import BaseModel


class WeatherResponse(BaseModel):
    location: str
    temperature_c: float
    condition: str
    rain_probability: Optional[float] = None
    rain_amount_mm: Optional[float] = None
    forecast_date: Optional[str] = None
    alerts: List[str] = []