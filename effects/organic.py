"""
drawing comosition of colored circles, outlines, crosshairs, centers,
rndom distribution 
grahic generator, not maniulating ixels 
"""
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
    dot_color=(35, 35, 35), dot_radius=2, opacity=245, spread=0.095,
    scale=1.0, crosshair_probability=0.35, crosshair_color=(35, 35, 35),
    crosshair_width=1, crosshair_length=1.35, seed=42,
):
    """
    Args:
        size: canvas dims 
        centers: cluster locations 
        circle_count: number of circles 
        min_radius: minimum circle radius 
        max_radius: maximum circle radius 
        colors: color palette 
        outline_color: circle outline color
        outline_width: circle outline thickness
        dot_color: center dot color
        dot_radius: center dot radius
        opacity: circle fill opacity
        spread: how far circles scatter around chosen anchor points
        scale: scales circle dims 
        crosshair_probability: probability of adding crosshairs
        crosshair_color:crosshair color
        crosshair_width:crosshair line thickness
        crosshair_length: crosshair size relative to circle 
        seed:
    """
    width, height = size
    layer = Image.new("RGBA", size, (0, 0, 0, 0))
    draw = ImageDraw.Draw(layer)
    rng = np.random.default_rng(seed)
    palette = colors or DEFAULT_PALETTE
    if centers is None:
        centers = [
            (0.08, 0.12), (0.42, 0.08), (0.82, 0.12), (0.96, 0.32),
            (0.08, 0.42), (0.91, 0.58),
            (0.12, 0.91), (0.38, 0.96), (0.72, 0.91), (0.96, 0.88),
            (0.18, 0.65), (0.4, 0.6), (0.48, 0.48), (0.3, 0.6)
        ]


    for _ in range(int(circle_count)):
        anchor = centers[int(rng.integers(0, len(centers)))]
        size_scale = min(width, height) / 1000

        radius = float(
            rng.uniform(min_radius, max_radius) * scale * size_scale
        )
        
        cx = float(np.clip(anchor[0] * width + rng.normal(0, spread * width),
                           radius + 1, max(radius + 1, width - radius - 2)))
        cy = float(np.clip(anchor[1] * height + rng.normal(0, spread * height),
                           radius + 1, max(radius + 1, height - radius - 2)))
        box = (cx-radius, cy-radius, cx+radius, cy+radius) #bounds for pos/size of circle 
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
