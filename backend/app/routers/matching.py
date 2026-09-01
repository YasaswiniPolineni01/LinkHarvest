from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.core.auth import get_current_user
from app.models.post import SupplyDemandPost
from app.models.user import User
from app.models.buyer import BuyerProfile
from app.schemas.matching import MatchResponse
from app.services.matching import calculate_match_score


router = APIRouter(
    prefix="/matching",
    tags=["Matching"]
)


@router.get(
    "/supply/{supply_post_id}",
    response_model=list[MatchResponse]
)
def find_matching_buyers(
    supply_post_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    # Get the farmer's supply post
    supply = db.query(SupplyDemandPost).filter(
        SupplyDemandPost.id == supply_post_id,
        SupplyDemandPost.post_type == "supply"
    ).first()

    if not supply:
        raise HTTPException(
            status_code=404,
            detail="Supply post not found"
        )

    # Only the owner of the supply post can search for buyers
    if supply.user_id != current_user.id:
        raise HTTPException(
            status_code=403,
            detail="You can only find buyers for your own supply post"
        )

    # Get all buyer demand posts
    demands = (
        db.query(SupplyDemandPost)
        .join(User, SupplyDemandPost.user_id == User.id)
        .filter(
            SupplyDemandPost.post_type == "demand",
            User.role == "buyer"
        )
        .all()
    )

    matches = []

    for demand in demands:
        buyer = db.query(User).filter(
            User.id == demand.user_id
        ).first()

        buyer_profile = db.query(BuyerProfile).filter(
            BuyerProfile.user_id == buyer.id
        ).first()

        if not buyer_profile:
            continue

        score = calculate_match_score(
            supply=supply,
            demand=demand,
            buyer=buyer
        )

        if score > 0:
            matches.append(
                MatchResponse(
                    supply_post_id=supply.id,
                    buyer_id=buyer.id,
                    buyer_name=buyer.name,
                    business_name=buyer_profile.business_name,
                    match_score=score
                )
            )

    # Highest match score first
    matches.sort(
        key=lambda match: match.match_score,
        reverse=True
    )

    return matches