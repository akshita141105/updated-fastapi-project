from pydantic import BaseModel
from typing import Optional

class AddressCreate(BaseModel):
    name: str
    phone: str
    address: str
    city: str
    state: str
    pincode: str
    is_default: Optional[bool] = False

class AddressOut(BaseModel):
    id: int
    name: str
    phone: str
    address: str
    city: str
    state: str
    pincode: str
    is_default: Optional[bool] = False

    class Config:
        orm_mode = True



class AddressUpdate(BaseModel):
    name: Optional[str]
    phone: Optional[str]
    address: Optional[str]
    city: Optional[str]
    state: Optional[str]
    pincode: Optional[str]
    is_default: Optional[bool]

    class Config:
        orm_mode = True
