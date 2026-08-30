from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.core.auth import get_current_user
from app.models.farmer import FarmerProfile
from app.models.user import User
from app.schemas.farmer import (
    FarmerProfileCreate,
    FarmerProfileResponse
)


router = APIRouter(
    prefix="/farmers",
    tags=["Farmers"]
)


@router.post(
    "/profile",
    response_model=FarmerProfileResponse
)
def create_farmer_profile(
    profile_data: FarmerProfileCreate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    if current_user.role != "farmer":
        raise HTTPException(
            status_code=403,
            detail="Only farmers can create a farmer profile"
        )

    existing_profile = db.query(FarmerProfile).filter(
        FarmerProfile.user_id == current_user.id
    ).first()

    if existing_profile:
        raise HTTPException(
            status_code=400,
            detail="Farmer profile already exists"
        )

    profile = FarmerProfile(
        user_id=current_user.id,
        location=profile_data.location,
        contact_number=profile_data.contact_number
    )

    db.add(profile)
    db.commit()
    db.refresh(profile)

    return profile


@router.get(
    "/profile",
    response_model=FarmerProfileResponse
)
def get_farmer_profile(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    if current_user.role != "farmer":
        raise HTTPException(
            status_code=403,
            detail="Only farmers can access this profile"
        )

    profile = db.query(FarmerProfile).filter(
        FarmerProfile.user_id == current_user.id
    ).first()

    if not profile:
        raise HTTPException(
            status_code=404,
            detail="Farmer profile not found"
        )

    return profile