
import json
from PIL import Image
from interface.web_renderer import render_image


def render_file():
    photo = Image.open("/input.png").convert("RGB")
    with open("/settings.json", "r") as file:
        settings = json.load(file)
    result = render_image(photo, settings)
    result.save("/output.png", format="PNG")
