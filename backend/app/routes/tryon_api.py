# backend/routers/tryon_api_file.py
from fastapi import APIRouter, Form, UploadFile, File, HTTPException
from fastapi.responses import JSONResponse
import requests
import os
from PIL import Image
import tempfile
import io

router = APIRouter()
TRYON_API_KEY = os.getenv("TRYON_API_KEY")  # tumhara TryOn API key

MIN_SIZE = 512  # TryOn API minimum dimension

@router.post("/tryon-api-file")
async def tryon_api_file(
    user_image: UploadFile = File(...),   # webcam image file
    cloth_url: str = Form(...)            # Cloudinary cloth URL
):
    """
    1. Webcam image: user_image file
    2. Cloth image: Cloudinary URL fetch
    3. Resize both if needed (min 512x512)
    4. Send to TryOn API
    """
    try:
        # ---------------------------
        # 1️⃣ Fetch cloth image from Cloudinary
        # ---------------------------
        cloth_res = requests.get(cloth_url)
        if cloth_res.status_code != 200:
            raise HTTPException(status_code=400, detail="Failed to fetch cloth image from URL")

        cloth_img = Image.open(io.BytesIO(cloth_res.content))
        # Resize if either dimension < MIN_SIZE
        if cloth_img.width < MIN_SIZE or cloth_img.height < MIN_SIZE:
            ratio = max(MIN_SIZE / cloth_img.width, MIN_SIZE / cloth_img.height)
            new_size = (int(cloth_img.width * ratio), int(cloth_img.height * ratio))
            cloth_img = cloth_img.resize(new_size, Image.Resampling.LANCZOS)

        # Save to temp file
        cloth_temp = tempfile.NamedTemporaryFile(delete=False, suffix=".png")
        cloth_img.save(cloth_temp.name, format="PNG")
        cloth_temp.flush()

        # ---------------------------
        # 2️⃣ Prepare user image temp file
        # ---------------------------
        user_data = await user_image.read()
        user_img = Image.open(io.BytesIO(user_data))
        if user_img.width < MIN_SIZE or user_img.height < MIN_SIZE:
            ratio = max(MIN_SIZE / user_img.width, MIN_SIZE / user_img.height)
            new_size = (int(user_img.width * ratio), int(user_img.height * ratio))
            user_img = user_img.resize(new_size, Image.Resampling.LANCZOS)

        user_temp = tempfile.NamedTemporaryFile(delete=False, suffix=".png")
        user_img.save(user_temp.name, format="PNG")
        user_temp.flush()

        # ---------------------------
        # 3️⃣ POST to TryOn API
        # ---------------------------
        url = "https://tryon-api.com/api/v1/tryon"
        headers = {"Authorization": f"Bearer {TRYON_API_KEY}"}

        files = {
            "person_images": open(user_temp.name, "rb"),
            "garment_images": open(cloth_temp.name, "rb")
        }

        res = requests.post(url, headers=headers, files=files, timeout=60)
        if res.status_code not in (200, 202):
            raise HTTPException(status_code=res.status_code, detail=res.text)

        return JSONResponse(res.json())

    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
    finally:
        # Clean temp files
        try:
            user_temp.close()
            cloth_temp.close()
        except:
            pass