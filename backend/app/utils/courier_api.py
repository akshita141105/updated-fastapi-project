import random, string
from datetime import datetime, timedelta

def call_courier_api(order):
    """
    Placeholder for real courier API integration.
    Replace this with actual API call (e.g., Delhivery, BlueDart, Shiprocket).
    """

    # 👉 Yaha tum real courier API call karogi, jaise:
    # response = requests.post("https://api.delhivery.com/orders/create",
    #                          headers={"Authorization": "Token <API_KEY>"},
    #                          json={
    #                              "order_id": order.id,
    #                              "address": order.address,
    #                              "pincode": order.pincode,
    #                              "phone": order.phone,
    #                              ...
    #                          })
    # return response.json()

    # 🔹 Dummy response abhi ke liye
    courier_list = ["DHL", "FedEx", "BlueDart", "Delhivery"]
    return {
        "courier_name": random.choice(courier_list),
        "tracking_number": ''.join(random.choices(string.ascii_uppercase + string.digits, k=12)),
        "expected_delivery": datetime.now() + timedelta(days=5),
        "tracking_url": "https://www.examplecourier.com/track?AWB="  # replace with real API link
    }