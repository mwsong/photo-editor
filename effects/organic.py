import numpy as np
from PIL import Image, ImageDraw

DEFAULT_PALETTE = [
    (53, 169, 160), (78, 156, 104), (168, 180, 90), (195, 163, 74),
    (193, 122, 154), (165, 47, 92), (120, 68, 154), (53, 75, 183),
    (108, 141, 181), (182, 90, 61), (155, 142, 125), (185, 218, 213),
]


def generate_organic(
    size, centers=None, circle_count=75, min_radius=20, max_radius=52,
    colors=None, outline_color=(35, 35, 35), outline_width=1,
    dot_color=(35, 35, 35), dot_radius=2, opacity=245, spread=0.055,
    scale=1.0, crosshair_probability=0.35, crosshair_color=(35, 35, 35),
    crosshair_width=1, crosshair_length=1.35, seed=42,
):
    """Palette circles with fine outlines, center dots and occasional crosshairs."""
    width, height = size
    layer = Image.new("RGBA", size, (0, 0, 0, 0))
    draw = ImageDraw.Draw(layer)
    rng = np.random.default_rng(seed)
    palette = colors or DEFAULT_PALETTE
    if centers is None:
        centers = [
            (0.10, 0.18), (0.38, 0.12), (0.68, 0.16), (0.91, 0.22),
            (0.12, 0.48), (0.48, 0.48), (0.83, 0.50),
            (0.09, 0.82), (0.42, 0.87), (0.78, 0.84), (0.96, 0.78),
        ]

    for _ in range(int(circle_count)):
        anchor = centers[int(rng.integers(0, len(centers)))]
        radius = float(rng.uniform(min_radius, max_radius) * scale)
        cx = float(np.clip(anchor[0] * width + rng.normal(0, spread * width),
                           radius + 1, max(radius + 1, width - radius - 2)))
        cy = float(np.clip(anchor[1] * height + rng.normal(0, spread * height),
                           radius + 1, max(radius + 1, height - radius - 2)))
        box = (cx-radius, cy-radius, cx+radius, cy+radius)
        fill = palette[int(rng.integers(0, len(palette)))]
        draw.ellipse(box, fill=(*fill, int(np.clip(opacity, 0, 255))))
        draw.ellipse(box, outline=(*outline_color, 230),
                     width=max(1, int(outline_width * scale)))
        if rng.random() < crosshair_probability:
            reach = radius * crosshair_length
            col = (*crosshair_color, 180)
            draw.line((cx-reach, cy, cx+reach, cy), fill=col, width=crosshair_width)
            draw.line((cx, cy-reach, cx, cy+reach), fill=col, width=crosshair_width)
        dot = max(1.0, dot_radius * scale)
        draw.ellipse((cx-dot, cy-dot, cx+dot, cy+dot), fill=(*dot_color, 255))
    return layer
