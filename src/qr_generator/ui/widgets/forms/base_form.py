"""Abstract base widget for QR content input forms."""

from __future__ import annotations

from PyQt6.QtCore import pyqtSignal
from PyQt6.QtWidgets import QLabel, QVBoxLayout, QWidget


class BaseQRForm(QWidget):
    """Common interface shared by all QR type input forms."""

    changed = pyqtSignal()

    def __init__(self, parent: QWidget | None = None) -> None:
        super().__init__(parent)

    def build_payload(self) -> str:
        """Validate inputs and return the encoded QR payload string."""
        raise NotImplementedError

    def suggested_filename(self) -> str:
        """Return a sensible default output filename stem."""
        return "qr_code"

    def clear(self) -> None:
        """Reset all input fields in the form."""
        raise NotImplementedError

    @staticmethod
    def make_field_block(label_text: str, widget: QWidget, required: bool = False) -> QWidget:
        """Create a stacked label + input widget block."""
        container = QWidget()
        layout = QVBoxLayout(container)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(4)

        display_label = f"{label_text} <span style='color:#dc2626;'>*</span>" if required else label_text
        label = QLabel(display_label)
        label.setObjectName("fieldLabel")
        layout.addWidget(label)
        layout.addWidget(widget)
        return container
