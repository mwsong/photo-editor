

EFFECT_FIELDS = {
    "displacement": [
        ("amount", "float", 32.0, 0, 200, 1),
        ("scale", "float", 32.0, 3, 500, 1),
        ("direction", "choice", "both", ["both", "horizontal", "vertical"]),
        ("localized", "bool", True),
    ],
    "halftone": [
        ("spacing", "int", 10, 2, 100, 1),
        ("max_radius", "float", 3.2, 0.5, 50, 0.1),
        ("color", "json", [18, 28, 30]),
        ("opacity", "int", 180, 0, 255, 1),
        ("angle_degrees", "float", 0.0, -180, 180, 1),
    ],
    "rotated": [
        ("fragment_count", "int", 20, 0, 2000, 1),
        ("cluster_count", "int", 4, 1, 100, 1),
        ("min_fragment_fraction", "json", [0.0025, 0.0025]),
        ("max_fragment_fraction", "json", [0.07, 0.07]),
        ("cluster_spread", "float", 0.065, 0, 0.5, 0.005),
        ("displacement", "float", 0.045, 0, 0.5, 0.005),
        ("centers", "json", None),
        ("opacity", "int", 245, 0, 255, 1),
    ],
    "glitch": [
        ("fragment_count", "int", 20, 0, 2000, 1),
        ("cluster_count", "int", 4, 1, 100, 1),
        ("min_fragment_fraction", "json", [0.0025, 0.0025]),
        ("max_fragment_fraction", "json", [0.07, 0.06]),
        ("cluster_spread", "float", 0.065, 0, 0.5, 0.005),
        ("displacement", "float", 0.045, 0, 0.5, 0.005),
        ("centers", "json", None),
        ("opacity", "int", 245, 0, 255, 1),
    ],
    "concentric": [
        ("centers", "json", None),
        ("cluster_count", "int", 5, 1, 7, 1),
        ("rings_per_cluster", "json", [17, 35]),
        ("radius_range", "json", [40, 97]),
        ("spacing_range", "json", [7, 12]),
        ("color", "json", [255, 255, 255]),
        ("opacity", "int", 220, 0, 255, 1),
        ("line_width", "int", 2, 1, 30, 1),
        ("distortion", "float", 0.025, 0, 1, 0.005),
        ("cluster_spread", "float", 0.025, 0, 0.5, 0.005),
    ],
    "organic": [
        ("centers", "json", None),
        ("circle_count", "int", 75, 0, 2000, 1),
        ("min_radius", "float", 22.0, 1, 500, 1),
        ("max_radius", "float", 90.0, 1, 800, 1),
        ("colors", "json", None),
        ("outline_color", "json", [35, 35, 35]),
        ("outline_width", "float", 1.0, 0, 30, 0.5),
        ("dot_color", "json", [35, 35, 35]),
        ("dot_radius", "float", 2.0, 0, 50, 0.5),
        ("opacity", "int", 245, 0, 255, 1),
        ("spread", "float", 0.055, 0, 0.5, 0.005),
        ("scale", "float", 1.0, 0.05, 10, 0.05),
        ("crosshair_probability", "float", 0.35, 0, 1, 0.01),
        ("crosshair_color", "json", [35, 35, 35]),
        ("crosshair_width", "int", 1, 1, 30, 1),
        ("crosshair_length", "float", 1.35, 0, 10, 0.05),
    ],
}

LAYER_DEFAULTS = {
    "displacement": (True, 0.82, "normal"),
    "halftone": (True, 0.48, "color_dodge"),
    "rotated": (True, 1.0, "normal"),
    "glitch": (True, 0.95, "normal"),
    "concentric": (True, 1.0, "difference"),
    "organic": (True, 1.0, "difference"),
}

BLEND_MODES = ["normal", "multiply", "screen", "difference", "color_dodge", "add"]

SEED_DEFAULTS = {
    "displacement": 9,
    "halftone": 42,
    "rotated": 7,
    "glitch": 8,
    "concentric": 3,
    "organic": 12,
}