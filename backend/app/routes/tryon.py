from fastapi import APIRouter, Form
from fastapi.responses import JSONResponse
import requests  
import tensorflow_hub as hub
import tensorflow as tf
import cv2, base64
import numpy as np
from app.utils.image_utils import decode_base64_image
from app.utils.overlay_utils import overlay_cloth
from rembg import remove
from PIL import Image
import io

router = APIRouter()



def load_cloth_from_url(url):
    response = requests.get(url)
    if response.status_code != 200:
        raise Exception("Failed to fetch cloth image from URL")

    img = Image.open(io.BytesIO(response.content)).convert("RGBA")
    out = remove(img)  # BACKGROUND REMOVE HO JAYEGA

    out_np = np.array(out)
    out_np = cv2.cvtColor(out_np, cv2.COLOR_RGBA2BGRA)
    return out_np

# ------------------------
# Load MoveNet model
# ------------------------
print("MoveNet will load on first request...")

movenet_model = None

def get_movenet_model():
    global movenet_model
    if movenet_model is None:
        print("Loading MoveNet model...")
        movenet_model = hub.load(
            "https://tfhub.dev/google/movenet/singlepose/lightning/4"
        )
        print("MoveNet loaded successfully!")
    return movenet_model

def get_keypoints(user_img):
    # Convert BGR to RGB
    img_rgb = cv2.cvtColor(user_img, cv2.COLOR_BGR2RGB)
    
    # Resize to 192x192 (Lightning input size)
    img_resized = cv2.resize(img_rgb, (192, 192))
    
    # Convert to int32
    img_input = tf.convert_to_tensor(img_resized, dtype=tf.int32)
    img_input = tf.expand_dims(img_input, axis=0)  # shape: (1,192,192,3)

    # Run model
    model = get_movenet_model()
    outputs = model.signatures['serving_default'](img_input)
    keypoints_with_scores = outputs['output_0'].numpy()[0][0]

    # Map keypoints to original image size
    h, w, _ = user_img.shape
    keypoints = {}
    keypoints['left_shoulder'] = (
        int(keypoints_with_scores[5][1] * w),
        int(keypoints_with_scores[5][0] * h)
    )
    keypoints['right_shoulder'] = (
        int(keypoints_with_scores[6][1] * w),
        int(keypoints_with_scores[6][0] * h)
    )
    keypoints['left_hip'] = (
        int(keypoints_with_scores[11][1] * w),
        int(keypoints_with_scores[11][0] * h)
    )
    keypoints['right_hip'] = (
        int(keypoints_with_scores[12][1] * w),
        int(keypoints_with_scores[12][0] * h)
    )

    return keypoints

@router.post("/tryon-frame")
async def tryon_frame(frame: str = Form(...), cloth_url: str = Form(...)):
    """
    frame = base64 string from user webcam
    cloth_url = full URL of cloth image on Cloudinary
    """
    try:
        print("=== TRY ON FRAME DATA ===")
        print("Frame length:", len(frame))
        print("Cloth URL:", cloth_url)
        print("=========================")

        # Decode user image
        print("Decoding user image...")
        user_img = decode_base64_image(frame)
        user_img = cv2.flip(user_img,1)
        print("User image shape:", user_img.shape)

        # Load cloth image from URL
        print("Fetching cloth from URL...")
        cloth_img = load_cloth_from_url(cloth_url)
        print("Cloth image shape:", cloth_img.shape, "dtype:", cloth_img.dtype)

        # Get keypoints
        keypoints = get_keypoints(user_img)
        print("Keypoints:", keypoints)

        # Overlay cloth (FIXED)
        
        # Overlay cloth

        result_img = overlay_cloth(user_img, cloth_img, keypoints)

        # Browser ke liye color fix (blue issue remove)
        result_img = cv2.cvtColor(result_img, cv2.COLOR_BGR2RGB)

        print("Overlay done. Result shape:", result_img.shape)

        # Encode result to base64
        success, buffer = cv2.imencode('.png', result_img)
        result_base64 = "data:image/png;base64," + base64.b64encode(buffer).decode()

        return JSONResponse({
            "message": "Cloth overlaid successfully!",
            "result": result_base64,
            "cloth_url": cloth_url
        })

    except Exception as e:
        print("ERROR:", str(e))
        return JSONResponse({"error": str(e)}, status_code=500)