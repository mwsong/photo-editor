import numpy as np
from PIL import Image


def generate_glitch(
    image, fragment_count=85, cluster_count=4,
    min_fragment_fraction=(0.025, 0.025),
    max_fragment_fraction=(0.18, 0.14),
    cluster_spread=0.075, displacement=0.045,
    centers=None, opacity=245, seed=42,
):
    """
    Make dense, localized glitch clusters from variable-size photo fragments.
    Fragment dimensions are fractions of the image width and height.
    """
    source = image.convert("RGB")
    width, height = source.size
    layer = Image.new("RGBA", source.size, (0, 0, 0, 0))
    rng = np.random.default_rng(seed)

    if centers is None:
        centers = [(0.18, 0.28), (0.72, 0.22), (0.38, 0.68), (0.82, 0.78)]
    cluster_count = max(1, min(int(cluster_count), len(centers)))
    chosen = [centers[i] for i in rng.choice(len(centers), cluster_count, replace=False)]

    for _ in range(int(fragment_count)):
        anchor = chosen[int(rng.integers(0, len(chosen)))]
        fw = int(np.clip(rng.uniform(min_fragment_fraction[0], max_fragment_fraction[0]) * width, 5, width))
        fh = int(np.clip(rng.uniform(min_fragment_fraction[1], max_fragment_fraction[1]) * height, 5, height))

        # Source and destination stay near the same cluster, but are offset enough
        # to create a visible broken/repeated-image effect.
        sx = int(np.clip(anchor[0] * width + rng.normal(0, cluster_spread * width) - fw/2, 0, width-fw))
        sy = int(np.clip(anchor[1] * height + rng.normal(0, cluster_spread * height) - fh/2, 0, height-fh))
        dx = int(rng.normal(0, displacement * width))
        dy = int(rng.normal(0, displacement * height))
        nx = int(np.clip(sx + dx, 0, width-fw))
        ny = int(np.clip(sy + dy, 0, height-fh))

        fragment = source.crop((sx, sy, sx+fw, sy+fh)).convert("RGBA")
        alpha = Image.new("L", fragment.size, int(np.clip(opacity, 0, 255)))
        fragment.putalpha(alpha)
        layer.alpha_composite(fragment, (nx, ny))

    return layer
