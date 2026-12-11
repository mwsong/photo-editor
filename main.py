from pathlib import Path
from PIL import Image

from engine.compositor import composite_effects
from engine.masks import create_full_mask, create_elliptical_mask
from effects.concentric import generate_concentric
from effects.displacement import generate_displacement
from effects.glitch import generate_glitch
from effects.halftone import generate_halftone
from effects.organic import generate_organic
from effects.vectors import generate_vectors


ROOT = Path(__file__).resolve().parent
INPUT_PATH = ROOT / "assets" / "test_images" / "IMG_9221.jpeg"
EXPORT_DIR = ROOT / "exports"
EXPORT_DIR.mkdir(exist_ok=True)

if not INPUT_PATH.exists():
    raise FileNotFoundError(
        f"Couldn't find the test photo at:\\n{INPUT_PATH}\\n"
        "Put a JPG named test.jpg in assets/test_images, or change INPUT_PATH in main.py."
    )

photo = Image.open(INPUT_PATH).convert("RGB")
size = photo.size
full_mask = create_full_mask(size)  # white = effect visible everywhere

# --- Generate each effect independently ---
organic = generate_organic(
    size,
    circle_count=75,
    min_radius=10,
    max_radius=30,
    spread=0.055,
    opacity=245,
    seed=12,
)

concentric = generate_concentric(
    size,
    center=(0.78, 0.22),
    base_radius=18,
    ring_count=12,
    spacing=7,
    color=(65, 155, 148),
    opacity=190,
    seed=3,
)

vectors = generate_vectors(
    size,
    path_count=24,
    color=(205, 225, 220),
    opacity=165,
    line_width=1,
    seed=5,
)

glitch = generate_glitch(
    photo,
    fragment_count=35,
    fragment_size=(24, 18),
    max_displacement=65,
    opacity=230,
    seed=7,
)

halftone = generate_halftone(
    photo,
    spacing=10,
    max_radius=3.2,
    color=(18, 28, 30),
    opacity=180,
    angle_degrees=0,
)

# Displacement is a transformed copy of the photo, not a transparent drawing.
displaced_photo = generate_displacement(
    photo,
    amount=5,
    scale=65,
    direction="both",
    seed=9,
)

# --- Save individual previews so you can judge each effect separately ---
organic.save(EXPORT_DIR / "test_organic.png")
concentric.save(EXPORT_DIR / "test_concentric.png")
vectors.save(EXPORT_DIR / "test_vectors.png")
glitch.save(EXPORT_DIR / "test_glitch.png")
halftone.save(EXPORT_DIR / "test_halftone.png")
displaced_photo.save(EXPORT_DIR / "test_displacement.png")

# --- Composite: order matters; later layers appear on top ---
# Start with the photo, then apply a subtle displaced-photo blend, then graphics.
result = composite_effects(
    photo,
    [
        {
            "layer": displaced_photo,
            "mask": create_elliptical_mask(
                size, center=(0.50, 0.50), radii=(0.48, 0.48), feather=0.35
            ),
            "opacity": 0.35,
            "blend_mode": "normal",
        },
        {"layer": halftone, "mask": full_mask, "opacity": 0.55, "blend_mode": "normal"},
        {"layer": glitch, "mask": full_mask, "opacity": 0.85, "blend_mode": "normal"},
        {"layer": concentric, "mask": full_mask, "opacity": 1.0, "blend_mode": "normal"},
        {"layer": vectors, "mask": full_mask, "opacity": 0.9, "blend_mode": "normal"},
        {"layer": organic, "mask": full_mask, "opacity": 1.0, "blend_mode": "normal"},
    ],
)

result.convert("RGB").save(EXPORT_DIR / "full_experiment.jpg", quality=95)
print("Rendering complete.")
print(f"Input: {INPUT_PATH}")
print(f"Exports: {EXPORT_DIR}")
