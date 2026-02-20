from typing import Optional
from pydantic import BaseModel, EmailStr,Field, field_validator


class CategoryBase(BaseModel):
    # id: int
    name: str
    slug: str
    image_url: Optional[str]

class CategoryCreate(CategoryBase):
    pass

class CategoryUpdate(CategoryBase):
    pass

class CategoryOut(CategoryBase):
    id : int

    class Config:
        orm_mode = True