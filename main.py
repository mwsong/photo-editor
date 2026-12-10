
from PIL import Image

from engine.masks import create_elliptical_mask
from engine.renderer import blend_images

from effects.concentric import generate_concentric
from effects.organic import generate_organic
from effects.vectors import generate_vectors
from effects.glitch import generate_glitch


# Load original photograph.
image = Image.open(
    "assets/test_images/IMG_9221.jpeg"
).convert("RGB")

size = image.size


mask = create_elliptical_mask(
    size=size,
    center=(0.80, 0.20),
    radii=(0.25, 0.30),
    feather=0.40
)


concentric = generate_concentric(
    size=size,
    center=(0.80, 0.20),
    base_radius=35,
    ring_count=20,
    spacing=12,
    distortion=0.5,
    seed=42
)


organic = generate_organic(
    size=size,
    centers=[(0.75, 0.25), (0.85, 0.35)],
    circle_count=12,
    min_radius=30,
    max_radius=130,
    distortion=0.35,
    seed=15
)


vectors = generate_vectors(
    size=size,
    start=(0.1, 0.8),
    end=(0.9, 0.2),
    path_count=35,
    curvature=0.15,
    randomness=0.05,
    seed=20
)


glitch = generate_glitch(
    image=image,
    fragment_count=20,
    fragment_size=(30, 30),
    max_displacement=80,
    seed=10
)


result = image.convert("RGBA")

result = blend_images(
    result, concentric, mask,
    opacity=0.8,
    blend_mode="normal"
)

result = blend_images(
    result, organic, mask,
    opacity=0.7,
    blend_mode="difference"
)

result = blend_images(
    result, vectors, mask,
    opacity=0.8,
    blend_mode="normal"
)

result = blend_images(
    result, glitch, mask,
    opacity=0.5,
    blend_mode="normal"
)


# Export.
result.save("exports/second_experiment.png")

print("Rendering complete!")
