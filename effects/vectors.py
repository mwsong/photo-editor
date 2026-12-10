import numpy as np 
from PIL import Image, ImageDraw

def generate_vectors(
    size, 
    start=(0.1, 0.8),
    end=(0.9, 0.2),
    path_count=30, 
    color=(210, 205,190),
    opacity=120,
    line_width=1, 
    curvature=0.2,
    randomness=0.08,
    seed=42
):
    width, height = size
    layer = Image.new("RGBA", size, (0,0,0,0))
    draw = ImageDraw.Draw(layer)
    rng = np.random.default_rng(seed)

    #start points/ end points P0 and P2
    sx, sy = start[0] * width, start[1] * height 
    ex, ey = end[0] * width, end[1] * height 

    mx = (sx + ex)/2 
    my = (sy + ey)/2

    for i in range(path_count):
        offset = rng.normal(0, randomness, 2)
        control_x = (mx + offset[0] * width)
        control_y = (my + curvature*height + offset[1]*height)
        t = np.linspace(0, 1, 150)

        #bezier equation curve 
        x = ((1-t) ** 2 * sx + 2 * (1-t) * t*control_x + t ** 2 * ex)
        y = ((1-t)**2 *sy + 2 * (1-t)*t * control_y + t **2 * ey)

        points = list(zip(x,y))
        draw.line(
            points,
            fill=(*color, opacity), 
            width=line_width
        )

    return layer