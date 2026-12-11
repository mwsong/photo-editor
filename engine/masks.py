import numpy as np
from PIL import Image


def create_full_mask(size, value=255):
    """Create a fully enabled (white) or disabled (black) grayscale mask."""
    return Image.new("L", size, int(np.clip(value, 0, 255)))


def create_elliptical_mask(
    size, center=(0.5, 0.5), radii=(0.35, 0.35), feather=0.25, invert=False
):
    """White inside an ellipse, smoothly fading to black outside."""
    width, height = size
    yy, xx = np.mgrid[0:height, 0:width]
    cx, cy = center[0] * width, center[1] * height
    rx, ry = max(1.0, radii[0] * width), max(1.0, radii[1] * height)
    distance = np.sqrt(((xx - cx) / rx) ** 2 + ((yy - cy) / ry) ** 2)

    feather = max(0.001, float(feather))
    t = np.clip((1.0 + feather - distance) / feather, 0.0, 1.0)
    mask = t * t * (3.0 - 2.0 * t)
    if invert:
        mask = 1.0 - mask
    return Image.fromarray(np.uint8(mask * 255), mode="L")


def create_linear_mask(size, start=(0.0, 0.0), end=(1.0, 1.0), invert=False):
    """Create a grayscale gradient progressing from black to white."""
    width, height = size
    yy, xx = np.mgrid[0:height, 0:width]
    sx, sy = start[0] * width, start[1] * height
    ex, ey = end[0] * width, end[1] * height
    vx, vy = ex - sx, ey - sy
    denom = max(1e-8, vx * vx + vy * vy)
    t = np.clip(((xx - sx) * vx + (yy - sy) * vy) / denom, 0.0, 1.0)
    if invert:
        t = 1.0 - t
    return Image.fromarray(np.uint8(t * 255), mode="L")
