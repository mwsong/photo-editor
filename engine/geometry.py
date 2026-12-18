"""
helper functions for spatial coords, geometry 
"""
import numpy as np

#convert normalized coords to actual pixel coords 
def normalized_to_pixel(point, size):
    #point: normal coords 
    #size: size of image 
    width, height = size
    return point[0] * width, point[1] * height

#keeps coords inside image bounds, optional margin from edge
def clamp_point(point, size, margin=0):
    #point: coords 
    #size: size of image/bounds
    #margin: optional margin to clip off
    width, height = size
    x = float(np.clip(point[0], margin, max(margin, width - 1 - margin)))
    y = float(np.clip(point[1], margin, max(margin, height - 1 - margin)))
    return x, y

#calculates normalized elliptical distance from every pixel to a specified center
def ellipse_distance_grid(size, center=(0.5, 0.5), radii=(0.25, 0.25)):
    #size: size of image 
    #center: center coords 
    #radii: ellipse radii (horizontal radii, vertical radii)

    width, height = size
    yy, xx = np.mgrid[0:height, 0:width]
    cx, cy = center[0] * width, center[1] * height
    rx = max(1.0, radii[0] * width)
    ry = max(1.0, radii[1] * height)
    return np.sqrt(((xx - cx) / rx) ** 2 + ((yy - cy) / ry) ** 2)
