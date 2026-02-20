from typing import Optional,List
from pydantic import BaseModel, EmailStr,Field, field_validator
from schemas.address import AddressOut

# Schema for user creation
class UserCreate(BaseModel):
    name:str = Field(..., min_length=3,description="At least 3 characters required")
    password:str = Field(..., min_length=6, description="Atleast 6 characters required")
    email:EmailStr
    

class AdminCreayeUser(BaseModel):
    is_admin:bool = False

# Schema for user update
class UserUpdate(BaseModel):
    name: Optional[str]
    email: Optional[EmailStr]

class UserOut(BaseModel):
    id:int
    name:str
    email:EmailStr
    is_admin:bool
    is_verified : bool
    profile_image:Optional[str]=None
    addresses:List[AddressOut] = []

    class Config:
        orm_mode = True

class Token(BaseModel):
    access_token: str
    token_type: str

class LoginSchema(BaseModel):
    email:EmailStr
    password:str
