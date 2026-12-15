"""
Draws concentric circles like a spiral. Each group
has multiple rings, but each ring has organic distortions. 

each cluster can have different colors/opacity. 
"""
import numpy as np
from PIL import Image, ImageDraw


def generate_concentric(
    size, centers=None, cluster_count=5, rings_per_cluster=(9, 17),
    radius_range=(22, 62), spacing_range=(6, 12),
    color=(72, 160, 151), opacity=220, line_width=2,
    distortion=0.025, cluster_spread=0.025, seed=42,
):
    """
    Args:
        size: image dims width, height
        centers: cluster positions
        cluster_count: number of clusters
        rings_per_cluster: min/max rings per cluster
        radius_range: starting radius of each cluster 
        spacing_range: distance between successive rings 
        color: tuple, base rgb color
        opacity: base transparency/opacity 
        line_width: thickness of ring lines
        distortion: strength of irregularity 
        cluster_speed: displacement for how much center of each cluster is away from intended pos
        seed: random number generator seed 
    """
    width, height = size #tuple unpacking
    layer = Image.new("RGBA", size, (0, 0, 0, 0)) #mode (red, green, blue, alpha{transp}), size, color
    draw = ImageDraw.Draw(layer) 
    rng = np.random.default_rng(seed) #same sequence of numbers for each seed so each effect is more deterministic than pure random
    
    #default centers (just random numbers) kinda spread around, decimals so we can normalize by multiplying to size (diff sizes per images)
    if centers is None:
        centers = [
            (0.12, 0.20), (0.48, 0.16), (0.82, 0.22),
            (0.24, 0.57), (0.68, 0.55), (0.88, 0.84), (0.36, 0.88),
        ]
    chosen = [centers[i] for i in rng.choice(
        len(centers), min(max(1, cluster_count), len(centers)), replace=False
    )] #rng.choice(population, number to select, replace), in this case we want like a random number of centers (cluster_count)
    #returns indices, hence list comprehension
    angles = np.linspace(0, 2*np.pi, 300, endpoint=False) #circle is just (cos theta, sin theta) points polar coords
    #linspace(start, stop, num values) evenly spaced numbers between start and end val

    for anchor in chosen:
        cx = anchor[0]*width + rng.normal(0, cluster_spread*width) #center x. normalized + displacement from center (also normalized) rng.normal is normal dist rng.normal(mean, sd, size)
        cy = anchor[1]*height + rng.normal(0, cluster_spread*height) #center y same as above ^ 

        count = int(rng.integers(rings_per_cluster[0], rings_per_cluster[1]+1)) #randon int in range
        #base radius 
        base = float(rng.uniform(*radius_range)) #unpacks tuple into separate args, rng.unfiorm just random float number wthin range
        spacing = float(rng.uniform(*spacing_range))

        #for channel in a root color, add a ranodm int but clip it if its outside 0 or 255 
        new_channels = []
        for c in color:
            adjustment = rng.integers(-18, 19)
            new_value = c + adjustment
            new_value = np.clip(new_value, 0, 255)
            new_channels.append(int(new_value))

        local_color = tuple(new_channels)

        local_alpha = int(np.clip(opacity + rng.integers(-25, 26), 0, 255))

        #i want every ring to distort in the same place so the wave and noise are outside the ring loop
        #normal circle np.sin(angles){our list of angles, nums betwen 0 and 2pi}
        wave = (0.55*np.sin(angles*3)+ 0.30*np.sin(angles*7)) #300 wave vals, np.sin does sin on every angle (we want varying up and down radii)
        noise = rng.normal(0, 0.15, len(angles)) #noise to the angles
        for ring in range(count):
            radius = base + ring*spacing #next radi is base radius + the ring# (eg 1) times the spacing we want between each ring
            #perfect circle x is x=cx + rcos(theta) r is radius. an irregular circle has displacement in the radius
            r = radius * (1 + distortion*(wave+noise)) #r'(theta) = r[1+distortion(wave(theta) + noise(theta))]
            pts = list(zip(cx+r*np.cos(angles), cy+r*np.sin(angles))) #turns radii to coords (again cos(theta), sin(theta))
            #expects line(xy{coords of all points}, fill=color, width)
            draw.line(pts+[pts[0]], fill=(*local_color, local_alpha),
                      width=max(1, int(line_width)))
    return layer
