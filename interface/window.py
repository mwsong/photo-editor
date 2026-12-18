"""
builds interface 
"""
from __future__ import annotations

import json
from pathlib import Path

from PIL import Image, ImageQt
from PySide6.QtCore import Qt, QTimer
from PySide6.QtGui import QAction, QPixmap
from PySide6.QtWidgets import (
    QApplication, QCheckBox, QComboBox, QDoubleSpinBox, QFileDialog,
    QFormLayout, QHBoxLayout, QLabel, QLineEdit, QMainWindow, QMessageBox,
    QPushButton, QScrollArea, QSpinBox, QSplitter, QVBoxLayout, QWidget,
)

from engine.compositor import composite_effects
from engine.masks import create_full_mask, create_elliptical_mask
from effects.concentric import generate_concentric
from effects.displacement import generate_displacement
from effects.glitch import generate_glitch
from effects.halftone import generate_halftone
from effects.organic import generate_organic


EFFECT_FIELDS = {
    "Displacement": [
        ("amount", "float", 32.0, 0, 200, 1),
        ("scale", "float", 32.0, 3, 500, 1),
        ("direction", "choice", "both", ["both", "horizontal", "vertical"]),
        ("localized", "bool", True), ("seed", "int", 9, 0, 999999, 1),
        ("mask_center", "json", [0.52, 0.52]),
        ("mask_radii", "json", [0.48, 0.48]),
        ("mask_feather", "float", 0.55, 0.001, 2, 0.01),
    ],
    "Halftone": [
        ("spacing", "int", 10, 2, 100, 1),
        ("max_radius", "float", 3.2, 0.5, 50, 0.1),
        ("color", "json", [18, 28, 30]),
        ("opacity", "int", 180, 0, 255, 1),
        ("angle_degrees", "float", 0.0, -180, 180, 1),
    ],
    "Glitch": [
        ("fragment_count", "int", 90, 0, 2000, 1),
        ("cluster_count", "int", 4, 1, 100, 1),
        ("min_fragment_fraction", "json", [0.025, 0.025]),
        ("max_fragment_fraction", "json", [0.18, 0.14]),
        ("cluster_spread", "float", 0.065, 0, 0.5, 0.005),
        ("displacement", "float", 0.045, 0, 0.5, 0.005),
        ("centers", "json", None),
        ("opacity", "int", 245, 0, 255, 1),
        ("seed", "int", 7, 0, 999999, 1),
    ],
    "Concentric": [
        ("centers", "json", None),
        ("cluster_count", "int", 5, 1, 7, 1),
        ("rings_per_cluster", "json", [10, 17]),
        ("radius_range", "json", [40, 97]),
        ("spacing_range", "json", [7, 12]),
        ("color", "json", [65, 155, 148]),
        ("opacity", "int", 220, 0, 255, 1),
        ("line_width", "int", 2, 1, 30, 1),
        ("distortion", "float", 0.025, 0, 1, 0.005),
        ("cluster_spread", "float", 0.025, 0, 0.5, 0.005),
        ("seed", "int", 3, 0, 999999, 1),
    ],
    "Organic 1": [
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
        ("seed", "int", 12, 0, 999999, 1),
    ],
    "Organic 2": [
        ("centers", "json", None),
        ("circle_count", "int", 75, 0, 2000, 1),
        ("min_radius", "float", 22.0, 1, 500, 1),
        ("max_radius", "float", 55.0, 1, 800, 1),
        ("colors", "json", None),
        ("outline_color", "json", [35, 35, 35]),
        ("outline_width", "float", 1.0, 0, 30, 0.5),
        ("dot_color", "json", [35, 35, 35]),
        ("dot_radius", "float", 2.0, 0, 50, 0.5),
        ("opacity", "int", 220, 0, 255, 1),
        ("spread", "float", 0.08, 0, 0.5, 0.005),
        ("scale", "float", 1.0, 0.05, 10, 0.05),
        ("crosshair_probability", "float", 0.35, 0, 1, 0.01),
        ("crosshair_color", "json", [35, 35, 35]),
        ("crosshair_width", "int", 1, 1, 30, 1),
        ("crosshair_length", "float", 1.35, 0, 10, 0.05),
        ("seed", "int", 32, 0, 999999, 1),
    ],
}

LAYER_DEFAULTS = {
    "Displacement": (True, 0.82, "normal"),
    "Halftone": (True, 0.48, "color_dodge"),
    "Glitch": (True, 0.95, "normal"),
    "Concentric": (True, 1.0, "difference"),
    "Organic 2": (True, 1.0, "difference"),
    "Organic 1": (True, 1.0, "difference"),
}
BLEND_MODES = ["normal", "multiply", "screen", "difference", "color_dodge", "add"]


