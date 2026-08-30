from pydantic import BaseModel


class BuyerProfileCreate(BaseModel):
    business_name: str
    location: str | None = None
    contact_number: str | None = None


class BuyerProfileResponse(BaseModel):
    id: int
    user_id: int
    business_name: str
    location: str | None
    contact_number: str | None

    class Config:
        from_attributes = True