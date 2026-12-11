import numpy as np


def normalized_to_pixel(point, size):
    """Convert an (x, y) point in 0..1 coordinates to image pixels."""
    width, height = size
    return point[0] * width, point[1] * height


def clamp_point(point, size, margin=0):
    """Keep a pixel-space point inside the image, with an optional margin."""
    width, height = size
    x = float(np.clip(point[0], margin, max(margin, width - 1 - margin)))
    y = float(np.clip(point[1], margin, max(margin, height - 1 - margin)))
    return x, y


def quadratic_bezier(start, control, end, samples=160):
    """Return sampled x/y coordinates along a quadratic Bezier curve."""
    t = np.linspace(0.0, 1.0, samples)
    x = (1 - t) ** 2 * start[0] + 2 * (1 - t) * t * control[0] + t ** 2 * end[0]
    y = (1 - t) ** 2 * start[1] + 2 * (1 - t) * t * control[1] + t ** 2 * end[1]
    return list(zip(x, y))


def ellipse_distance_grid(size, center=(0.5, 0.5), radii=(0.25, 0.25)):
    """Normalized elliptical distance from every pixel to a normalized center."""
    width, height = size
    yy, xx = np.mgrid[0:height, 0:width]
    cx, cy = center[0] * width, center[1] * height
    rx = max(1.0, radii[0] * width)
    ry = max(1.0, radii[1] * height)
    return np.sqrt(((xx - cx) / rx) ** 2 + ((yy - cy) / ry) ** 2)
