# from fastapi import APIRouter, Depends, HTTPException,UploadFile,File
# from sqlalchemy.orm import Session
# from database import get_db
# from models.product import Product, ProductColor, ProductImage, ProductSize
from models.subcategory import SubCategory
# from schemas.product import ProductOut, ProductCreate, ProductUpdate
# from typing import List
# import cloudinary
# import cloudinary.uploader
# from datetime import date,datetime

# router = APIRouter()







from fastapi import APIRouter, Depends, HTTPException, UploadFile, File, Form
from sqlalchemy.orm import Session
from typing import List
import json
import cloudinary.uploader

from database import get_db
from models.product import Product, ProductColor, ProductImage, ProductSize
from schemas.product import ProductCreate, ProductOut,ProductUpdate

router = APIRouter()
@router.post("/products", response_model=ProductOut)
def create_product(payload: ProductCreate, db: Session = Depends(get_db)):

    print("payload received : ",payload)

    product = Product(
        name=payload.name,
        description=payload.description,
        price=payload.price,
        highlights=payload.highlights,
        subcategory_id=payload.subcategory_id,
        is_new=payload.is_new,
        discount_percentage=payload.discount_percentage,
        offer_expiry=payload.offer_expiry
    )
    db.add(product)
    db.commit()
    db.refresh(product)

    for color_data in payload.colors:
        color = ProductColor(
            name=color_data.name,
            hex_code=color_data.hex_code,
            product_id=product.id
        )
        db.add(color)
        db.commit()
        db.refresh(color)

        for size in color_data.sizes:
            db.add(ProductSize(
                size=size.size,
                stock=size.stock,
                product_color_id=color.id
            ))

    db.commit()
    return product





# ✅ GET all products (for homepage / mix)
@router.get("/allproducts", response_model=List[ProductOut])
def get_all_products(db: Session = Depends(get_db)):
    products = db.query(Product).all()

    # Make sure colors, images, sizes are never None
    for p in products:
        if not p.colors:
            p.colors = []
        for c in p.colors:
            if not c.images:
                c.images = []
            if not c.sizes:
                c.sizes = []

    return products



# update product



@router.post("/products/{product_id}/update", response_model=ProductOut)
def update_product(
    product_id: int,
    payload: ProductUpdate,
    db: Session = Depends(get_db)
):
    product = db.query(Product).filter(Product.id == product_id).first()
    if not product:
        raise HTTPException(status_code=404, detail="Product not found")

    for field, value in payload.model_dump(exclude_unset=True).items():
        setattr(product, field, value)

    db.commit()
    db.refresh(product)
    return product



@router.patch("/products/{product_id}/set-new")
def mark_product_as_new(product_id: int, db: Session = Depends(get_db)):
    product = db.query(Product).filter(Product.id == product_id).first()
    if not product:
        raise HTTPException(status_code=404, detail="Product not found")

    product.is_new = True
    db.commit()
    db.refresh(product)

    return {"message": f"Product '{product.name}' is now marked as New Arrival", "product": product}


# create and update images

@router.post("/products/{product_id}/colors/{color_id}/images")
def upload_or_replace_images(
    product_id: int,
    color_id: int,
    images: List[UploadFile] = File(...),
    db: Session = Depends(get_db)
):
    print("Product iod : ",product_id)
    print("Color id : ",color_id)
    color = db.query(ProductColor).filter(
        ProductColor.id == color_id,
        ProductColor.product_id == product_id
    ).first()

    if not color:
        raise HTTPException(status_code=404, detail="Color not found")

    # 🔴 old images delete
    db.query(ProductImage).filter(
        ProductImage.product_color_id == color_id
    ).delete()

    urls = []

    for image in images:
        result = cloudinary.uploader.upload(
            image.file,
            folder=f"products/{product_id}/colors/{color_id}"
        )

        db.add(ProductImage(
            product_color_id=color_id,
            image_url=result["secure_url"]
        ))

        urls.append(result["secure_url"])

    db.commit()

    return {
        "message": "Images updated",
        "images": urls
    }


