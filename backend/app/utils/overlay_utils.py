import cv2
import numpy as np
import math



def clean_cloth_alpha(cloth_bgra):
    b, g, r, a = cv2.split(cloth_bgra)

    # Blue background ko transparent kar do
    blue_mask = (b > 120) & (g < 120) & (r < 120)
    a[blue_mask] = 0

    return cv2.merge([b, g, r, a])



def overlay_cloth(user_img, cloth_img, keypoints):
    img_h, img_w, _ = user_img.shape

    ls = keypoints["left_shoulder"]
    rs = keypoints["right_shoulder"]
    lh = keypoints["left_hip"]
    rh = keypoints["right_hip"]

    # Width = shoulders distance
    body_width = int(np.linalg.norm(np.array(ls) - np.array(rs)))

    # Height = shoulder to hip avg
    body_height = int(
        (np.linalg.norm(np.array(ls) - np.array(lh)) +
         np.linalg.norm(np.array(rs) - np.array(rh))) / 2
    )

    body_width = int(np.linalg.norm(np.array(ls) - np.array(rs)) * 1.8)  
    body_height = int(
    ((np.linalg.norm(np.array(ls) - np.array(lh)) +
      np.linalg.norm(np.array(rs) - np.array(rh))) / 2) * 1.7
)
    cloth_resized = cv2.resize(cloth_img, (body_width, body_height))

    # ✅ rotation angle
    dx = ls[0] - rs[0]
    dy = ls[1] - rs[1]
    angle = math.degrees(math.atan2(dy, dx))

    (h, w) = cloth_resized.shape[:2]
    center = (w // 2, h // 2)

    M = cv2.getRotationMatrix2D(center, angle, 1.0)
    cloth_resized = cv2.warpAffine(
        cloth_resized,
        M,
        (w, h),
        flags=cv2.INTER_LINEAR,
        borderMode=cv2.BORDER_CONSTANT,
        borderValue=(0, 0, 0, 0)
    )

    # Position
    x_center = int((ls[0] + rs[0]) / 2)
    # y_top = int((ls[1]+ rs[1])/2) + 10

    # shoulder to hip avg distance
    torso_height = (
    abs(lh[1] - ls[1]) +
    abs(rh[1] - rs[1])
) / 2

# dynamic upward shift (8–12% works best)
    shoulder_offset = int(torso_height * 0.12)

    y_top = int((ls[1] + rs[1]) / 2) - shoulder_offset

    x1 = max(0, x_center - body_width // 2)
    y1 = max(0, y_top)
    x2 = min(img_w, x1 + body_width)
    y2 = min(img_h, y1 + body_height)

    cloth_resized = cloth_resized[:y2 - y1, :x2 - x1]

    # ✅ Alpha blend
    if cloth_resized.shape[2] == 4:
        alpha = cloth_resized[:, :, 3] / 255.0
        for c in range(3):
            user_img[y1:y2, x1:x2, c] = (
                alpha * cloth_resized[:, :, c] +
                (1 - alpha) * user_img[y1:y2, x1:x2, c]
            )
    else:
        user_img[y1:y2, x1:x2] = cloth_resized

    return user_img