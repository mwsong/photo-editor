from PIL import Image
from .renderer import blend_images


def composite_effects(base_image, effects):
    result = base_image.convert("RGBA")
    for index, item in enumerate(effects):
        if "layer" not in item:
            raise ValueError(f"effect #{index + 1} missing layer reface.")
        result = blend_images(
            result,
            item["layer"],
            mask=item.get("mask"),
            opacity=item.get("opacity", 1.0),
            blend_mode=item.get("blend_mode", "normal"),
        )
    return result