# @router.post("/products/{product_id}/colors/{color_id}/images")
# def upload_or_replace_color_images(
#     product_id: int,
#     color_id: int,
#     images: List[UploadFile] = File(...),
#     db: Session = Depends(get_db)
# ):
#     color = db.query(ProductColor).filter(
#         ProductColor.id == color_id,
#         ProductColor.product_id == product_id
#     ).first()

#     if not color:
#         raise HTTPException(status_code=404, detail="Color not found")

#     # 🔴 old images delete (replace behaviour)
#     db.query(ProductImage).filter(
#         ProductImage.product_color_id == color_id
#     ).delete()

#     urls = []

#     for image in images:
#         result = cloudinary.uploader.upload(
#             image.file,
#             folder=f"products/{product_id}/colors/{color_id}"
#         )

#         img = ProductImage(
#             product_color_id=color_id,
#             image_url=result["secure_url"]
#         )
#         db.add(img)
#         urls.append(result["secure_url"])

#     db.commit()

#     return {
#         "message": "Images updated successfully",
#         "images": urls
#     }





# @router.patch("/products/{product_id}", response_model=ProductOut)
# def update_product(product_id: int, payload: ProductUpdate, db: Session = Depends(get_db)):
#     product = db.query(Product).filter(Product.id == product_id).first()
#     if not product:
#         raise HTTPException(status_code=404, detail="Product not found")

#     for field, value in payload.model_dump(exclude_unset=True).items():
#         setattr(product, field, value)

#     db.commit()
#     db.refresh(product)
#     return product




@router.delete("/products/images/{image_id}")
def delete_product_image(image_id: int, db: Session = Depends(get_db)):
    image = db.query(ProductImage).filter(ProductImage.id == image_id).first()

    if not image:
        raise HTTPException(status_code=404, detail="Image not found")

    db.delete(image)
    db.commit()

    return {"message": "Image deleted"}



# @router.post("/product/{product_id}/images")
# def upload_product_images(
#     product_id: int,
#     images: list[UploadFile] = File(...),
#     db: Session = Depends(get_db)
# ):
#     product = db.query(Product).filter(Product.id == product_id).first()
#     if not product:
#         raise HTTPException(status_code=404, detail="Product not found")

#     urls = []

#     for image in images:
#         result = cloudinary.uploader.upload(
#             image.file,
#             folder=f"products/{product_id}"
#         )

#         img = ProductImage(
#             image_url=result["secure_url"],
#             product_color_id=None  # agar color nahi chahiye
#         )
#         db.add(img)
#         urls.append(result["secure_url"])

#     db.commit()
#     return {
#         "message": "Images uploaded",
#         "images": urls
#     }

# # ✅ CREATE PRODUCT
# @router.post("/products", response_model=ProductOut)
# def create_product(payload: ProductCreate, db: Session = Depends(get_db)):
#     product = Product(
#         name=payload.name,
#         description=payload.description,
#         highlights=payload.highlights,
#         price=payload.price,
#         subcategory_id=payload.subcategory_id,
#         is_new=payload.is_new,
#         discount_percentage=payload.discount_percentage,
#         offer_expiry=payload.offer_expiry
#     )
#     db.add(product)
#     db.commit()
#     db.refresh(product)

#     for color_data in payload.colors:
#         color = ProductColor(
#             name=color_data.name,
#             hex_code=color_data.hex_code,
#             product_id=product.id
#         )
#         db.add(color)
#         db.commit()
#         db.refresh(color)

#         for size in color_data.sizes:
#             db.add(ProductSize(
#                 size=size.size,
#                 stock=size.stock,
#                 product_color_id=color.id
#             ))

#         for img in color_data.images:
#             db.add(ProductImage(
#                 image_url=img.image_url,
#                 product_color_id=color.id
#             ))

#     db.commit()
#     return product




