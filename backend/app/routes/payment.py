from fastapi import APIRouter, Depends, HTTPException, Request,BackgroundTasks
from sqlalchemy.orm import Session
from database import get_db
from models.cart import CartItem
from models.order import Order, OrderItem, OrderStatus
from models.user import User
from models.product import Product
from models.payment import Payment, PaymentStatus
from models.address import Address
from schemas.order import OrderCreate
from app.utils.auth_utils import get_current_user
import razorpay, os, hmac, hashlib, json
from datetime import datetime
import base64
from app.utils.courier_api import call_courier_api
from app.utils.email_utils import send_order_confirmation_email
from dotenv import load_dotenv   # ✅ add this

load_dotenv()  # ✅ this loads your .env file

router = APIRouter(prefix="/payment", tags=["Payment"])

RAZORPAY_KEY_ID = os.getenv("RAZORPAY_KEY_ID")
RAZORPAY_KEY_SECRET = os.getenv("RAZORPAY_KEY_SECRET")

print("Loaded Razorpay ID:", RAZORPAY_KEY_ID)  # 👈 Debug line
print("Loaded Razorpay Secret:", RAZORPAY_KEY_SECRET)  # 👈 Debug line

razorpay_client = razorpay.Client(auth=(RAZORPAY_KEY_ID, RAZORPAY_KEY_SECRET))
@router.post("/create")
def create_payment(
    order: OrderCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    # 1️⃣ Calculate total price
    total_price = 0
    for item in order.items:
        product = db.query(Product).filter(Product.id == item.product_id).first()
        if not product:
            raise HTTPException(status_code=404, detail=f"Product {item.product_id} not found")
        total_price += float(product.price) * item.quantity

    # 2️⃣ Fetch address
    address = db.query(Address).filter(Address.id == order.address_id, Address.user_id == current_user.id).first()
    if not address:
        raise HTTPException(status_code=404, detail="Address not found")

    # 3️⃣ Create full address string
    full_address = f"{address.name}, {address.phone}, {address.address}, {address.city}, {address.state} - {address.pincode}"

    # 4️⃣ Create new Order
    new_order = Order(
        user_id=current_user.id,
        address_id=address.id,
        full_address=full_address,
        total_price=total_price,
        status=OrderStatus.pending.value
    )
    db.add(new_order)
    db.commit()
    db.refresh(new_order)

    # 5️⃣ Create OrderItems
    for item in order.items:
        product = db.query(Product).filter(Product.id == item.product_id).first()

        # Get first image if available
        image = None
        if product.colors:
            first_color = product.colors[0]
            if first_color.images:
                image = first_color.images[0].image_url

        order_item = OrderItem(
            order_id=new_order.id,
            product_id=product.id,
            name=product.name,
            price=float(product.price),
            quantity=item.quantity,
            color=item.color,
            size=item.size,
            image=image
        )
        db.add(order_item)
    db.commit()

    # 6️⃣ Create Razorpay order
    razorpay_order = razorpay_client.order.create({
        "amount": int(total_price * 100),  # in paise
        "currency": "INR",
        "payment_capture": 1,
        "notes": {"order_id": str(new_order.id)}
    })

    # 7️⃣ Create Payment record
    payment = Payment(
        order_id=new_order.id,
        razorpay_order_id=razorpay_order["id"],
        amount=total_price,
        status=PaymentStatus.created.value
    )
    db.add(payment)
    db.commit()
    db.refresh(payment)

    # 8️⃣ Return data to frontend
    return {
        "order_id": new_order.id,
        "amount": int(total_price * 100),
        "currency": "INR",
        "razorpay_order_id": razorpay_order["id"],
        "key_id": RAZORPAY_KEY_ID
    }


@router.post("/webhook")
async def webhook(request: Request, background_tasks: BackgroundTasks, db: Session = Depends(get_db)):
    try:
        body = await request.body()
        signature = request.headers.get("X-Razorpay-Signature")
        secret = os.getenv("RAZORPAY_WEBHOOK_SECRET")

        if not signature or not secret:
            return {"status": "error", "message": "Missing signature or secret"}

        # Generate HMAC signature
        expected_signature = hmac.new(
            key=secret.encode(),
            msg=body,
            digestmod=hashlib.sha256
        ).hexdigest()

        # Compare with Razorpay signature
        if not hmac.compare_digest(signature, expected_signature):
            print("Webhook signature mismatch!")
            print("Expected:", expected_signature)
            print("Received:", signature)
            return {"status": "error", "message": "Invalid signature"}

        # ✅ Payload parsing inside try
        payload = await request.json()
        print("Webhook payload received:", payload)

        event = payload.get("event")

        if event == "payment.captured":
            payment_entity = payload["payload"]["payment"]["entity"]
            razorpay_order_id = payment_entity["order_id"]
            razorpay_payment_id = payment_entity["id"]

            payment = db.query(Payment).filter(Payment.razorpay_order_id == razorpay_order_id).first()
            if payment:
                payment.status = PaymentStatus.captured.value
                payment.razorpay_payment_id = razorpay_payment_id
                payment.razorpay_signature = signature
                order = payment.order
                order.status = OrderStatus.confirmed.value

                # clear cart
                user_cart_items = db.query(CartItem).filter(CartItem.user_id == order.user_id).all()
                for item in user_cart_items:
                    db.delete(item)

                db.commit()

                if not getattr(order, "courier_assigned", False):
                    courier_response = call_courier_api(order)
                    order.courier_name = courier_response["courier_name"]
                    order.tracking_number = courier_response["tracking_number"]
                    order.tracking_url = courier_response["tracking_url"]
                    order.expected_delivery = courier_response["expected_delivery"]
                    order.courier_assigned = True

                # Send email in background
                    background_tasks.add_task(
                        send_order_confirmation_email,
                        to_email=order.user.email,
                        order_id=order.id,
                        amount=payment.amount,
                        courier_name=courier_response["courier_name"],
                        tracking_number=courier_response["tracking_number"],
                        expected_delivery=courier_response["expected_delivery"],
                        tracking_url=courier_response["tracking_url"]
                )

                db.commit()

        elif event == "payment.failed":
            payment_entity = payload["payload"]["payment"]["entity"]
            razorpay_order_id = payment_entity["order_id"]
            reason = payment_entity.get("error_reason")

            payment = db.query(Payment).filter(Payment.razorpay_order_id == razorpay_order_id).first()
            if payment:
                payment.status = PaymentStatus.failed.value
                payment.failure_reason = reason
                payment.order.status = OrderStatus.failed.value
                db.commit()

        return {"status": "ok"}

    except Exception as e:
        db.rollback()
        print("Webhook processing error:", str(e))
        return {"status": "error", "message": str(e)}



@router.post("/verify")
def verify_payment(request: dict, background_tasks: BackgroundTasks, db: Session = Depends(get_db)):
    try:
        razorpay_order_id = request.get("razorpay_order_id")
        razorpay_payment_id = request.get("razorpay_payment_id")
        razorpay_signature = request.get("razorpay_signature")

        # 1️⃣ Check if all required keys are present
        if not (razorpay_order_id and razorpay_payment_id and razorpay_signature):
            return {
                "status": "error",
                "message": "Missing required payment data",
                "received_payload": request
            }

        # 2️⃣ Verify signature (hex string from frontend)
        message = f"{razorpay_order_id}|{razorpay_payment_id}".encode()
        generated_signature = hmac.new(
            RAZORPAY_KEY_SECRET.encode(),
            message,
            hashlib.sha256
        ).hexdigest()

        print("Generated signature:", generated_signature)
        print("Received signature:", razorpay_signature)

        if not hmac.compare_digest(generated_signature, razorpay_signature):
            return {
                "status": "error",
                "message": "Invalid payment signature",
                "generated_signature": generated_signature,
                "received_signature": razorpay_signature
            }

        # 3️⃣ Fetch payment record from DB
        payment = db.query(Payment).filter(Payment.razorpay_order_id == razorpay_order_id).first()
        if not payment:
            return {
                "status": "error",
                "message": "Payment record not found in database",
                "razorpay_order_id": razorpay_order_id
            }

        # 4️⃣ Fetch associated order
        order = db.query(Order).filter(Order.id == payment.order_id).first()
        if not order:
            return {
                "status": "error",
                "message": "Associated order not found in database",
                "order_id": payment.order_id
            }

        # 5️⃣ Update payment & order
        payment.status = PaymentStatus.captured.value
        payment.razorpay_payment_id = razorpay_payment_id
        payment.razorpay_signature = razorpay_signature
        order.status = OrderStatus.confirmed.value

        db.commit()

        return {
            "status": "success",
            "message": "Payment verified and order confirmed",
            "order_id": order.id,
            "payment_id": payment.id
        }

    except Exception as e:
        db.rollback()
        # Instead of 500, return error info
        return {
            "status": "error",
            "message": "Internal server error",
            "error": str(e)
        }