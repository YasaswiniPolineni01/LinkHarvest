from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.core.auth import get_current_user
from app.models.crop import CropRecord
from app.models.user import User
from app.schemas.crop import CropCreate, CropResponse


router = APIRouter(
    prefix="/crops",
    tags=["Crops"]
)


@router.post(
    "",
    response_model=CropResponse
)
def create_crop(
    crop_data: CropCreate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    if current_user.role != "farmer":
        raise HTTPException(
            status_code=403,
            detail="Only farmers can add crop records"
        )

    if (
        crop_data.available_quantity +
        crop_data.held_quantity
    ) != crop_data.quantity:
        raise HTTPException(
            status_code=400,
            detail="Available quantity plus held quantity must equal total quantity"
        )

    crop = CropRecord(
        farmer_id=current_user.id,
        **crop_data.model_dump()
    )

    db.add(crop)
    db.commit()
    db.refresh(crop)

    return crop


@router.get(
    "",
    response_model=list[CropResponse]
)
def get_my_crops(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    if current_user.role != "farmer":
        raise HTTPException(
            status_code=403,
            detail="Only farmers can access crop records"
        )

    return db.query(CropRecord).filter(
        CropRecord.farmer_id == current_user.id
    ).all()