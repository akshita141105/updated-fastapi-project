import base64
import cv2
import numpy as np
from PIL import Image

def decode_base64_image(base64_str):
    """Convert base64 string to OpenCV BGR image"""
    img_data = base64.b64decode(base64_str.split(",")[1])
    np_arr = np.frombuffer(img_data, np.uint8)
    img = cv2.imdecode(np_arr, cv2.IMREAD_COLOR)
    return img

def convert_jpg_to_png_with_alpha(jpg_path, output_path):
    """Convert JPG cloth image to PNG with transparency"""
    img = cv2.imread(jpg_path)
    b, g, r = cv2.split(img)
    alpha = np.ones(b.shape, dtype=b.dtype) * 255  # Fully opaque

    # Optional: remove white background (if needed)
    threshold = 240
    mask = (b > threshold) & (g > threshold) & (r > threshold)
    alpha[mask] = 0

    img_png = cv2.merge([b, g, r, alpha])
    cv2.imwrite(output_path, img_png)
    return output_path