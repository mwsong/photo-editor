"""
takes base image, collection of effect layers and combines them
"""
from PIL import Image
from .renderer import blend_images


def composite_effects(base_image, effects):
    """
    Args:
        base_image: original image 
        effects: collection of effect configs eg { "layer":glitch_layer, "opacity":0.8, ...}
    """
    result = base_image.convert("RGBA")
    for index, item in enumerate(effects):
        if "layer" not in item:
            raise ValueError(f"effect #{index + 1} missing layer")
        #combines current composition with NEXT effect layer
        result = blend_images(
            result,
            item["layer"],
            mask=item.get("mask"),
            opacity=item.get("opacity", 1.0),
            blend_mode=item.get("blend_mode", "normal"),
        )
    return result
