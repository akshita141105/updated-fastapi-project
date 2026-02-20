# app/utils/email_utils.py

import smtplib
from datetime import datetime
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
import os
from dotenv import load_dotenv

load_dotenv()  # load environment variables from .env

SMTP_SERVER = os.getenv("SMTP_SERVER")        # e.g., smtp.gmail.com
SMTP_PORT = int(os.getenv("SMTP_PORT", 587))  # default 587 for TLS
EMAIL_USER = os.getenv("EMAIL_USER")          # your email
EMAIL_PASSWORD = os.getenv("EMAIL_PASSWORD")  # app password


# ==================================================
# 🔹 COMMON SMTP FUNCTION (UNCHANGED)
# ==================================================
def send_email(to_email: str, subject: str, body: str):
    """
    Send an email to the user.
    """
    try:
        msg = MIMEMultipart()
        msg["From"] = EMAIL_USER
        msg["To"] = to_email
        msg["Subject"] = subject

        msg.attach(MIMEText(body, "plain"))

        server = smtplib.SMTP(SMTP_SERVER, SMTP_PORT)
        server.starttls()
        server.login(EMAIL_USER, EMAIL_PASSWORD)
        server.sendmail(EMAIL_USER, to_email, msg.as_string())
        server.quit()

        print(f"Email sent successfully to {to_email}")

    except Exception as e:
        print(f"Failed to send email to {to_email}. Error: {e}")


# ==================================================
# 🔹 EMAIL VERIFICATION (NEW)
# ==================================================
def send_verification_email(to_email: str, verify_link: str):
    subject = "Verify your email address"

    body = f"""
Hello 👋,

Thank you for signing up.

Please verify your email by clicking the link below:
{verify_link}

This link is valid for a limited time.

If you did not sign up, please ignore this email.

Thanks,
Team
"""

    send_email(to_email, subject, body)


# ==================================================
# 🔹 ORDER CONFIRMATION EMAIL (NEW)
# ==================================================
def send_order_confirmation_email(
    to_email: str,
    order_id: int,
    amount: float,
    courier_name: str = None,
    tracking_number: str = None,
    expected_delivery: datetime = None,
    tracking_url: str = None
):
    subject = f"Order #{order_id} Confirmed ✅"

    body = f"""
Hello 👋,

Your order has been placed successfully.

Order ID: {order_id}
Amount Paid: ₹{amount}
"""

    if courier_name and tracking_number and expected_delivery:
        body += f"""
🚚 Courier Details:
Courier: {courier_name}
Tracking Number: {tracking_number}
Expected Delivery: {expected_delivery.strftime('%d %b %Y')}
Track your order: {tracking_url}{tracking_number}
"""

    body += "\nThanks for shopping with us!\nTeam"

    send_email(to_email, subject, body)


# ==================================================
# 🔹 PASSWORD RESET EMAIL (OPTIONAL / FUTURE)
# ==================================================
def send_password_reset_email(to_email: str, reset_link: str):
    subject = "Reset your password"

    body = f"""
Hello 👋,

Click the link below to reset your password:
{reset_link}

If you did not request this, please ignore this email.
++++++++++++++++++++++++
Thanks,
Team
"""

    send_email(to_email, subject, body)