class EffectPanel(QWidget):
    def __init__(self, name, fields, layer_default, on_change):
        super().__init__()
        self.name = name
        self.controls = {}
        self.enabled = QCheckBox("Enabled")
        self.enabled.setChecked(layer_default[0])
        self.opacity = QDoubleSpinBox()
        self.opacity.setRange(0, 1)
        self.opacity.setSingleStep(0.05)
        self.opacity.setDecimals(2)
        self.opacity.setValue(layer_default[1])
        self.blend = QComboBox()
        self.blend.addItems(BLEND_MODES)
        self.blend.setCurrentText(layer_default[2])

        outer = QVBoxLayout(self)
        top = QHBoxLayout()
        top.addWidget(self.enabled)
        top.addWidget(QLabel("Layer opacity"))
        top.addWidget(self.opacity)
        top.addWidget(QLabel("Blend"))
        top.addWidget(self.blend)
        outer.addLayout(top)
        form = QFormLayout()
        for spec in fields:
            name_, kind, default, *limits = spec
            if kind == "int":
                widget = QSpinBox()
                widget.setRange(limits[0], limits[1])
                widget.setSingleStep(limits[2])
                widget.setValue(default)
            elif kind == "float":
                widget = QDoubleSpinBox()
                widget.setRange(limits[0], limits[1])
                widget.setSingleStep(limits[2])
                widget.setDecimals(4)
                widget.setValue(default)
            elif kind == "choice":
                widget = QComboBox()
                widget.addItems(limits[0])
                widget.setCurrentText(default)
            elif kind == "bool":
                widget = QCheckBox()
                widget.setChecked(default)
            else:
                widget = QLineEdit(json.dumps(default))
                widget.setPlaceholderText("JSON value; null uses the effect default")
            self.controls[name_] = (kind, widget)
            form.addRow(name_, widget)
            if kind in ("int", "float"):
                widget.valueChanged.connect(on_change)
            elif kind == "choice":
                widget.currentTextChanged.connect(on_change)
            elif kind == "bool":
                widget.stateChanged.connect(on_change)
            else:
                widget.editingFinished.connect(on_change)
        outer.addLayout(form)
        for widget in (self.enabled, self.opacity, self.blend):
            if isinstance(widget, QCheckBox):
                widget.stateChanged.connect(on_change)
            elif isinstance(widget, QComboBox):
                widget.currentTextChanged.connect(on_change)
            else:
                widget.valueChanged.connect(on_change)

    def parameters(self):
        result = {}
        for key, (kind, widget) in self.controls.items():
            if kind in ("int", "float"):
                result[key] = widget.value()
            elif kind == "choice":
                result[key] = widget.currentText()
            elif kind == "bool":
                result[key] = widget.isChecked()
            else:
                raw = widget.text().strip()
                try:
                    result[key] = json.loads(raw) if raw else None
                except json.JSONDecodeError as exc:
                    raise ValueError(f"{self.name}.{key}: invalid JSON ({exc.msg})") from exc
        return result


