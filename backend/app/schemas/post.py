from datetime import date
from typing import Literal

from pydantic import BaseModel, Field


class PostCreate(BaseModel):
    post_type: Literal["supply", "demand"]

    crop: str
    variety: str | None = None

    quantity: float = Field(gt=0)
    quality: str | None = None
    price: float | None = Field(default=None, gt=0)

    availability_date: date | None = None
    required_date: date | None = None

    location: str | None = None


class PostResponse(PostCreate):
    id: int
    user_id: int

    class Config:
        from_attributes = True