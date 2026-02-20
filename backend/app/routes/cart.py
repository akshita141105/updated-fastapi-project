from fastapi import APIRouter, Depends, HTTPException,Request
from sqlalchemy.orm import Session
from database import get_db
from models.cart import CartItem
from models.product import Product
from schemas.cart import CartItemCreate, CartItemUpdate, CartItemResponse
from app.utils.auth_utils import get_current_user
from typing import List

router = APIRouter()

# ✅ Add to Cart
@router.post("/cart", response_model=CartItemResponse, tags=["Cart"])
def add_to_cart(item: CartItemCreate, db: Session = Depends(get_db), current_user=Depends(get_current_user)):
    product = db.query(Product).filter(Product.id == item.product_id).first()
    if not product:
        raise HTTPException(status_code=404, detail="Product not found")

    # ✅ Find the correct color object
    selected_color = next(
        (color for color in product.colors if color.name.lower() == (item.color or "").lower()), None
    )

    if not selected_color:
        raise HTTPException(status_code=400, detail="Selected color not available for this product")

    # ✅ Use first image from that selected color
    selected_image_url = (
        selected_color.images[0].image_url if selected_color.images else None
    )

    # ✅ Check if already in cart
    existing = db.query(CartItem).filter(
        CartItem.user_id == current_user.id,
        CartItem.product_id == item.product_id,
        CartItem.size == item.size,
        CartItem.color == item.color
    ).first()

    if existing:
        existing.quantity += item.quantity
        db.commit()
        db.refresh(existing)

        return CartItemResponse(
            id=existing.id,
            product_id=product.id,
            product_name=product.name,
            product_image=selected_image_url,
            price=float(product.price),
            quantity=existing.quantity,
            size=existing.size,
            color=existing.color
        )

    # ✅ Create new cart item
    cart_item = CartItem(
        user_id=current_user.id,
        product_id=product.id,
        product_name=product.name,
        product_image=selected_image_url,
        price=product.price,
        quantity=item.quantity,
        size=item.size,
        color=item.color
    )

    db.add(cart_item)
    db.commit()
    db.refresh(cart_item)

    return CartItemResponse(
        id=cart_item.id,
        product_id=product.id,
        product_name=product.name,
        product_image=selected_image_url,
        price=float(product.price),
        quantity=cart_item.quantity,
        size=cart_item.size,
        color=cart_item.color
    )
# ✅ Get Cart Items

@router.get("/cart", response_model=List[CartItemResponse], tags=["Cart"])
def get_cart_items(current_user = Depends(get_current_user), db: Session = Depends(get_db)):
    cart_items = db.query(CartItem).filter(CartItem.user_id == current_user.id).all()

    result = []
    for item in cart_items:
        result.append(CartItemResponse(
            id=item.id,
            product_id=item.product_id,
            product_name=item.product_name,
            product_image=item.product_image,  # ✅ Use image from DB
            price=item.price,
            quantity=item.quantity,
            size=item.size,
            color=item.color
        ))

    return result # ✅ Now this matches List[CartItemResponse]

# ✅ Update Cart Item
@router.patch("/cart/{item_id}", response_model=CartItemResponse,tags=["Cart"])
def update_cart_item(item_id: int, update: CartItemUpdate, db: Session = Depends(get_db), current_user=Depends(get_current_user)):
    item = db.query(CartItem).filter(CartItem.id == item_id, CartItem.user_id == current_user.id).first()
    print("Received Data : ",update.model_dump())
    print("Type of quantity : ",type(update.quantity))
    if not item:
        raise HTTPException(status_code=404, detail="Item not found")
    
    if update.quantity is not None:
        item.quantity = update.quantity
    if update.size is not None:
        item.size = update.size
    if update.color is not None:
        item.color = update.color

    db.commit()
    db.refresh(item)
    return item


# ✅ Clear Entire Cart
@router.delete("/cart/clear", tags=["Cart"])
def clear_cart(db: Session = Depends(get_db), current_user=Depends(get_current_user)):
    print("curreent user in clear cart : ",current_user)
    db.query(CartItem).filter(CartItem.user_id == current_user.id).delete()
    db.commit()
    return {"detail": "Cart cleared"}

# ✅ Delete Cart Item
@router.delete("/cart/{item_id}",tags=["Cart"])
def delete_cart_item(item_id: int, db: Session = Depends(get_db), current_user=Depends(get_current_user)):
    item = db.query(CartItem).filter(CartItem.id == item_id, CartItem.user_id == current_user.id).first()
    if not item:
        raise HTTPException(status_code=404, detail="Item not found")
    db.delete(item)
    db.commit()
    return {"detail": "Item deleted"}

