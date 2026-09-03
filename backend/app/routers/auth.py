from google.oauth2 import id_token
from google.auth.transport import requests
import secrets
from app.core.security import hash_password
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.core.security import verify_password, create_access_token, hash_password
from app.models.user import User
from app.schemas.auth import LoginRequest, GoogleLoginRequest
GOOGLE_CLIENT_ID = "864268064015-hjane0e658plik39e9c02f67955usaso.apps.googleusercontent.com"

router = APIRouter(
    prefix="/users",
    tags=["Authentication"]
)


@router.post("/login")
def login_user(
    login_data: LoginRequest,
    db: Session = Depends(get_db)
):
    # Find user by email
    user = db.query(User).filter(
        User.email == login_data.email
    ).first()

    # Check whether user exists
    if not user:
        raise HTTPException(
            status_code=401,
            detail="Invalid email or password"
        )

    # Check password
    if not verify_password(
        login_data.password,
        user.password_hash
    ):
        raise HTTPException(
            status_code=401,
            detail="Invalid email or password"
        )

    # Create JWT access token
    access_token = create_access_token({
        "sub": str(user.id),
        "role": user.role
    })

    return {
        "message": "Login successful",
        "access_token": access_token,
        "token_type": "bearer",
        "user_id": user.id,
        "name": user.name,
        "email": user.email,
        "role": user.role,
        "verification_status": user.verification_status
    }
from app.core.auth import get_current_user
@router.get("/me")
def get_my_profile(
    current_user: User = Depends(get_current_user)
):
    return {
        "user_id": current_user.id,
        "name": current_user.name,
        "email": current_user.email,
        "role": current_user.role,
        "verification_status": current_user.verification_status
    }
@router.post("/google")
def google_login(
        google_data: GoogleLoginRequest,
        db: Session = Depends(get_db)
):
    try:
        # Verify the Google ID token
        google_user = id_token.verify_oauth2_token(
            google_data.credential,
            requests.Request(),
            GOOGLE_CLIENT_ID
        )

        email = google_user.get("email")
        name = google_user.get("name")

        if not email:
            raise HTTPException(
                status_code=400,
                detail="Google account email not available"
            )

        # Find existing LinkHarvest user
        user = db.query(User).filter(
            User.email == email
        ).first()

        # Existing user
        if user:
            access_token = create_access_token({
                "sub": str(user.id),
                "role": user.role
            })

            return {
                "message": "Google login successful",
                "access_token": access_token,
                "token_type": "bearer",
                "user_id": user.id,
                "name": user.name,
                "email": user.email,
                "role": user.role,
                "verification_status": user.verification_status
            }

        # New Google user
        # Temporary random password hash because the database
        # currently requires password_hash
        random_password = secrets.token_urlsafe(32)
        password_hash = hash_password(random_password)

        new_user = User(
            name=name or email.split("@")[0],
            email=email,
            password_hash=password_hash,
            role="farmer",
            verification_status="pending"
        )

        db.add(new_user)
        db.commit()
        db.refresh(new_user)

        access_token = create_access_token({
            "sub": str(new_user.id),
            "role": new_user.role
        })

        return {
            "message": "Google account registered successfully",
            "access_token": access_token,
            "token_type": "bearer",
            "user_id": new_user.id,
            "name": new_user.name,
            "email": new_user.email,
            "role": new_user.role,
            "verification_status": new_user.verification_status
        }

    except ValueError:
        raise HTTPException(
            status_code=401,
            detail="Invalid Google credential"
        )