import cv2
import numpy as np
from PIL import Image


def generate_displacement(
    image,
    amount=8.0,
    scale=55.0,
    direction="both",
    seed=42,
):
    """
    Return a displaced copy of the source photo as an RGBA image.
    amount is measured in pixels; scale controls the size of the distortion.
    """
    source = np.asarray(image.convert("RGB"))
    height, width = source.shape[:2]
    rng = np.random.default_rng(seed)

    noise_w = max(2, int(width / max(2.0, scale)))
    noise_h = max(2, int(height / max(2.0, scale)))
    dx_small = rng.normal(0, 1, (noise_h, noise_w)).astype(np.float32)
    dy_small = rng.normal(0, 1, (noise_h, noise_w)).astype(np.float32)
    dx = cv2.resize(dx_small, (width, height), interpolation=cv2.INTER_CUBIC)
    dy = cv2.resize(dy_small, (width, height), interpolation=cv2.INTER_CUBIC)

    # Normalize fields so amount has a predictable approximate pixel scale.
    dx /= max(float(dx.std()), 1e-6)
    dy /= max(float(dy.std()), 1e-6)
    if direction == "horizontal":
        dy[:] = 0
    elif direction == "vertical":
        dx[:] = 0
    elif direction != "both":
        raise ValueError("direction must be 'both', 'horizontal', or 'vertical'.")

    yy, xx = np.mgrid[0:height, 0:width].astype(np.float32)
    map_x = xx + dx * amount
    map_y = yy + dy * amount
    moved = cv2.remap(
        source, map_x, map_y, interpolation=cv2.INTER_LINEAR,
        borderMode=cv2.BORDER_REFLECT
    )
    rgba = np.dstack((moved, np.full((height, width), 255, dtype=np.uint8)))
    return Image.fromarray(rgba, mode="RGBA")
