from fastapi import APIRouter, HTTPException, Depends
from sqlalchemy.orm import Session
from models.user import User
from schemas.user import UserCreate, UserUpdate, UserOut
from database import get_db
from passlib.context import CryptContext
from typing import List
from app.utils.auth_utils import get_current_user  # ✅ Required for auth-protected routes

router = APIRouter()
pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")

# ✅ Signup – No Auth Required
@router.post("/users", response_model=UserOut)
def create_user(user_create: UserCreate, db: Session = Depends(get_db)):
    hashed_password = pwd_context.hash(user_create.password)
    new_user = User(
        name=user_create.name,
        email=user_create.email,
        password_hash=hashed_password,
    )
    try:
        db.add(new_user)
        db.commit()
        db.refresh(new_user)
    except Exception as e:
        raise HTTPException(status_code=500, detail="Something went wrong during signup")
    return new_user

# ❌ Public – Only for Admin Use in Real World (Optional Auth Later)
@router.get("/users", response_model=List[UserOut])
def get_all_users(db: Session = Depends(get_db)):
    return db.query(User).all()

# ✅ Read specific user – Require login, and must match current user ID
@router.get("/users/{user_id}", response_model=UserOut)
def get_user(user_id: int, db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    if current_user.id != user_id:
        raise HTTPException(status_code=403, detail="Not authorized to view this user")
    user = db.query(User).filter(User.id == user_id).first()
    if not user:
        raise HTTPException(status_code=404, detail="User not found")
    return user

# ✅ Full update by logged-in user only
@router.put("/users/{user_id}", response_model=UserOut)
def update_user(user_id: int, user_update: UserUpdate, db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    if current_user.id != user_id:
        raise HTTPException(status_code=403, detail="Not authorized to update this user")

    db_user = db.query(User).filter(User.id == user_id).first()
    if not db_user:
        raise HTTPException(status_code=404, detail="User not found")

    if user_update.name:
        db_user.name = user_update.name
    if user_update.email:
        db_user.email = user_update.email


    db.commit()
    db.refresh(db_user)
    return db_user

# ✅ Delete – Only logged-in user can delete themselves
@router.delete("/admin/users/{user_id}")
def delete_user(
    user_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    # ✅ Sirf Admin ya khud user delete kar sakta hai
    if not current_user.is_admin and current_user.id != user_id:
        raise HTTPException(status_code=403, detail="Not authorized to delete this user")

    db_user = db.query(User).filter(User.id == user_id).first()
    if not db_user:
        raise HTTPException(status_code=404, detail="User not found")

    db.delete(db_user)
    db.commit()
    return {"message": f"User with ID {user_id} deleted successfully"}

# ✅ PATCH for partial update of current user's profile
@router.patch("/user/update", response_model=UserOut)
def update_user_partial(data: UserUpdate, db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    user = db.query(User).filter(User.id == current_user.id).first()

    if not user:
        raise HTTPException(status_code=404, detail="User not found")

    if data.name is not None:
        user.name = data.name
    if data.email is not None:
        user.email = data.email

    db.commit()
    db.refresh(user)
    return user