class EditorWindow(QMainWindow):
    def __init__(self, initial_image: Path):
        super().__init__()
        self.setWindowTitle("Photo Intervention — Effect Studio")
        self.resize(1500, 950)
        self.photo = Image.open(initial_image).convert("RGB")
        self.input_path = initial_image
        self.panels = {}
        self._last_result = None
        self._render_timer = QTimer(self)
        self._render_timer.setSingleShot(True)
        self._render_timer.setInterval(180)
        self._render_timer.timeout.connect(self.render_preview)

        root = QWidget()
        layout = QVBoxLayout(root)
        toolbar = QHBoxLayout()
        open_button = QPushButton("Open photo…")
        open_button.clicked.connect(self.open_photo)
        save_button = QPushButton("Export image…")
        save_button.clicked.connect(self.export_image)
        reset_button = QPushButton("Reset parameters")
        reset_button.clicked.connect(self.reset_parameters)
        render_button = QPushButton("Render now")
        render_button.clicked.connect(self.render_preview)
        for button in (open_button, save_button, reset_button, render_button):
            toolbar.addWidget(button)
        toolbar.addStretch()
        self.status = QLabel("Ready")
        toolbar.addWidget(self.status)
        layout.addLayout(toolbar)

        splitter = QSplitter(Qt.Horizontal)
        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        settings = QWidget()
        settings_layout = QVBoxLayout(settings)
        intro = QLabel("Adjust any generator parameter, then tune how each layer is composited. Changes preview automatically.")
        intro.setWordWrap(True)
        settings_layout.addWidget(intro)
        for name, fields in EFFECT_FIELDS.items():
            panel = EffectPanel(name, fields, LAYER_DEFAULTS[name], self.schedule_render)
            self.panels[name] = panel
            settings_layout.addWidget(panel)
            line = QWidget()
            line.setFixedHeight(1)
            settings_layout.addWidget(line)
        settings_layout.addStretch()
        scroll.setWidget(settings)
        self.preview = QLabel("Preview")
        self.preview.setAlignment(Qt.AlignCenter)
        self.preview.setMinimumSize(500, 400)
        self.preview.setStyleSheet("background: #202020; color: #ddd;")
        splitter.addWidget(scroll)
        splitter.addWidget(self.preview)
        splitter.setSizes([520, 980])
        layout.addWidget(splitter)
        self.setCentralWidget(root)

        self.render_preview()

    def schedule_render(self, *_):
        self._render_timer.start()

    def current_result(self):
        size = self.photo.size
        full_mask = create_full_mask(size)
        params = {name: panel.parameters() for name, panel in self.panels.items()}

        displacement_params = params["Displacement"].copy()
        mask_center = displacement_params.pop("mask_center")
        mask_radii = displacement_params.pop("mask_radii")
        mask_feather = displacement_params.pop("mask_feather")
        displaced = generate_displacement(self.photo, **displacement_params)
        displacement_mask = create_elliptical_mask(
            size, center=mask_center, radii=mask_radii, feather=mask_feather
        )
        generated = {
            "Displacement": displaced,
            "Halftone": generate_halftone(self.photo, **params["Halftone"]),
            "Glitch": generate_glitch(self.photo, **params["Glitch"]),
            "Concentric": generate_concentric(size, **params["Concentric"]),
            "Organic 2": generate_organic(size, **params["Organic 2"]),
            "Organic 1": generate_organic(size, **params["Organic 1"]),
        }
        effects = []
        for name in ("Displacement", "Halftone", "Glitch", "Concentric", "Organic 2", "Organic 1"):
            panel = self.panels[name]
            if not panel.enabled.isChecked():
                continue
            effects.append({
                "layer": generated[name],
                "mask": displacement_mask if name == "Displacement" else full_mask,
                "opacity": panel.opacity.value(),
                "blend_mode": panel.blend.currentText(),
            })
        return composite_effects(self.photo, effects)

    def render_preview(self):
        try:
            result = self.current_result()
            self._last_result = result
            preview = result.copy()
            preview.thumbnail((1200, 900), Image.Resampling.LANCZOS)
            rgba = preview.convert("RGBA")
            qimage = ImageQt.ImageQt(rgba)
            self.preview.setPixmap(QPixmap.fromImage(qimage))
            self.status.setText(f"Preview: {self.photo.width} × {self.photo.height}")
        except Exception as exc:
            self.status.setText("Could not render — check parameter values")
            QMessageBox.warning(self, "Render error", str(exc))

    def open_photo(self):
        path, _ = QFileDialog.getOpenFileName(self, "Open photo", "", "Images (*.png *.jpg *.jpeg *.webp *.tif *.tiff)")
        if path:
            try:
                self.photo = Image.open(path).convert("RGB")
                self.input_path = Path(path)
                self.render_preview()
            except Exception as exc:
                QMessageBox.critical(self, "Open error", str(exc))

    def export_image(self):
        if self._last_result is None:
            self.render_preview()
        if self._last_result is None:
            return
        path, selected = QFileDialog.getSaveFileName(self, "Export image", "edited.png", "PNG (*.png);;JPEG (*.jpg *.jpeg)")
        if path:
            try:
                output = self._last_result
                if path.lower().endswith((".jpg", ".jpeg")):
                    output.convert("RGB").save(path, quality=95)
                else:
                    output.save(path)
                self.status.setText(f"Exported: {Path(path).name}")
            except Exception as exc:
                QMessageBox.critical(self, "Export error", str(exc))

    def reset_parameters(self):
        for name, panel in self.panels.items():
            defaults = {spec[0]: spec[2] for spec in EFFECT_FIELDS[name]}
            for key, (kind, widget) in panel.controls.items():
                value = defaults[key]
                if kind in ("int", "float"):
                    widget.setValue(value)
                elif kind == "choice":
                    widget.setCurrentText(value)
                elif kind == "bool":
                    widget.setChecked(value)
                else:
                    widget.setText(json.dumps(value))
            enabled, opacity, blend = LAYER_DEFAULTS[name]
            panel.enabled.setChecked(enabled)
            panel.opacity.setValue(opacity)
            panel.blend.setCurrentText(blend)
        self.render_preview()
