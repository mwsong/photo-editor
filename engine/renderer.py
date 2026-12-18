"""
combines base image with an effect layer and a mask 
"""
import numpy as np
from PIL import Image


def blend_images(base_image, effect_layer, mask=None, opacity=1.0, blend_mode="difference"):
    """
    Args:
        base_image: base image duh 
        effect_layer:... yk lol
        mask: for the effect layer before compositing onto base image
        opacity: visibility of effect 
        blend_mode: how the layer is composited to the base image 
    """
    base = base_image.convert("RGBA")
    effect = effect_layer.convert("RGBA")

    if base.size != effect.size:
        raise ValueError(f"images sizes too different: base={base.size}, effect={effect.size}")

    if mask is None:
        mask = Image.new("L", base.size, 255)
    else:
        mask = mask.convert("L")
        if mask.size != base.size:
            raise ValueError("images and mask need same size")

    b = np.asarray(base).astype(np.float32) / 255.0
    e = np.asarray(effect).astype(np.float32) / 255.0
    m = np.asarray(mask).astype(np.float32) / 255.0

    base_rgb, effect_rgb = b[:, :, :3], e[:, :, :3]

    if blend_mode == "normal":
        blended = effect_rgb
    elif blend_mode == "multiply":
        blended = base_rgb * effect_rgb
    elif blend_mode == "screen":
        blended = 1.0 - (1.0 - base_rgb) * (1.0 - effect_rgb)
    elif blend_mode == "difference":
        blended = np.abs(base_rgb - effect_rgb)
    elif blend_mode == "color_dodge":
        denominator = 1.0 - effect_rgb
        blended = np.divide(
            base_rgb, denominator, out=np.ones_like(base_rgb), where=denominator > 1e-6
        )
        blended = np.clip(blended, 0.0, 1.0)
    elif blend_mode == "add":
        blended = np.clip(base_rgb + effect_rgb, 0.0, 1.0)
    else:
        raise ValueError(f"{blend_mode} doesn't exist yet :/")

    alpha = e[:, :, 3] * m * float(np.clip(opacity, 0.0, 1.0))
    out_rgb = base_rgb * (1.0 - alpha[:, :, None]) + blended * alpha[:, :, None]
    out = np.dstack((np.clip(out_rgb, 0, 1), b[:, :, 3]))
    return Image.fromarray(np.uint8(out * 255), mode="RGBA")
