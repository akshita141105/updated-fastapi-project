from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from database import get_db
from models.order import Order, OrderStatus
from app.utils.email_utils import send_email
from datetime import datetime, timedelta
import random, string

router = APIRouter(prefix="/admin", tags=["Admin"])

@router.post("/assign_courier/{order_id}")
def assign_courier(order_id: int, db: Session = Depends(get_db)):
    """
    Admin route to assign courier, update order status, 
    and send tracking email to the user.
    """

    # 1️⃣ Order nikaalo DB se
    order = db.query(Order).filter(Order.id == order_id).first()
    if not order:
        raise HTTPException(status_code=404, detail="Order not found")

    if order.status != OrderStatus.confirmed.value:
        raise HTTPException(status_code=400, detail="Order must be confirmed first")

    # 2️⃣ Yaha courier API call karni hoti hai (abhi dummy code use karte hain)
    courier_list = ["DHL", "FedEx", "BlueDart", "Delhivery"]
    order.courier_name = random.choice(courier_list)
    order.tracking_number = ''.join(random.choices(string.ascii_uppercase + string.digits, k=12))
    order.expected_delivery = datetime.now() + timedelta(days=5)
    order.status = OrderStatus.shipped.value

    # 3️⃣ DB update karo
    db.commit()
    db.refresh(order)

    # 4️⃣ User ko email bhejo
    email_body = f"""
    Hi {order.user.name},

    Your order #{order.id} has been shipped! 🎉

    📦 Courier: {order.courier_name}
    🚚 Tracking Number: {order.tracking_number}
    📅 Expected Delivery: {order.expected_delivery.strftime('%d-%b-%Y')}

    👉 Track your shipment here: https://www.examplecourier.com/track?AWB={order.tracking_number}

    Thanks for shopping with us! ❤️
    """
    send_email(
        to_email=order.user.email,
        subject="Your order has been shipped!",
        body=email_body
    )

    return {
        "message": "Courier assigned & email sent successfully",
        "order_id": order.id,
        "courier": order.courier_name,
        "tracking_number": order.tracking_number,
        "expected_delivery": order.expected_delivery
    }