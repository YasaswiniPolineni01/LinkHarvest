from datetime import date

from pydantic import BaseModel, Field


class MarketPriceCreate(BaseModel):
    crop: str
    market: str
    location: str

    price: float = Field(gt=0)
    arrivals: float | None = Field(default=None, ge=0)

    price_date: date