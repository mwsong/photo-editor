"""
almost identical to the glitch one but rotating circle chunks in the image 
"""
import numpy as np
from PIL import Image, ImageDraw


def generate_rotated(
    image, fragment_count=85, cluster_count=4,
    min_fragment_fraction=(0.025, 0.025),
    max_fragment_fraction=(0.18, 0.14),
    cluster_spread=0.075, displacement=0.045,
    centers=None, opacity=245, seed=42,
):
    """
    Args:
        image: original image to manipulate 
        fragment_count: how many fragments genereated 
        cluster_count: how many spatial clusters selected 
        min_fragment_fraction: controls min dimensions of each circle
        max_fragment_fraction: max hieght and width fraction 
        cluster_spread: how widely fragments scatter around chosen cluster center 
        displacement: how far fragments move from original pos
        centers: where clusters located
        opacity: transparency of each fragment 
        seed: 
    """
    source = image.convert("RGB")
    width, height = source.size
    layer = Image.new("RGBA", source.size, (0, 0, 0, 0))
    rng = np.random.default_rng(seed)

    if centers is None:
        centers = [(0.18, 0.28), (0.72, 0.22), (0.38, 0.68), (0.82, 0.78)]
    cluster_count = max(1, min(int(cluster_count), len(centers)))
    chosen = [centers[i] for i in rng.choice(len(centers), cluster_count, replace=False)]

    #individual fragments
    for _ in range(int(fragment_count)):
        anchor = chosen[int(rng.integers(0, len(chosen)))] #random center 
        radius_fraction = rng.uniform(
            min_fragment_fraction[0],
            max_fragment_fraction[0]
        )
        
        radius = int(np.clip(
            radius_fraction * min(width, height),3, min(width, height) // 2
        ))

        sx = int(np.clip(anchor[0]*width + rng.normal(0, cluster_spread * width), radius, width - radius - 1))
        sy = int(np.clip(anchor[1]*height + rng.normal(0, cluster_spread * height), radius, height - radius - 1))
        
        dx = int(rng.normal(0, displacement * width))
        dy = int(rng.normal(0, displacement * height))

        nx = int(np.clip(sx + dx, radius, width-radius -1))
        ny = int(np.clip(sy + dy, radius, height-radius-1))

        box =(sx-radius, sy-radius, sx+radius, sy+radius)
        
        fragment = source.crop(box).convert("RGBA")
        mask = Image.new("L", fragment.size, 0)
        draw = ImageDraw.Draw(mask)
        draw.ellipse((0, 0, fragment.width - 1, fragment.height - 1), fill=int(np.clip(opacity, 0, 255)))

        fragment.putalpha(mask)

        angle = rng.uniform(100, 300)
        fragment = fragment.rotate(angle, resample=Image.Resampling.BICUBIC)
        layer.alpha_composite(fragment, (nx-radius, ny-radius))

    return layer
