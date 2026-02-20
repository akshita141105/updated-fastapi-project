from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from models.faqs import FAQ   # ✅ Directly import FAQ model
from schemas.faqs import FAQOut, FAQCreate, FAQUpdate
from database import get_db
from app.utils.auth_utils import get_current_admin

router = APIRouter()

# ✅ READ all FAQs
@router.get("/faqs", response_model=list[FAQOut])
def get_faqs(db: Session = Depends(get_db)):
    return db.query(FAQ).all()

# ✅ CREATE FAQ
@router.post("/faqs", response_model=FAQOut, dependencies=[Depends(get_current_admin)])
def create_faq(faq: FAQCreate, db: Session = Depends(get_db)):
    new_faq = FAQ(**faq.dict())
    db.add(new_faq)
    db.commit()
    db.refresh(new_faq)
    return new_faq

# ✅ UPDATE FAQ
@router.put("/faqs/{faq_id}", response_model=FAQOut,dependencies=[Depends(get_current_admin)])
def update_faq(faq_id: int, faq: FAQUpdate, db: Session = Depends(get_db)):
    db_faq = db.query(FAQ).filter(FAQ.id == faq_id).first()
    if not db_faq:
        raise HTTPException(status_code=404, detail="FAQ not found")
    
    for key, value in faq.dict().items():
        setattr(db_faq, key, value)
    
    db.commit()
    db.refresh(db_faq)
    return db_faq


# ✅ PATCH (update specific FAQ)
@router.patch("/{faq_id}", response_model=FAQOut,dependencies=[Depends(get_current_admin)])
def update_faq(faq_id: int, faq_update: FAQUpdate, db: Session = Depends(get_db)):
    faq = db.query(FAQ).filter(FAQ.id == faq_id).first()
    if not faq:
        raise HTTPException(status_code=404, detail="FAQ not found")

    if faq_update.topic is not None:
        faq.topic = faq_update.topic
    if faq_update.question is not None:
        faq.question = faq_update.question
    if faq_update.answer is not None:
        faq.answer = faq_update.answer

    db.commit()
    db.refresh(faq)
    return faq

# ✅ DELETE FAQ
@router.delete("/faqs/{faq_id}",dependencies=[Depends(get_current_admin)])
def delete_faq(faq_id: int, db: Session = Depends(get_db)):
    db_faq = db.query(FAQ).filter(FAQ.id == faq_id).first()
    if not db_faq:
        raise HTTPException(status_code=404, detail="FAQ not found")
    
    db.delete(db_faq)
    db.commit()
    return {"message": "FAQ deleted successfully"}