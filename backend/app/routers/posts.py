from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.core.auth import get_current_user
from app.models.post import SupplyDemandPost
from app.models.user import User
from app.schemas.post import PostCreate, PostResponse


router = APIRouter(
    prefix="/posts",
    tags=["Supply & Demand"]
)


@router.post(
    "",
    response_model=PostResponse
)
def create_post(
    post_data: PostCreate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    post = SupplyDemandPost(
        user_id=current_user.id,
        **post_data.model_dump()
    )

    db.add(post)
    db.commit()
    db.refresh(post)

    return post


@router.get(
    "",
    response_model=list[PostResponse]
)
def get_posts(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    return db.query(SupplyDemandPost).all()