from pydantic import BaseModel,field_validator
from typing import Optional

class CartItemCreate(BaseModel):
    product_id: int
    quantity: int
    size: Optional[str]
    color: Optional[str]
    product_image: Optional[str]

class CartItemUpdate(BaseModel):
    quantity: Optional[int]=None
    size: Optional[str]=None
    color: Optional[str]=None
   
    @field_validator('quantity')
    def quatity_must_be_positive(cls,v):
        if v is not None and v <= 0:
            raise ValueError("Quantity must be greater than zero")
        return v

class CartItemResponse(BaseModel):
    id: int
    product_id: int
    product_name: str
    product_image: Optional[str]
    price: float
    quantity: int
    size: Optional[str]
    color: Optional[str]

    class Config:
        orm_mode = True