"""
Takes image and shifts pixels around to make image look warped 

"""
import cv2
import numpy as np
from PIL import Image


def generate_displacement(
    image, amount=28.0, scale=28.0, direction="both",
    localized=True, seed=42,
):
    """
    Args:
        image: image lol
        amount: how strongly pixels get displaced(shifted)
        scale: how large/small distortion patterns are 
        direction: are pixels shifted horizontally, vertically, or both 
        localized: wehther distortion is concentrated in certain areas
        seed: makes random distortion reproducible 
    """
    source = np.asarray(image.convert("RGB")) #convert image to numpy array (RGB or RGBA), convert (PIL)
    height, width = source.shape[:2] #shape is row, col, channels. :2 is first 2
    rng = np.random.default_rng(seed)

    #helper function to create a map of numbers for the whole image. pos = move, neg = mov opposit, zero = don't move this pixel
    #generates smaller random grid -> then enlarges it 
    def smooth_field(divisor):
        """
        field is grid of numbers 

        Args: 
            divisor: determines size of initial random grid (larger = smaller grid broader distortion)
        """
        sw = max(3, int(width / divisor)) #smooth field width
        sh = max(3, int(height / divisor)) #smooth field heihgt, cuts down random val generating to smaller area (dealing w areas of distortion not singular pixel by pixel)
        field = rng.normal(0, 1, (sh, sw)).astype(np.float32) #grid of random numbers, but we want it to still be bell shaped dist, more organic for visual noise
        #retain spacial structure
        return cv2.resize(field, (width, height), interpolation=cv2.INTER_CUBIC) #resizes field back to the whole image, pixel by pixel (open cv )

    #78% broad distortion + finer distortion
    #dx = horizontal dislacement
    dx = smooth_field(scale) * 0.78 + smooth_field(max(5, scale/3)) * 0.22
    #dy = vertical displacement
    dy = smooth_field(scale) * 0.78 + smooth_field(max(5, scale/3)) * 0.22
    #normalize both, divide field by standard deviation 
    dx /= max(float(dx.std()), 1e-6)
    dy /= max(float(dy.std()), 1e-6)

    if direction == "horizontal":
        dy[:] = 0
    elif direction == "vertical":
        dx[:] = 0
    elif direction != "both":
        raise ValueError("direction must be 'both', 'horizontal', or 'vertical'.")

    #concentrate distortion in certain areas
    if localized:
        #xx,yy orig coordinates 
        yy, xx = np.mgrid[0:height, 0:width].astype(np.float32) #np.mgrid gives x,y coords of every pixel
        strength = np.zeros((height, width), dtype=np.float32) + 0.12 
        spots = [(0.25, 0.30), (0.70, 0.25), (0.48, 0.68), (0.82, 0.78)]
        for ax, ay in spots:
            rx, ry = width*0.22, height*0.24
            blob = np.exp(-(((xx-ax*width)/rx)**2 + ((yy-ay*height)/ry)**2)*2.0)#smooth falloff from center of each spot, center val = 1, outside values approach 0
            strength = np.maximum(strength, blob)
        dx *= strength
        dy *= strength

    yy, xx = np.mgrid[0:height, 0:width].astype(np.float32)
    map_x = xx + dx * amount
    map_y = yy + dy * amount
    moved = cv2.remap(source, map_x, map_y, interpolation=cv2.INTER_LINEAR,
                      borderMode=cv2.BORDER_REFLECT)
    return Image.fromarray(np.dstack((moved, np.full((height, width), 255, np.uint8))),
                           mode="RGBA")
