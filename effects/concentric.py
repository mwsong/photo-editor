import numpy as np
from PIL import Image, ImageDraw


def generate_concentric(
    size,
    center=(0.78, 0.22),
    base_radius=18,
    ring_count=10,
    spacing=7,
    color=(72, 160, 151),
    opacity=190,
    line_width=1,
    distortion=0.025,
    seed=42,
):
    """Generate subtly irregular concentric contour rings on transparency."""
    width, height = size
    layer = Image.new("RGBA", size, (0, 0, 0, 0))
    draw = ImageDraw.Draw(layer)
    rng = np.random.default_rng(seed)
    cx, cy = center[0] * width, center[1] * height
    angles = np.linspace(0, 2 * np.pi, 240, endpoint=False)

    for ring in range(ring_count):
        radius = base_radius + ring * spacing
        wave = 0.55 * np.sin(angles * 3 + ring * 0.35) + 0.30 * np.sin(angles * 7 - ring * 0.2)
        noise = rng.normal(0, 0.15, len(angles))
        r = radius * (1 + distortion * (wave + noise))
        points = list(zip(cx + r * np.cos(angles), cy + r * np.sin(angles)))
        draw.line(points + [points[0]], fill=(*color, int(opacity)), width=max(1, int(line_width)))
    return layer
