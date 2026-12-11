import cv2
import numpy as np
from PIL import Image


def generate_displacement(
    image, amount=28.0, scale=28.0, direction="both",
    localized=True, seed=42,
):
    """
    Return a visibly warped RGBA photo. amount is displacement strength in pixels.
    scale controls the size of the distortion features; lower values create tighter
    distortions. Localized mode concentrates the warp into several broad regions.
    """
    source = np.asarray(image.convert("RGB"))
    height, width = source.shape[:2]
    rng = np.random.default_rng(seed)

    def smooth_field(divisor):
        sw = max(3, int(width / divisor))
        sh = max(3, int(height / divisor))
        field = rng.normal(0, 1, (sh, sw)).astype(np.float32)
        return cv2.resize(field, (width, height), interpolation=cv2.INTER_CUBIC)

    # Combine broad bends with smaller turbulent movement.
    dx = smooth_field(scale) * 0.78 + smooth_field(max(5, scale/3)) * 0.22
    dy = smooth_field(scale) * 0.78 + smooth_field(max(5, scale/3)) * 0.22
    dx /= max(float(dx.std()), 1e-6)
    dy /= max(float(dy.std()), 1e-6)

    if direction == "horizontal":
        dy[:] = 0
    elif direction == "vertical":
        dx[:] = 0
    elif direction != "both":
        raise ValueError("direction must be 'both', 'horizontal', or 'vertical'.")

    if localized:
        yy, xx = np.mgrid[0:height, 0:width].astype(np.float32)
        strength = np.zeros((height, width), dtype=np.float32) + 0.12
        spots = [(0.25, 0.30), (0.70, 0.25), (0.48, 0.68), (0.82, 0.78)]
        for ax, ay in spots:
            rx, ry = width*0.22, height*0.24
            blob = np.exp(-(((xx-ax*width)/rx)**2 + ((yy-ay*height)/ry)**2)*2.0)
            strength = np.maximum(strength, blob)
        dx *= strength
        dy *= strength

    yy, xx = np.mgrid[0:height, 0:width].astype(np.float32)
    map_x = xx + dx * amount
    map_y = yy + dy * amount
    moved = cv2.remap(source, map_x, map_y, interpolation=cv2.INTER_LINEAR,
                      borderMode=cv2.BORDER_REFLECT)
    return Image.fromarray(np.dstack((moved, np.full((height, width), 255, np.uint8))),
                           mode="RGBA")
