# routes/categories.py
from fastapi import APIRouter, Depends, HTTPException,Form,File,UploadFile
from sqlalchemy.orm import Session
from database import get_db
from models.category import Category
from schemas.category import CategoryOut, CategoryCreate, CategoryUpdate
from typing import List
import cloudinary.uploader

router = APIRouter()

# ✅ Create category
@router.post("/categories", response_model=CategoryOut)
def create_category(
    name: str = Form(...),
    slug: str = Form(...),
    image: UploadFile = File(None),
    db: Session = Depends(get_db)
):
    existing = db.query(Category).filter(Category.slug == slug).first()
    if existing:
        raise HTTPException(status_code=400, detail="Slug already exists")

    image_url = None

    if image:
        upload_result = cloudinary.uploader.upload(
            image.file,
            folder="categories"
        )
        image_url = upload_result["secure_url"]

    new_category = Category(
        name=name,
        slug=slug,
        image_url=image_url
    )

    db.add(new_category)
    db.commit()
    db.refresh(new_category)
    return new_category

# ✅ Get all categories
@router.get("/categories", response_model=List[CategoryOut])
def get_categories(db: Session = Depends(get_db)):
    return db.query(Category).all()

# ✅ Get single category
@router.get("/categories/{id}", response_model=CategoryOut)
def get_category(id: int, db: Session = Depends(get_db)):
    category = db.query(Category).get(id)
    if not category:
        raise HTTPException(status_code=404, detail="Category not found")
    return category

# ✅ Update category
@router.patch("/categories/{id}", response_model=CategoryOut)
def update_category(
    id: int,
    name: str = Form(None),
    slug: str = Form(None),
    image: UploadFile = File(None),
    db: Session = Depends(get_db)
):
    category = db.query(Category).get(id)
    if not category:
        raise HTTPException(status_code=404, detail="Category not found")

    if name:
        category.name = name
    if slug:
        category.slug = slug
    if image:
        result = cloudinary.uploader.upload(
            image.file,
            folder="categories"
        )
        category.image_url = result["secure_url"]

    db.commit()
    db.refresh(category)
    return category

# ✅ Delete category
@router.delete("/categories/{id}")
def delete_category(id: int, db: Session = Depends(get_db)):
    category = db.query(Category).get(id)
    if not category:
        raise HTTPException(status_code=404, detail="Category not found")
    
    db.delete(category)
    db.commit()
    return {"message": "Category deleted successfully"}