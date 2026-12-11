import numpy as np
from PIL import Image


def generate_glitch(
    image,
    fragment_count=35,
    fragment_size=(24, 18),
    max_displacement=65,
    opacity=230,
    seed=42,
):
    """
    Copy small rectangular fragments from the source photo to displaced
    positions. The original photo remains underneath the returned transparent
    layer, so this is a non-destructive overlay.
    """
    source = image.convert("RGB")
    width, height = source.size
    fw = min(max(1, int(fragment_size[0])), width)
    fh = min(max(1, int(fragment_size[1])), height)
    layer = Image.new("RGBA", source.size, (0, 0, 0, 0))
    rng = np.random.default_rng(seed)

    for _ in range(int(fragment_count)):
        sx = int(rng.integers(0, width - fw + 1))
        sy = int(rng.integers(0, height - fh + 1))
        dx = int(rng.integers(-max_displacement, max_displacement + 1))
        dy = int(rng.integers(-max_displacement, max_displacement + 1))
        nx = int(np.clip(sx + dx, 0, width - fw))
        ny = int(np.clip(sy + dy, 0, height - fh))
        fragment = source.crop((sx, sy, sx + fw, sy + fh)).convert("RGBA")
        if opacity < 255:
            alpha = Image.new("L", fragment.size, int(np.clip(opacity, 0, 255)))
            fragment.putalpha(alpha)
        layer.alpha_composite(fragment, (nx, ny))
    return layer
