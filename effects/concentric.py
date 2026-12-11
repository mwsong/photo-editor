import numpy as np
from PIL import Image, ImageDraw


def generate_concentric(
    size, centers=None, cluster_count=5, rings_per_cluster=(9, 17),
    radius_range=(22, 62), spacing_range=(6, 12),
    color=(72, 160, 151), opacity=220, line_width=2,
    distortion=0.025, cluster_spread=0.025, seed=42,
):
    """Generate several dense clusters of subtly irregular concentric contours."""
    width, height = size
    layer = Image.new("RGBA", size, (0, 0, 0, 0))
    draw = ImageDraw.Draw(layer)
    rng = np.random.default_rng(seed)
    if centers is None:
        centers = [
            (0.12, 0.20), (0.48, 0.16), (0.82, 0.22),
            (0.24, 0.57), (0.68, 0.55), (0.88, 0.84), (0.36, 0.88),
        ]
    chosen = [centers[i] for i in rng.choice(
        len(centers), min(max(1, cluster_count), len(centers)), replace=False
    )]
    angles = np.linspace(0, 2*np.pi, 300, endpoint=False)

    for anchor in chosen:
        cx = anchor[0]*width + rng.normal(0, cluster_spread*width)
        cy = anchor[1]*height + rng.normal(0, cluster_spread*height)
        count = int(rng.integers(rings_per_cluster[0], rings_per_cluster[1]+1))
        base = float(rng.uniform(*radius_range))
        spacing = float(rng.uniform(*spacing_range))
        local_color = tuple(int(np.clip(c + rng.integers(-18, 19), 0, 255)) for c in color)
        local_alpha = int(np.clip(opacity + rng.integers(-25, 26), 0, 255))
        for ring in range(count):
            radius = base + ring*spacing
            wave = (0.55*np.sin(angles*3 + ring*0.35)
                    + 0.30*np.sin(angles*7 - ring*0.2))
            noise = rng.normal(0, 0.15, len(angles))
            r = radius * (1 + distortion*(wave+noise))
            pts = list(zip(cx+r*np.cos(angles), cy+r*np.sin(angles)))
            draw.line(pts+[pts[0]], fill=(*local_color, local_alpha),
                      width=max(1, int(line_width)))
    return layer
