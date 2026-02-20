import base64
img_path="C:/Users/Nandini/Downloads/WhatsApp Image 2026-02-04 at 10.23.29 AM (1).jpeg"

with open(img_path,"rb") as f:
    img_bytes = f.read()
    base64_str = "data:image/jpeg;base64," + base64.b64encode(img_bytes).decode()

print(base64_str)