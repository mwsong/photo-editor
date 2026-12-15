from pathlib import Path
import sys

from PySide6.QtWidgets import QApplication

from interface.window import EditorWindow

ROOT = Path(__file__).resolve().parent
DEFAULT_IMAGE = ROOT / "assets" / "test_images" / "IMG_9221.jpeg"


def main():
    app = QApplication(sys.argv)
    window = EditorWindow(DEFAULT_IMAGE)
    window.show()
    sys.exit(app.exec())


if __name__ == "__main__":
    main()
