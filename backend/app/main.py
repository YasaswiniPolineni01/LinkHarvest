from fastapi import Depends, HTTPException, FastAPI
from sqlalchemy.orm import Session
from passlib.context import CryptContext

from app.core.database import get_db, Base, engine
from app.models.user import User
from app.schemas.user import UserCreate
from app.routers.auth import router as auth_router


Base.metadata.create_all(bind=engine)

app = FastAPI(
    title="LinkHarvest",
    description="Agricultural Market Linkage Platform",
    version="1.0.0"
)
app.include_router(auth_router)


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

    # Hash the password before storing it
    hashed_password = pwd_context.hash(user_data.password)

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