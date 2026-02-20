from typing import Optional
from pydantic import BaseModel, EmailStr,Field, field_validator



class SubCategoryBase(BaseModel):
    name: str
    slug: str
    category_id: int
    # category_slug : str
    image_url: Optional[str]

class SubCategoryCreate(SubCategoryBase):
    pass

class SubCategoryUpdate(BaseModel):
    name: str
    slug: str
    category_id: Optional[int]
    image_url: Optional[str]

class SubCategoryOut(SubCategoryBase):
    id : int
    category_slug : str


    class Config:
      orm_mode = True