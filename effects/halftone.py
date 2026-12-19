"""
halftone effect: pattern of dots, sizes depend on brightness of original image 

"""
import numpy as np
from PIL import Image, ImageDraw


def generate_halftone(
    image,
    spacing=9,
    max_radius=3.5,
    color=(25, 35, 38),
    opacity=210,
    angle_degrees=0,
    seed=42
):
    """
    Args:
        image: the image duh 
        spacing: distance between dots 
        max_radius: maximum possible radius of a dot
        color: color duh 
        opacity: transparency of the dots 
        angle_degrees: rotation, rotating coordinate system
        seed: just here for the window.py
    """
    source = image.convert("RGB")
    width, height = source.size
    gray = np.asarray(source.convert("L"), dtype=np.float32) / 255.0 #convert to gray, "L" is grayscale
    layer = Image.new("RGBA", source.size, (0, 0, 0, 0))
    draw = ImageDraw.Draw(layer)

    #convert degree to radians 
    angle = np.deg2rad(angle_degrees)
    #cosine angle, sine angle
    ca, sa = np.cos(angle), np.sin(angle)
    
    step = max(2, int(spacing))
    radius_limit = max(0.5, float(max_radius))

    diagonal = int(np.hypot(width, height)) #rotated grid, hyotenuse, coords falls outside 
    for gy in range(-diagonal, diagonal, step):
        for gx in range(-diagonal, diagonal, step):
            x = gx * ca - gy * sa + width / 2
            y = gx * sa + gy * ca + height / 2 #rotation transformation
            ix, iy = int(round(x)), int(round(y))
            if 0 <= ix < width and 0 <= iy < height:
                radius = (1.0 - gray[iy, ix]) * radius_limit
                if radius >= 0.65:
                    draw.ellipse(
                        (x-radius, y-radius, x+radius, y+radius),
                        fill=(*color, int(np.clip(opacity, 0, 255))),
                    )
    return layer
