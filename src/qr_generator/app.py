"""Application entrypoint and stylesheet loader."""

from __future__ import annotations

import sys

from PyQt6.QtGui import QColor, QPalette
from PyQt6.QtWidgets import QApplication

from qr_generator.config import APP_NAME, DEFAULT_OUTPUT_DIR, STYLESHEET_PATH
from qr_generator.ui.main_window import MainWindow


def _build_light_palette() -> QPalette:
    """Create an explicit light palette so host dark themes do not bleed through."""
    palette = QPalette()
    palette.setColor(QPalette.ColorRole.Window, QColor("#f3f5f9"))
    palette.setColor(QPalette.ColorRole.WindowText, QColor("#0f172a"))
    palette.setColor(QPalette.ColorRole.Base, QColor("#ffffff"))
    palette.setColor(QPalette.ColorRole.AlternateBase, QColor("#f8fafc"))
    palette.setColor(QPalette.ColorRole.Text, QColor("#0f172a"))
    palette.setColor(QPalette.ColorRole.Button, QColor("#f1f5f9"))
    palette.setColor(QPalette.ColorRole.ButtonText, QColor("#0f172a"))
    palette.setColor(QPalette.ColorRole.PlaceholderText, QColor("#94a3b8"))
    palette.setColor(QPalette.ColorRole.Highlight, QColor("#10b981"))
    palette.setColor(QPalette.ColorRole.HighlightedText, QColor("#ffffff"))
    return palette


def load_stylesheet() -> str:
    """Read the QSS theme stylesheet if available."""
    if STYLESHEET_PATH.exists():
        return STYLESHEET_PATH.read_text(encoding="utf-8")
    return ""


def create_application(argv: list[str] | None = None) -> tuple[QApplication, MainWindow]:
    """Initialize QApplication, ensure Output folder exists, and build MainWindow."""
    DEFAULT_OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
    app = QApplication(argv if argv is not None else sys.argv)
    app.setStyle("Fusion")
    app.setPalette(_build_light_palette())
    app.setApplicationName(APP_NAME)
    stylesheet = load_stylesheet()
    if stylesheet:
        app.setStyleSheet(stylesheet)

    window = MainWindow()
    screen = app.primaryScreen()
    if screen is not None:
        avail = screen.availableGeometry()
        target_w = min(window.width(), max(940, avail.width() - 40))
        target_h = min(window.height(), max(600, avail.height() - 40))
        window.resize(target_w, target_h)
    return app, window


def main() -> int:
    """Launch the QR Code Studio desktop application."""
    app, window = create_application()
    window.show()
    return app.exec()
