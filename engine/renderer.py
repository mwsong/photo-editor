import numpy as np
from PIL import Image


def blend_images(base_image, effect_layer, mask=None, opacity=1.0, blend_mode="normal"):
    """
    Blend an RGBA effect layer over a photo.
    Supported modes: normal, multiply, screen, difference, color_dodge, add.
    The mask is grayscale: black hides the effect; white reveals it.
    """
    base = base_image.convert("RGBA")
    effect = effect_layer.convert("RGBA")

    if base.size != effect.size:
        raise ValueError(f"Image sizes differ: base={base.size}, effect={effect.size}")

    if mask is None:
        mask = Image.new("L", base.size, 255)
    else:
        mask = mask.convert("L")
        if mask.size != base.size:
            raise ValueError("Mask must have the same dimensions as the images.")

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
        raise ValueError(f"Unsupported blend mode: {blend_mode}")

    alpha = e[:, :, 3] * m * float(np.clip(opacity, 0.0, 1.0))
    out_rgb = base_rgb * (1.0 - alpha[:, :, None]) + blended * alpha[:, :, None]
    out = np.dstack((np.clip(out_rgb, 0, 1), b[:, :, 3]))
    return Image.fromarray(np.uint8(out * 255), mode="RGBA")
