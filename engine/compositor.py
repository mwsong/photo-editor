from PIL import Image
from .renderer import blend_images


def composite_effects(base_image, effects):
    """
    Apply effects in order.

    Each effect is a dictionary with:
      layer: required RGBA PIL image
      mask: optional grayscale PIL image
      opacity: optional 0..1 value (default 1)
      blend_mode: optional renderer mode (default "normal")
    """
    result = base_image.convert("RGBA")
    for index, item in enumerate(effects):
        if "layer" not in item:
            raise ValueError(f"Effect #{index + 1} is missing its 'layer'.")
        result = blend_images(
            result,
            item["layer"],
            mask=item.get("mask"),
            opacity=item.get("opacity", 1.0),
            blend_mode=item.get("blend_mode", "normal"),
        )
    return result
