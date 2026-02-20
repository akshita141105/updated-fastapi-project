from pydantic import BaseModel
from typing import Optional

# ✅ Base schema (common fields)
class FAQBase(BaseModel):
    topic: str
    question: str
    answer: str

# ✅ Create schema (request ke liye)
class FAQCreate(FAQBase):
    pass

# ✅ Update schema (request ke liye)
class FAQUpdate(FAQBase):
    topic: Optional[str] = None
    question: Optional[str] = None
    answer: Optional[str] = None


# ✅ Response schema (id include hota hai)
class FAQOut(FAQBase):
    id: int

    class Config:
        orm_mode = True  # SQLAlchemy model ko JSON mai convert karne ke liye