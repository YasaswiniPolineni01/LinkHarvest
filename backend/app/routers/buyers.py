from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.core.auth import get_current_user
from app.models.buyer import BuyerProfile
from app.models.user import User
from app.schemas.buyer import (
    BuyerProfileCreate,
    BuyerProfileResponse
)


router = APIRouter(
    prefix="/buyers",
    tags=["Buyers"]
)


@router.post(
    "/profile",
    response_model=BuyerProfileResponse
)
def create_buyer_profile(
    profile_data: BuyerProfileCreate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    if current_user.role != "buyer":
        raise HTTPException(
            status_code=403,
            detail="Only buyers can create a buyer profile"
        )

    existing_profile = db.query(BuyerProfile).filter(
        BuyerProfile.user_id == current_user.id
    ).first()

    if existing_profile:
        raise HTTPException(
            status_code=400,
            detail="Buyer profile already exists"
        )

    profile = BuyerProfile(
        user_id=current_user.id,
        business_name=profile_data.business_name,
        location=profile_data.location,
        contact_number=profile_data.contact_number
    )

    db.add(profile)
    db.commit()
    db.refresh(profile)

    return profile


@router.get(
    "/profile",
    response_model=BuyerProfileResponse
)
def get_buyer_profile(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    if current_user.role != "buyer":
        raise HTTPException(
            status_code=403,
            detail="Only buyers can access a buyer profile"
        )

    profile = db.query(BuyerProfile).filter(
        BuyerProfile.user_id == current_user.id
    ).first()

    if not profile:
        raise HTTPException(
            status_code=404,
            detail="Buyer profile not found"
        )

    return profile