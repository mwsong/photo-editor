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
full_mask = create_full_mask(size)

# 1. ORGANIC: preserve the style; increase circle size only.
organic = generate_organic(
    size,
    circle_count=75,
    min_radius=22,
    max_radius=90,
    spread=0.055,
    opacity=245,
    seed=12,
)

organic2 = generate_organic(
    size,
    circle_count=75,
    min_radius=22,
    max_radius=55,
    spread=0.08,
    opacity=220,
    seed=32,
)

# 2. CONCENTRIC: multiple independent clusters across the photograph.
concentric = generate_concentric(
    size,
    cluster_count=5,
    rings_per_cluster=(10, 17),
    radius_range=(40, 97),
    spacing_range=(7, 12),
    color=(65, 155, 148),
    opacity=220,
    line_width=2,
    seed=3,
)

# Other effects retained for comparison.
vectors = generate_vectors(
    size, path_count=24, color=(205, 225, 220),
    opacity=165, line_width=1, seed=5,
)

# 3. GLITCH: dense groups of varied-size fragments.
glitch = generate_glitch(
    photo,
    fragment_count=90,
    cluster_count=4,
    min_fragment_fraction=(0.025, 0.025),
    max_fragment_fraction=(0.18, 0.14),
    cluster_spread=0.065,
    displacement=0.045,
    opacity=245,
    seed=7,
)

halftone = generate_halftone(
    photo, spacing=10, max_radius=3.2,
    color=(18, 28, 30), opacity=180, angle_degrees=0,
)

# 4. DISPLACEMENT: stronger, localized warping.
displaced_photo = generate_displacement(
    photo,
    amount=32,
    scale=32,
    direction="both",
    localized=True,
    seed=9,
)

# Save individual previews. Transparent effects can be viewed over the photo
# by opening the corresponding *_over_photo.jpg preview as well.
organic.save(EXPORT_DIR / "test_organic.png")
concentric.save(EXPORT_DIR / "test_concentric.png")
vectors.save(EXPORT_DIR / "test_vectors.png")
glitch.save(EXPORT_DIR / "test_glitch.png")
halftone.save(EXPORT_DIR / "test_halftone.png")
displaced_photo.convert("RGB").save(EXPORT_DIR / "test_displacement.jpg", quality=95)

for name, layer in [
    ("organic", organic), ("concentric", concentric),
    ("vectors", vectors), ("glitch", glitch), ("halftone", halftone),
]:
    preview = composite_effects(photo, [
        {"layer": layer, "mask": full_mask, "opacity": 1.0}
    ])
    preview.convert("RGB").save(EXPORT_DIR / f"{name}_over_photo.jpg", quality=94)

# Composite order: displaced image first, then texture and graphic overlays.
# The displacement mask confines the strongest change to broad regions.
displacement_mask = create_elliptical_mask(
    size, center=(0.52, 0.52), radii=(0.48, 0.48), feather=0.55
)
result = composite_effects(
    photo,
    [
        {"layer": displaced_photo, "mask": displacement_mask,
         "opacity": 0.82, "blend_mode": "normal"},
        {"layer": halftone, "mask": full_mask, "opacity": 0.48, "blend_mode": "color_dodge"},
        {"layer": glitch, "mask": full_mask, "opacity": 0.95},
        {"layer": concentric, "mask": full_mask, "opacity": 1.0, "blend_mode": "difference"},
        {"layer": organic2, "mask": full_mask, "opacity": 1.0, "blend_mode": "difference"},
        {"layer": organic, "mask": full_mask, "opacity": 1.0, "blend_mode": "difference"},
    ],
)

result.convert("RGB").save(EXPORT_DIR / "full_experiment.jpg", quality=95)
print("Rendering complete.")
print(f"Input: {INPUT_PATH}")
print(f"Exports: {EXPORT_DIR}")
