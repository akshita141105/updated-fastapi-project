from fastapi import APIRouter, Depends, HTTPException, status, Response, Request
from fastapi.security import OAuth2PasswordBearer, OAuth2PasswordRequestForm
from sqlalchemy.orm import Session
from schemas.user import UserCreate, Token, UserOut
from database import get_db
import secrets
import datetime
from app.utils.email_utils import send_verification_email
from models.user import User
from app.utils.auth_utils import hash_password, verify_password, create_token, get_current_user,get_current_admin
from app.utils.email_validator import is_blacklisted_email,is_mx_record_valid,is_valid_email_format 

router = APIRouter(tags=["Auth"])

oauth2_scheme = OAuth2PasswordBearer(tokenUrl="/auth/login")


@router.post("/signup", response_model=UserOut)
def signup(user: UserCreate, db: Session = Depends(get_db), response: Response = None):
    
    # 1️⃣ Email regex & blacklist validation
    if not is_valid_email_format(user.email):
        raise HTTPException(status_code=400, detail="Invalid email format")
    
    if is_blacklisted_email(user.email):
        raise HTTPException(status_code=400, detail="Email domain not allowed")
    
    # 2️⃣ MX record check (optional, can be async)
    if not is_mx_record_valid(user.email):
        raise HTTPException(status_code=400, detail="Email domain cannot receive emails")

    # 3️⃣ Existing user check
    existing_user = db.query(User).filter(User.email == user.email).first()
    if existing_user:
        raise HTTPException(status_code=400, detail="Email already exists")

    # 4️⃣ Continue with hashing & saving user
    hashed_pw = hash_password(user.password)
    new_user = User(
        name=user.name,
        email=user.email,
        password_hash=hashed_pw
    )
    db.add(new_user)
    db.commit()
    db.refresh(new_user)

    token = secrets.token_urlsafe(32)
    new_user.verification_token = token
    new_user.token_expiry = datetime.datetime.utcnow() + datetime.timedelta(hours=1)
    new_user.is_verified = False
    db.commit()

    verify_link = f"http://localhost:3000/verify-email?token={token}"
    send_verification_email(new_user.email,verify_link)


    return new_user
#Logout...

@router.post("/logout")
def logout(response: Response):
    response.delete_cookie("access_token")
    return{"message": "Logged out successfully"}

# ✅ Login with cookie
@router.post("/login", response_model=Token)
def login(
    response: Response,
    form_data: OAuth2PasswordRequestForm = Depends(),
    db: Session = Depends(get_db)
):
    print("Login Attempt:",form_data.username)
    user = db.query(User).filter(User.email == form_data.username).first()
    print("User not found")
    if not user:
        print("No user with that email")
        raise HTTPException(status_code=401, detail="Invalid credentials")
    if not verify_password(form_data.password, user.password_hash):
        print("Incorrect password")
        raise HTTPException(status_code=401, detail="Invalid credentials")

    if not user.is_verified:
        raise HTTPException(
            status_code = 403,
            detail="Please verify your email first"
        )

    access_token = create_token({"sub": str(user.id), "is_admin":user.is_admin})

    response.set_cookie(
        key="access_token",
        value=access_token,
        httponly=True,
        samesite="Lax",
        secure=False  # True if using HTTPS
    )
    print("Login successful for user_id : ", user.id)
    return {"access_token": access_token, "token_type": "bearer"}


# Normal user route
@router.get("/me")
def get_profile(current_user=Depends(get_current_user)):
    return {"id": current_user.id, "email": current_user.email, "is_admin": current_user.is_admin}

# Admin only route
@router.get("/admin/dashboard")
def admin_dashboard(current_admin=Depends(get_current_admin)):
    return {"message": f"Welcome Admin {current_admin.name}"}


#Verifying email
@router.get("/verify-email")
def verify_email(token:str,db: Session = Depends(get_db),response: Response = None) :
    user = db.query(User).filter(
        User.verification_token == token,
        User.token_expiry > datetime.datetime.utcnow()
    ).first()
     
      

    if not user:
        raise HTTPException(
            status_code = 400,
            detail="Invalid or expired token"
        )

    user.is_verified = True
    user.verification_token = None
    user.token_expiry = None
    db.commit()

    # ✅ AUTO LOGIN AFTER VERIFICATION
    access_token = create_token({"sub": str(user.id), "is_admin": user.is_admin})

    response.set_cookie(
        key="access_token",
        value=access_token,
        httponly=True,
        samesite="Lax",
        secure=False
    )

    return {"message": "Email verified successfully. You are now logged in."}

