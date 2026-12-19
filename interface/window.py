"""
builds interface 
"""
from __future__ import annotations

from pathlib import Path

from PIL import Image, ImageQt
from PySide6.QtCore import Qt, QTimer 
from PySide6.QtGui import QPixmap
from PySide6.QtWidgets import (
    QCheckBox, QFileDialog, QHBoxLayout, QLabel, QMainWindow, QMessageBox,
    QPushButton, QScrollArea, QSplitter, QVBoxLayout, QWidget, QSlider,
)

from engine.compositor import composite_effects
from effects.concentric import generate_concentric
from effects.displacement import generate_displacement
from effects.glitch import generate_glitch
from effects.halftone import generate_halftone
from effects.organic import generate_organic
from effects.rotated import generate_rotated

from .settings import EFFECT_FIELDS, LAYER_DEFAULTS, BLEND_MODES

GENERATORS = {
    "displacement": generate_displacement, 
    "halftone": generate_halftone, 
    "rotated": generate_rotated,
    "glitch": generate_glitch,  
    "concentric": generate_concentric, 
    "organic": generate_organic, 
}

class EffectPanel(QWidget):
    def __init__(self, name, layer_default, on_change, on_seed_change):
        """
        Args: 
            name: effect's name 
            layer_default: default params for that layer like opacity/blend
            on_change: call when opacity, blend, enabled status changes -> recomposite
            on_seed_change: when seed changes -> regenerates entire effect layer then recomposite
        """
        super().__init__() 
        self.name = name
        self.enabled = QCheckBox(f"{self.name}:enabled")
        self.enabled.setChecked(layer_default[0]) #layer defaults

        #oacity slider
        self.opacity = QSlider(Qt.Horizontal)
        self.opacity.setRange(0, 100)
        self.opacity.setValue(round(layer_default[1] * 100))

        #blend mode slider
        self.blend = QSlider(Qt.Horizontal)
        self.blend.setRange(0, len(BLEND_MODES) -1)
        self.blend.setValue(BLEND_MODES.index(layer_default[2]))
        self.blend_label = QLabel(layer_default[2])

        #seed slider 
        self.seed = QSlider(Qt.Horizontal)
        self.seed.setRange(0,9999)
        self.seed.setValue(42)

        #layout
        outer = QVBoxLayout(self)
        outer.addWidget(self.enabled)
        outer.addWidget(QLabel("opacity"))
        outer.addWidget(self.opacity)

        outer.addWidget(QLabel("blend mode"))
        outer.addWidget(self.blend)
        outer.addWidget(self.blend_label)

        outer.addWidget(QLabel("seed"))
        outer.addWidget(self.seed)

        self.enabled.stateChanged.connect(on_change)
        self.opacity.valueChanged.connect(on_change)
        self.seed.valueChanged.connect(lambda value: on_seed_change(self.name))
        self.blend.valueChanged.connect(self.update_blend)
        self.on_change = on_change 

    #updates the blend mode duh
    def update_blend(self, index):
        self.blend_label.setText(BLEND_MODES[index])
        self.on_change()

    def parameters(self):
        return {
            "seed": self.seed.value()
        }

    def opacity_value(self):
        return self.opacity.value()/ 100

    def blend_mode(self):
        return BLEND_MODES[self.blend.value()]


