from .settings import EFFECT_FIELDS, LAYER_DEFAULTS, SEED_DEFAULTS

from engine.compositor import composite_effects

from effects.concentric import generate_concentric
from effects.displacement import generate_displacement
from effects.glitch import generate_glitch
from effects.halftone import generate_halftone
from effects.organic import generate_organic
from effects.rotated import generate_rotated

GENERATORS = {
    "displacement": generate_displacement, 
    "halftone": generate_halftone, 
    "glitch": generate_glitch, 
    "concentric": generate_concentric, 
    "organic": generate_organic, 
    "rotated": generate_rotated
}

def render_image(photo, settings):
    effects = []
    for name, generator in GENERATORS.items():
        layer_settings = settings.get(name, {})
        enabled = layer_settings.get(
            "enabled", LAYER_DEFAULTS[name][0]
        )

        if not enabled:
            continue
        params = {
            spec[0]: spec[2]
            for spec in EFFECT_FIELDS[name]
        }

        if name in SEED_DEFAULTS:
            params["seed"] = int(
            layer_settings.get("seed", SEED_DEFAULTS[name])
        )

        if name in ("concentric", "organic"):
            layer = generator(photo.size, **params)
        else:
            layer = generator(photo, **params)

        effects.append({
            "layer": layer, 
            "opacity": float(layer_settings.get("opacity", LAYER_DEFAULTS[name][1]))/100,
            "blend_mode": layer_settings.get("blend_mode", LAYER_DEFAULTS[name][2]),
        })
    return composite_effects(photo, effects)