import numpy as np
from PIL import Image, ImageDraw


def generate_halftone(
    image,
    spacing=9,
    max_radius=3.5,
    color=(25, 35, 38),
    opacity=210,
    angle_degrees=0,
):
    """
    Generate a transparent dot-screen overlay based on source-image brightness.
    Darker source areas produce larger dots.
    """
    source = image.convert("RGB")
    width, height = source.size
    gray = np.asarray(source.convert("L"), dtype=np.float32) / 255.0
    layer = Image.new("RGBA", source.size, (0, 0, 0, 0))
    draw = ImageDraw.Draw(layer)

    angle = np.deg2rad(angle_degrees)
    ca, sa = np.cos(angle), np.sin(angle)
    step = max(2, int(spacing))
    radius_limit = max(0.5, float(max_radius))

    # Sample a rotated lattice, while keeping coordinates in image space.
    diagonal = int(np.hypot(width, height))
    for gy in range(-diagonal, diagonal, step):
        for gx in range(-diagonal, diagonal, step):
            x = gx * ca - gy * sa + width / 2
            y = gx * sa + gy * ca + height / 2
            ix, iy = int(round(x)), int(round(y))
            if 0 <= ix < width and 0 <= iy < height:
                radius = (1.0 - gray[iy, ix]) * radius_limit
                if radius >= 0.65:
                    draw.ellipse(
                        (x-radius, y-radius, x+radius, y+radius),
                        fill=(*color, int(np.clip(opacity, 0, 255))),
                    )
    return layer
