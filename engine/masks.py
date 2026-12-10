import numpy as np 
from PIL import Image 

def create_elliptical_mask(size, center=(0.8, 0.2), radii=(0.25, 0.3), feather=0.25):
    width, height = size 
    x = np.arange(width)
    y = np.arange(height)

    xx,yy = np.meshgrid(x,y) #creates 2d arrays representing every pixel's coords

    cx = center[0]* width
    cy = center[1] * height 

    rx = radii[0] * width
    ry = radii[1] * height 

    distance = np.sqrt(
        ((xx-cx)/rx) ** 2 +
        ((yy-cy)/ry) ** 2
    ) #normalizing the center 

    transition = np.clip(
        (1+feather - distance) / feather, 
        0, 
        1
    )

    mask = transition ** 2 * (3-2 * transition)
    mask = (mask * 255).astype(np.uint8)

    return Image.fromarray(mask, mode="L")
