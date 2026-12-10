import numpy as np 
from PIL import Image, ImageDraw

def generate_organic(
        size, 
        centers=None,
        circle_count=8, 
        min_radius=30,
        max_radius=130,
        color=(160,190,180),
        opacity=130,
        line_width=2,
        distortion=0.3,
        seed=42
):

    width, height = size 
    layer = Image.new("RGBA", size, (0,0,0,0))
    draw = ImageDraw.Draw(layer)

    rng = np.random.default_rng(seed)

    if centers is None:
        centers = [(0.7, 0.3)]

    angles = np.linspace(0, 2*np.pi, 300, endpoint=False)
    for center in centers:
        cx = center[0] * width
        cy = center[1] * height 

        radii = np.sort(rng.uniform(min_radius, max_radius, circle_count))

        for radius in radii:
            wave_1 = np.sin(angles*3 + rng.uniform(0,6))
            wave_2 = np.sin(angles*6 + rng.uniform(0,6))
            wave_3 = np.cos(angles*11 + rng.uniform(0,6))

            noise = rng.normal(0, 0.2, len(angles))

            variation = (
                0.45 * wave_1 +
                0.30 * wave_2 + 
                0.15 * wave_3 +
                0.10 * noise
            )

            irregular_radius = radius * (1 +distortion * variation)

            x = cx + irregular_radius * np.cos(angles)
            y = cy + irregular_radius * np.sin(angles)

            points = list(zip(x,y))
            draw.line(
                points + [points[0]], 
                fill=(*color, opacity), 
                width=line_width, 
                joint="curve"
            )
    return layer