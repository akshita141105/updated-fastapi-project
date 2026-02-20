from pydantic import BaseModel,Field
from typing import List, Optional
from datetime import datetime
from .payment import PaymentOut
from .address import AddressOut

class OrderItemCreate(BaseModel):
    product_id: int
    quantity: int
    color: Optional[str]
    size: Optional[str]

class OrderCreate(BaseModel):
    address_id:int
    items: List[OrderItemCreate]

class OrderItemOut(OrderItemCreate):
    id: int
    name:str
    image:Optional[str]
    price:float
    quantity:int
    size:Optional[str]
    color:Optional[str]

    class Config:
        orm_mode = True

class OrderOut(BaseModel):
    id: int
    total_price: float
    address: AddressOut
    status: str
    expected_delivery:Optional[datetime]=None
    tracking_number:Optional[str]=None
    courier_name:Optional[str]=None
    created_at: datetime
    items: List[OrderItemOut]
    payments: List[PaymentOut]

    class Config:
        orm_mode = True


