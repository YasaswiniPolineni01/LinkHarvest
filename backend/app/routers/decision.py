from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.schemas.decision import DecisionRequest, DecisionResponse
from app.services.decision_service import generate_decision


router = APIRouter(
    prefix="/decision",
    tags=["Phase 3 - Decision Engine"]
)


@router.post(
    "/recommend",
    response_model=DecisionResponse
)
def get_recommendation(
    request: DecisionRequest,
    db: Session = Depends(get_db)
):
    result = generate_decision(
        db=db,
        crop=request.crop,
        market=request.market,
        location=request.location,
        days=request.days,
    )

    if result["decision"] == "NO_DATA":
        raise HTTPException(
            status_code=404,
            detail=result["reason"]
        )

    return result