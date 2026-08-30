from pydantic import BaseModel


class FarmerProfileCreate(BaseModel):
    location: str | None = None
    contact_number: str | None = None


class FarmerProfileResponse(BaseModel):
    id: int
    user_id: int
    location: str | None
    contact_number: str | None

    class Config:
        from_attributes = True