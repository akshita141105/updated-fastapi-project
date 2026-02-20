from pydantic import BaseModel
from typing import Dict, Optional, List,Any
from datetime import date
from pydantic import BaseModel
from typing import Dict, Optional, List
from datetime import date




# class SizeBase(BaseModel):
#     size: str
#     stock: int



# class ImageOut(BaseModel):
#     image_url: str

#     class Config:
#         orm_mode = True





# class ColorCreate(BaseModel):
#     name: str
#     hex_code: str
#     sizes: List[SizeBase]



# class ProductCreate(BaseModel):
#     name: str
#     description: Optional[str]
#     price: float
#     subcategory_id: int
#     highlights: Optional[Dict[str, str]]

#     colors: List[ColorCreate]

#     is_new: Optional[bool] = False
#     discount_percentage: Optional[int] = None
#     offer_expiry: Optional[date] = None



# class ColorOut(BaseModel):
#     id: int
#     name: str
#     hex_code: str
#     sizes: List[SizeBase]
#     images: List[ImageOut]

#     class Config:
#         orm_mode = True



# class ProductOut(BaseModel):
#     id: int
#     name: str
#     description: Optional[str]
#     price: float
#     subcategory_id: int
#     highlights: Optional[Dict[str, str]]

#     is_new: bool
#     discount_percentage: Optional[int]
#     offer_expiry: Optional[date]

#     colors: List[ColorOut]

#     class Config:
#         orm_mode = True




# class ImageUploadResponse(BaseModel):
#     message: str
#     images: List[str]




# class ProductUpdate(BaseModel):
#     name: Optional[str] = None
#     description: Optional[str] = None
#     price: Optional[float] = None
#     highlights: Optional[Dict[str, str]] = None
#     is_new: Optional[bool] = None
#     discount_percentage: Optional[int] = None
#     offer_expiry: Optional[date] = None




class SizeBase(BaseModel):
    size: str
    stock: int


class ColorCreate(BaseModel):
    name: str
    hex_code: str
    sizes: List[SizeBase]


class ProductCreate(BaseModel):
    name: str
    description: Optional[str]
    price: float
    subcategory_id: int
    highlights: Optional[Dict[str, Any]]
    colors: List[ColorCreate]
    is_new: Optional[bool] = False
    discount_percentage: Optional[int] = None
    offer_expiry: Optional[date] = None


class ProductUpdate(BaseModel):
    name: Optional[str] = None
    description: Optional[str] = None
    price: Optional[float] = None
    highlights: Optional[Dict[str, str]] = None
    is_new: Optional[bool] = None
    discount_percentage: Optional[int] = None
    offer_expiry: Optional[date] = None




class ImageOut(BaseModel):
    image_url: str
    class Config:
        orm_mode = True


class ColorOut(BaseModel):
    id: int
    name: str
    hex_code: str
    sizes: List[SizeBase]
    images: List[ImageOut]

    class Config:
        orm_mode = True


class ProductOut(BaseModel):
    id: int
    name: str
    description: Optional[str]
    price: float
    subcategory_id: int
    highlights: Optional[Dict[str, str]]
    is_new: bool
    discount_percentage: Optional[int]
    offer_expiry: Optional[date]
    colors: List[ColorOut]

    class Config:
        orm_mode = True