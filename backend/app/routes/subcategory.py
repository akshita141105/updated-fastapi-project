# routes/subcategory.py

from fastapi import APIRouter, Depends, HTTPException,Form,File,UploadFile
from sqlalchemy.orm import Session
from database import get_db
from models.subcategory import SubCategory
from models.category import Category
from schemas.subcategory import SubCategoryOut, SubCategoryCreate, SubCategoryUpdate
from typing import List
import cloudinary.uploader

router = APIRouter()

@router.get("/subcategories", response_model=List[SubCategoryOut])
def get_all_subcategories(db: Session = Depends(get_db)):
    subs = db.query(SubCategory).all()
    response = []

    for sub in subs:
        if not sub.category_id:
            continue  # skip invalid entries
        category = db.query(Category).filter(Category.id == sub.category_id).first()
        response.append(
            SubCategoryOut(
                id=sub.id,
                name=sub.name,
                slug=sub.slug,
                category_id=sub.category_id,
                category_slug=category.slug if category else "",
                image_url=sub.image_url
            )
        )
    return response

@router.get("/subcategories/by-category/{category_slug}", response_model=List[SubCategoryOut])
def get_subcategories_by_category_slug(category_slug: str, db: Session = Depends(get_db)):
    category = db.query(Category).filter(Category.slug == category_slug).first()
    if not category:
        raise HTTPException(status_code=404, detail="Category not found")
    return db.query(SubCategory).filter(SubCategory.category_id == category.id).all()

# ✅ Create Subcategory
@router.post("/subcategories", response_model=SubCategoryOut)
def create_subcategory(
    name: str = Form(...),
    slug: str = Form(...),
    category_id: int = Form(...),
    image: UploadFile = File(None),
    db: Session = Depends(get_db)
):
    image_url = None

    if image:
        result = cloudinary.uploader.upload(
            image.file,
            folder="subcategories"
        )
        image_url = result["secure_url"]

    new_sub = SubCategory(
        name=name,
        slug=slug,
        category_id=category_id,
        image_url=image_url
    )

    db.add(new_sub)
    db.commit()
    db.refresh(new_sub)
    return new_sub

# ✅ Update Subcategory via slug
@router.patch("/subcategories/{sub_id}", response_model=SubCategoryOut)
def update_subcategory(
    sub_id: int,
    name: str = Form(None),
    slug: str = Form(None),
    category_slug: str = Form(None),  # <-- slug ke through update
    image: UploadFile = File(None),
    db: Session = Depends(get_db)
):
    sub = db.query(SubCategory).filter(SubCategory.id == sub_id).first()
    if not sub:
        raise HTTPException(status_code=404, detail="Subcategory not found")

    # Update name and slug
    if name:
        sub.name = name
    if slug:
        sub.slug = slug

    # Update category via slug
    if category_slug:
        category = db.query(Category).filter(Category.slug == category_slug).first()
        if not category:
            raise HTTPException(status_code=404, detail="Category not found")
        sub.category_id = category.id  # automatically assign category id

    # Update image if uploaded
    if image:
        result = cloudinary.uploader.upload(
            image.file,
            folder="subcategories"
        )
        sub.image_url = result["secure_url"]

    db.commit()
    db.refresh(sub)
    return sub

# ✅ Delete Subcategory
@router.delete("/subcategories/{sub_id}")
def delete_subcategory(sub_id: int, db: Session = Depends(get_db)):
    sub = db.query(SubCategory).filter(SubCategory.id == sub_id).first()
    if not sub:
        raise HTTPException(status_code=404, detail="Subcategory not found")

    db.delete(sub)
    db.commit()
    return {"message": "Subcategory deleted successfully"}