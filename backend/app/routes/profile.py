# routers/profile.py
from fastapi import APIRouter, Depends, HTTPException, UploadFile, File
from sqlalchemy.orm import Session
from database import get_db
from models.user import User
from models.address import Address
from app.utils.auth_utils import get_current_user
import cloudinary
import cloudinary.uploader
import os
from dotenv import load_dotenv

load_dotenv()

cloudinary.config(
    cloud_name=os.getenv("CLOUDINARY_CLOUD_NAME"),
    api_key=os.getenv("CLOUDINARY_API_KEY"),
    api_secret=os.getenv("CLOUDINARY_API_SECRET")
)

router = APIRouter(prefix="/profile", tags=["Profile"])

# ---------------------------
# 1️⃣ Get current user + addresses
# ---------------------------
@router.get("/")
def get_profile(db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    user_addresses = db.query(Address).filter(Address.user_id == current_user.id).all()
    return {
        "id": current_user.id,
        "name": current_user.name,
        "email": current_user.email,
        "is_admin": current_user.is_admin,
        "is_verified": current_user.is_verified,
        "profile_image": current_user.profile_image,
        "addresses": [
            {
                "id": addr.id,
                "name": addr.name,
                "phone": addr.phone,
                "address": addr.address,
                "city": addr.city,
                "state": addr.state,
                "pincode": addr.pincode,
                "is_default": addr.is_default
            } for addr in user_addresses
        ]
    }

# ---------------------------
# 2️⃣ Update user info (name/email)
# ---------------------------
from pydantic import BaseModel, EmailStr
from typing import Optional

class UserUpdateSchema(BaseModel):
    name: Optional[str]
    email: Optional[EmailStr]

from app.utils.email_utils import send_verification_email
from datetime import datetime, timedelta
import secrets

@router.patch("/")
def update_profile(update: UserUpdateSchema, db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):

    # ✅ Update name if provided
    if update.name:
        current_user.name = update.name

    # ✅ Update email if changed
    if update.email and update.email != current_user.email:
        # Check if email already exists
        existing = db.query(User).filter(User.email == update.email, User.id != current_user.id).first()
        if existing:
            raise HTTPException(status_code=400, detail="Email already in use")
        
        # Update email and mark as unverified
        current_user.email = update.email
        current_user.is_verified = False

        # Generate verification token and expiry
        token = secrets.token_urlsafe(32)
        current_user.verification_token = token
        current_user.token_expiry = datetime.utcnow() + timedelta(hours=1)

        # Commit email update before sending verification
        db.commit()
        db.refresh(current_user)

        # Create verification link and send email
        verify_link = f"http://localhost:3000/verify-email?token={token}"
        send_verification_email(to_email=current_user.email, verify_link=verify_link)

    else:
        db.commit()
        db.refresh(current_user)

    return {"status": "success", "message": "Profile updated successfully"}

# ---------------------------
# 3️⃣ Upload profile image
# ---------------------------
@router.patch("/upload-image")
async def upload_profile_image(
    file: UploadFile = File(...),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    try:
        result = cloudinary.uploader.upload(
            file.file,
            folder="user_profiles",
            public_id=f"user_{current_user.id}",
            overwrite=True
        )
        current_user.profile_image = result["secure_url"]
        db.commit()
        db.refresh(current_user)
        return {"status": "success", "profile_image": current_user.profile_image}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

# ---------------------------
# 4️⃣ Delete user (optional)
# ---------------------------
@router.delete("/")
def delete_profile(db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    db.delete(current_user)
    db.commit()
    return {"status": "success", "message": "User deleted successfully"}