import bcrypt
from app.models.buyer import BuyerProfile
from app.models.crop import CropRecord
from app.models.post import SupplyDemandPost
from app.models.market_price import MarketPrice

from app.routers.farmers import router as farmers_router
from app.routers.buyers import router as buyers_router
from app.routers.crops import router as crops_router
from app.routers.posts import router as posts_router
from app.routers.market import router as market_router
from app.routers.matching import router as matching_router
from fastapi import Depends, HTTPException, FastAPI
from fastapi import Depends, HTTPException, FastAPI
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy.orm import Session

from app.core.database import get_db, Base, engine
from app.models.user import User
from app.models.farmer import FarmerProfile
from app.schemas.user import UserCreate
from app.routers.auth import router as auth_router
from app.routers.decision import router as decision_router
from app.routers.intelligence import router as intelligence_router
from passlib.context import CryptContext

Base.metadata.create_all(bind=engine)

app = FastAPI(
    title="LinkHarvest",
    description="Agricultural Market Linkage Platform",
    version="1.0.0"
)
app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:5173",
        "http://127.0.0.1:5173",
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)
app.include_router(auth_router)
app.include_router(farmers_router)
app.include_router(buyers_router)
app.include_router(crops_router)
app.include_router(posts_router)
app.include_router(market_router)
app.include_router(decision_router)
app.include_router(intelligence_router)
app.include_router(matching_router)

# Password hashing
pwd_context = CryptContext(
    schemes=["bcrypt"],
    deprecated="auto"
)

@app.get("/")
def root():
    return {
        "message": "Welcome to LinkHarvest",
        "status": "running"
    }


@app.get("/health")
def health_check():
    return {
        "status": "healthy"
    }


@app.post("/users/register")
def register_user(
        user_data: UserCreate,
        db: Session = Depends(get_db)
):
    # Check whether email already exists
    existing_user = db.query(User).filter(
        User.email == user_data.email
    ).first()

    if existing_user:
        raise HTTPException(
            status_code=400,
            detail="Email already registered"
        )

    hashed_password = bcrypt.hashpw(
    user_data.password.encode("utf-8"),
    bcrypt.gensalt()
).decode("utf-8")

    new_user = User(
        name=user_data.name,
        email=user_data.email,
        password_hash=hashed_password,
        role=user_data.role,
        verification_status="pending"
    )

    db.add(new_user)
    db.commit()
    db.refresh(new_user)

    return {
        "message": "User registered successfully",
        "user_id": new_user.id,
        "name": new_user.name,
        "email": new_user.email,
        "role": new_user.role,
        "verification_status": new_user.verification_status
    }