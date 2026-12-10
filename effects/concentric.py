import numpy as np 
from PIL import Image, ImageDraw 

def generate_concentric(
        size, 
        center=(0.8, 0.2), 
        base_radius=80, 
        ring_count=12, 
        spacing=12, 
        color=(220, 210, 190), 
        opacity=180, 
        line_width=2, 
        distortion=0.15, 
        seed = 42
):
    width, height = size 
    layer = Image.new("RGBA", size, (0,0,0,0))

    draw = ImageDraw.Draw(layer)

    cx = center[0] * width
    cy = center[1] * height #normalized center

    rng = np.random.default_rng(seed)
    num_points = 240 #num points to approximate each circl

    angles = np.linspace(
        0,
        2*np.pi, 
        num_points, 
        endpoint=False
    )

    for ring in range(ring_count):
        radius = base_radius + ring * spacing 
        wave_1 = np.sin(angles*3 + ring*0.4)
        wave_2 = np.sin(angles*7 - ring*0.2)

        random_noise = rng.normal(
            0, 
            0.15, 
            num_points
        )

        variation =(
            0.55 * wave_1 + 0.30 * wave_2 + 0.15 * random_noise
        )#low freq wave + high freq wave + random noise

        irregular_radius = radius + (
            variation * spacing * distortion
        )

        x = cx + irregular_radius * np.cos(angles)
        y = cy + irregular_radius * np.sin(angles)

        points = list(zip(x, y))

        draw.line(
            points + [points[0]], 
            fill=(*color, opacity), 
            width=line_width, 
            joint="curve"
        )

    return layer