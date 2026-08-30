from datetime import date
from pydantic import BaseModel, Field


class CropCreate(BaseModel):
    crop: str
    variety: str | None = None

    quantity: float = Field(gt=0)
    expected_harvest_date: date | None = None
    crop_stage: str | None = None

    location: str
    expected_quality: str | None = None

    available_quantity: float = Field(ge=0)
    held_quantity: float = Field(ge=0)

    desired_selling_price: float | None = Field(default=None, gt=0)


class CropResponse(CropCreate):
    id: int
    farmer_id: int

    class Config:
        from_attributes = True