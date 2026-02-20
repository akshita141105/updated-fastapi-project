from sqlalchemy.orm import Session
from database import get_db
from models.user import User
from app.utils.auth_utils import hash_password

# Database session
db: Session = next(get_db())

# Admin details
admin_email = "akshitapandey1411@gmail.com"
admin_password = "akshita1234"

# Check if admin already exists
existing_admin = db.query(User).filter(User.email == admin_email).first()

if existing_admin:
    print("Admin already exists")
else:
    admin_user = User(
        name="Super Admin",
        email=admin_email,
        password_hash=hash_password(admin_password),
        is_admin=True
    )
    db.add(admin_user)
    db.commit()
    db.refresh(admin_user)
    print(f"Admin created: {admin_user.email}")