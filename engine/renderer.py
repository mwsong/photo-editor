import numpy as np
from PIL import Image


#only has blend mode normal, difference, color_dodge rn
def blend_images(
    base_image,
    effect_layer,
    mask,
    opacity=1.0,
    blend_mode="normal"
):

    base = base_image.convert("RGBA")
    effect = effect_layer.convert("RGBA")
    mask = mask.convert("L")

    if not (
        base.size == effect.size == mask.size
    ):
        raise ValueError("Images should have identical dimensions")

    base_array = np.asarray(base).astype(np.float32) / 255.0
    effect_array = np.asarray(effect).astype(np.float32) / 255.0
    mask_array = np.asarray(mask).astype(np.float32) / 255.0

    base_rgb = base_array[:, :, :3] #select all rows -height, select all cols -width, just 3 channels
    effect_rgb = effect_array[:, :, :3]
    effect_alpha = effect_array[:, :, 3]

    alpha = (
        effect_alpha
        * mask_array
        * np.clip(opacity, 0, 1)
    )#effects own transparency, spatial mask, overall layer opacity

    if blend_mode == "normal":
        blended = effect_rgb
    elif blend_mode == "difference":
        blended = np.abs(base_rgb - effect_rgb)
    elif blend_mode == "color_dodge":
        denominator = 1.0 - effect_rgb
        blended = np.divide(
            base_rgb,
            denominator,
            out=np.ones_like(base_rgb),
            where=denominator > 1e-6
        )
        blended = np.clip(blended, 0, 1)
    else:
        raise ValueError("blend mode doesn't exist yet")

    alpha = alpha[:, :, np.newaxis]

    output_rgb = (
        base_rgb * (1 - alpha)
        + blended * alpha
    )

    output_rgb = np.clip(output_rgb, 0, 1)

    output_array = np.dstack((
        output_rgb,
        base_array[:, :, 3]
    ))

    output_array = (
        output_array * 255
    ).astype(np.uint8)

    return Image.fromarray(output_array, mode="RGBA")