@router.get("/products/new", response_model=List[ProductOut])
def get_new_products(db: Session = Depends(get_db)):
    products = db.query(Product).filter(Product.is_new == True).all()

    # Make sure colors, images, sizes are never None
    for p in products:
        if not p.colors:
            p.colors = []
        for c in p.colors:
            if not c.images:
                c.images = []
            if not c.sizes:
                c.sizes = []
        # Ensure offer_expiry is date or None
        if isinstance(p.offer_expiry, str):
            try:
                p.offer_expiry = datetime.strptime(p.offer_expiry, "%Y-%m-%d").date()
            except:
                p.offer_expiry = None

    return products


@router.get("/products/offers", response_model=List[ProductOut])
def get_active_offers(db: Session = Depends(get_db)):
    today = date.today()

    # Query products with discount and not expired
    products = db.query(Product).filter(
        Product.discount_percentage != None,
        Product.offer_expiry >= today
    ).all()


    return products


# ✅ READ - GET BY ID
@router.get("/products/{product_id}", response_model=ProductOut)
def get_product_by_id(product_id: int, db: Session = Depends(get_db)):
    product = db.query(Product).filter(Product.id == product_id).first()
    if not product:
        raise HTTPException(status_code=404, detail="Product not found")
    return product


# ✅ READ - GET BY SUBCATEGORY
@router.get("/products/by-subcategory/{slug}", response_model=List[ProductOut])
def get_products_by_subcategory(slug: str, db: Session = Depends(get_db)):
    subcat = db.query(SubCategory).filter(SubCategory.slug == slug).first()
    if not subcat:
        raise HTTPException(status_code=404, detail="Subcategory not found")

    return db.query(Product).filter(Product.subcategory_id == subcat.id).all()


# ✅ UPDATE PRODUCT
@router.put("/products/{product_id}", response_model=ProductOut)
def update_product(product_id: int, payload: ProductCreate, db: Session = Depends(get_db)):
    product = db.query(Product).filter(Product.id == product_id).first()
    if not product:
        raise HTTPException(status_code=404, detail="Product not found")

    product.name = payload.name
    product.description = payload.description
    product.price = payload.price
    product.highlights = payload.highlights
    product.subcategory_id = payload.subcategory_id
    is_new=payload.is_new
    discount_percentage=payload.discount_percentage
    offer_expiry=payload.offer_expiry
    db.commit()

    # Optional: delete and recreate colors if necessary
    return product


# ✅ DELETE PRODUCT
@router.delete("/products/{product_id}")
def delete_product(product_id: int, db: Session = Depends(get_db)):
    product = db.query(Product).filter(Product.id == product_id).first()
    if not product:
        raise HTTPException(status_code=404, detail="Product not found")

    db.delete(product)
    db.commit()
    return {"message": "Product deleted successfully"}



# @router.patch("/products/{product_id}", response_model=ProductOut)
# def update_product(product_id: int, payload: ProductUpdate, db: Session = Depends(get_db)):
#     product = db.query(Product).filter(Product.id == product_id).first()
#     if not product:
#         raise HTTPException(status_code=404, detail="Product not found")

#     update_data = payload.model_dump(exclude_unset=True, exclude={"colors"})

#     for field, value in update_data.items():
#         setattr(product, field, value)

#     # ✅ Update images under each color
#     if payload.colors:
#         for color_data in payload.colors:
#             color = db.query(ProductColor).filter(
#                 ProductColor.id == color_data.color_id,
#                 ProductColor.product_id == product_id
#             ).first()

#             if not color:
#                 raise HTTPException(status_code=404, detail=f"Color ID {color_data.color_id} not found for this product")

#             # ❌ Remove old images
#             db.query(ProductImage).filter(ProductImage.product_color_id == color.id).delete()

#             # ✅ Add new ones
#             for img in color_data.images:
#                 db.add(ProductImage(image_url=img.image_url, product_color_id=color.id))

#     db.commit()
#     db.refresh(product)
#     return product



@router.get("/products/by-subcategory/{slug}", response_model=List[ProductOut])
def get_products_by_subcategory(slug: str, db: Session = Depends(get_db)):
    subcat = db.query(SubCategory).filter(SubCategory.slug == slug).first()
    if not subcat:
        raise HTTPException(status_code=404, detail="Subcategory not found")

    return db.query(Product).filter(Product.subcategory_id == subcat.id).all()

