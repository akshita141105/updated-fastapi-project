from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from typing import List
from database import get_db
from models.address import Address
from schemas.address import AddressCreate, AddressUpdate, AddressOut
from app.utils.auth_utils import get_current_user

router = APIRouter(tags=["Addresses"])

# ✅ Create address
@router.post("/address", response_model=AddressOut)
def create_address(address: AddressCreate, db: Session = Depends(get_db), current_user: dict = Depends(get_current_user)):

    print("Current User : ",current_user)
    # if new address is_default = True, reset others
    if address.is_default:
        db.query(Address).filter(Address.user_id == current_user.id).update({"is_default": False})

    new_address = Address(**address.model_dump(), user_id=current_user.id)
    db.add(new_address)
    db.commit()
    db.refresh(new_address)
    return new_address

# ✅ Get all addresses of user
@router.get("/address", response_model=List[AddressOut])
def get_addresses(db: Session = Depends(get_db), current_user: dict = Depends(get_current_user)):
    return db.query(Address).filter(Address.user_id == current_user.id).all()

# ✅ Get single address
@router.get("/address/{address_id}", response_model=AddressOut)
def get_address(address_id: int, db: Session = Depends(get_db), current_user: dict = Depends(get_current_user)):
    address = db.query(Address).filter(Address.id == address_id, Address.user_id == current_user.id).first()
    if not address:
        raise HTTPException(status_code=404, detail="Address not found")
    return address

# ✅ Update (PUT)
@router.put("/address/{address_id}", response_model=AddressOut)
def update_address(address_id: int, update_data: AddressUpdate, db: Session = Depends(get_db), current_user: dict = Depends(get_current_user)):
    address = db.query(Address).filter(Address.id == address_id, Address.user_id == current_user.id).first()
    if not address:
        raise HTTPException(status_code=404, detail="Address not found")

    if update_data.is_default:
        db.query(Address).filter(Address.user_id == current_user.id).update({"is_default": False})

    for key, value in update_data.model_dump().items():
        setattr(address, key, value)

    db.commit()
    db.refresh(address)
    return address

# ✅ Partial Update (PATCH)
@router.patch("/address/{address_id}", response_model=AddressOut)
def patch_address(address_id: int, patch_data: AddressUpdate, db: Session = Depends(get_db), current_user: dict = Depends(get_current_user)):
    address = db.query(Address).filter(Address.id == address_id, Address.user_id == current_user.id).first()
    if not address:
        raise HTTPException(status_code=404, detail="Address not found")

    update_dict = patch_data.dict(exclude_unset=True)

    if "is_default" in update_dict and update_dict["is_default"]:
        db.query(Address).filter(Address.user_id == current_user.id).update({"is_default": False})

    for key, value in update_dict.items():
        setattr(address, key, value)

    db.commit()
    db.refresh(address)
    return address

# ✅ Delete address
@router.delete("/address/{address_id}")
def delete_address(address_id: int, db: Session = Depends(get_db), current_user: dict = Depends(get_current_user)):
    address = db.query(Address).filter(Address.id == address_id, Address.user_id == current_user.id).first()
    if not address:
        raise HTTPException(status_code=404, detail="Address not found")

    db.delete(address)
    db.commit()
    return {"detail": "Address deleted successfully"}