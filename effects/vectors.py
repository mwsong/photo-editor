import numpy as np
from PIL import Image, ImageDraw
from engine.geometry import quadratic_bezier


def generate_vectors(
    size,
    start=(0.08, 0.78),
    end=(0.92, 0.28),
    path_count=24,
    color=(190, 220, 215),
    opacity=170,
    line_width=1,
    curvature=0.16,
    randomness=0.035,
    seed=42,
):
    """Generate a bundle of gently varied curved paths."""
    width, height = size
    layer = Image.new("RGBA", size, (0, 0, 0, 0))
    draw = ImageDraw.Draw(layer)
    rng = np.random.default_rng(seed)
    sx, sy = start[0] * width, start[1] * height
    ex, ey = end[0] * width, end[1] * height
    mx, my = (sx + ex) / 2, (sy + ey) / 2

    for _ in range(path_count):
        control = (
            mx + rng.normal(0, randomness * width),
            my + curvature * height + rng.normal(0, randomness * height),
        )
        points = quadratic_bezier((sx, sy), control, (ex, ey), samples=180)
        draw.line(points, fill=(*color, int(opacity)), width=max(1, int(line_width)))
    return layer
