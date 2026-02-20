from fastapi import APIRouter, Request, Depends, HTTPException
from sqlalchemy.orm import Session
from datetime import datetime
from database import get_db
from models import Order

router = APIRouter()

@router.post("/webhook/shiprocket")
async def shiprocket_webhook(request: Request, db: Session = Depends(get_db)):
    """
    Real-world webhook endpoint for courier updates.
    Shiprocket (or any courier partner) will POST updates here.
    """
    try:
        payload = await request.json()
        print("Webhook payload:", payload)  # Debugging/logging

        order_id = payload.get("order_id")
        awb_number = payload.get("awb_number")
        status = payload.get("current_status")

        if not order_id or not status:
            raise HTTPException(status_code=400, detail="Invalid webhook payload")

        # Update order in DB
        order = db.query(Order).filter(Order.id == order_id).first()
        if order:
            order.status = status
            if awb_number:
                order.awb_number = awb_number
            order.updated_at = datetime.now(datetime.timezone.utc)()
            db.commit()

        return {"success": True, "message": "Order updated successfully"}

    except Exception as e:
        print("Webhook error:", str(e))
        raise HTTPException(status_code=500, detail="Webhook processing failed")