class EditorWindow(QMainWindow):
    def __init__(self, initial_image: Path):
        super().__init__()
        self.setWindowTitle("lalala :p")
        self.resize(1500, 950)

        self.photo = Image.open(initial_image).convert("RGB")
        self.input_path = initial_image
        
        self.panels = {}
        self._last_result = None
        self._layer_cache = {}

        self._render_timer = QTimer(self)
        self._render_timer.setSingleShot(True)
        self._render_timer.setInterval(180)
        self._render_timer.timeout.connect(self.render_preview)

        root = QWidget()
        layout = QVBoxLayout(root)
        toolbar = QHBoxLayout()
        open_button = QPushButton("open photo")
        open_button.clicked.connect(self.open_photo)
        save_button = QPushButton("export")
        save_button.clicked.connect(self.export_image)
        reset_button = QPushButton("reset")
        reset_button.clicked.connect(self.reset_parameters)
        render_button = QPushButton("render")
        render_button.clicked.connect(self.render_preview)
        
        for button in (open_button, save_button, reset_button, render_button):
            toolbar.addWidget(button)
        toolbar.addStretch()
        self.status = QLabel("ready")
        toolbar.addWidget(self.status)
        layout.addLayout(toolbar)

        splitter = QSplitter(Qt.Horizontal)
        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        settings = QWidget()
        settings_layout = QVBoxLayout(settings)
        
        intro = QLabel("enable effects: adjust opacity, blend mode, and seed")
        intro.setWordWrap(True)
        settings_layout.addWidget(intro)
        for name in EFFECT_FIELDS:
            panel = EffectPanel(name, LAYER_DEFAULTS[name], self.schedule_render, self.regenerate_effect)
            self.panels[name] = panel
            settings_layout.addWidget(panel)

            line = QWidget()
            line.setFixedHeight(1)
            settings_layout.addWidget(line)
        settings_layout.addStretch()
        scroll.setWidget(settings)

        self.preview = QLabel("preview")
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

    def get_layer(self, name, generate_function, *args, **kwargs):
        seed = self.panels[name].seed.value()

        if name in self._layer_cache:
            cached_seed, cached_image = self._layer_cache[name]
            if cached_seed == seed:
                return cached_image

        image = generate_function(*args, seed=seed, **kwargs)
        self._layer_cache[name] = (seed, image)
        return image 

    def regenerate_effect(self, name):
        self._layer_cache.pop(name, None)
        self.schedule_render()

    def current_result(self):
        params = {
            name: {spec[0]: spec[2] for spec in EFFECT_FIELDS[name]}
            for name in self.panels
        }
        effects = []
        for name, generator in GENERATORS.items():
            panel = self.panels[name]
            if not panel.enabled.isChecked():
                continue

            if name in ("organic", "concentric"):
                args = (self.photo.size,)
            else: 
                args = (self.photo,)

            layer = self.get_layer(name, generator, *args, **params[name])
            
            effects.append({
                "layer": layer,
                "opacity": panel.opacity_value(),
                "blend_mode": panel.blend_mode(),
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
            self.status.setText(f"preview: {self.photo.width} × {self.photo.height}")
        except Exception as exc:
            self.status.setText("could not render :/")
            QMessageBox.warning(self, "render error", str(exc))

    def open_photo(self):
        path, _ = QFileDialog.getOpenFileName(self, "open photo", "", "images (*.png *.jpg *.jpeg *.webp *.tif *.tiff)")
        if path:
            try:
                self.photo = Image.open(path).convert("RGB")
                self.input_path = Path(path)
                self._layer_cache.clear()
                self.render_preview()
            except Exception as exc:
                QMessageBox.critical(self, "open error", str(exc))

    def export_image(self):
        if self._last_result is None:
            self.render_preview()
        if self._last_result is None:
            return
        path, selected = QFileDialog.getSaveFileName(self, "export image", "untitled.png", "PNG (*.png);;JPEG (*.jpg *.jpeg)")
        if path:
            try:
                output = self._last_result
                if path.lower().endswith((".jpg", ".jpeg")):
                    output.convert("RGB").save(path, quality=95)
                else:
                    output.save(path)
                self.status.setText(f"exported: {Path(path).name}")
            except Exception as exc:
                QMessageBox.critical(self, "export error", str(exc))

    def reset_parameters(self):
        for name, panel in self.panels.items():
            enabled, opacity, blend = LAYER_DEFAULTS[name]

            panel.enabled.setChecked(enabled)
            panel.opacity.setValue(round(opacity * 100))
            panel.blend.setValue(BLEND_MODES.index(blend))
            panel.seed.setValue(42)

        self.render_preview()
