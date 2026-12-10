import numpy as np 
from PIL import Image 

#later plan to add, random blend modes per fragment, RGB channel offsets, differentiation in fragment size
#and clusters of displaced squares
def generate_glitch(
        image, 
        fragment_count=25, 
        fragment_size=(30,30),
        max_displacement=100,
        seed=42
):
    image = image.convert("RGB")
    width, height = image.size
    layer = Image.new("RGBA", image.size, (0,0,0,0))
    rng = np.random.default_rng(seed)

    fw, fh = fragment_size
    for _ in range(fragment_count):
        #random source position, extract pixels to move 
        sx = rng.integers(0, width - fw + 1)
        sy = rng.integers(0, height - fh + 1)

        fragment = image.crop((sx, sy, sx+fw, sy+fh))

        #displacement
        dx = rng.integers(-max_displacement, max_displacement + 1)
        dy = rng.integers(-max_displacement, max_displacement + 1)

        #new dest
        nx = int(np.clip(sx + dx, 0, width - fw))
        ny = int(np.clip(sy + dy, 0, height - fh))

        fragment = fragment.convert("RGBA")

        layer.alpha_composite(fragment, (nx,ny))
    return layer