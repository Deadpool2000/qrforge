"""QR type selector bar widget."""

from __future__ import annotations

from PyQt6.QtCore import pyqtSignal
from PyQt6.QtWidgets import QButtonGroup, QHBoxLayout, QPushButton, QWidget

from qr_generator.core.models import QRType

_TYPE_ITEMS: tuple[tuple[QRType, str], ...] = (
    (QRType.URL, "URL"),
    (QRType.CONTACT, "Contact"),
    (QRType.SOCIAL, "Social"),
    (QRType.PLAIN_TEXT, "Plain Text"),
    (QRType.PHONE, "Phone"),
    (QRType.CUSTOM, "Custom"),
)


class TypeSelector(QWidget):
    """Horizontal tab-like selector for choosing the active QR code type."""

    type_changed = pyqtSignal(object)

    def __init__(self, parent: QWidget | None = None) -> None:
        super().__init__(parent)
        self._group = QButtonGroup(self)
        self._group.setExclusive(True)
        self._buttons: dict[QRType, QPushButton] = {}

        layout = QHBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(8)

        for index, (qr_type, label) in enumerate(_TYPE_ITEMS):
            button = QPushButton(label, self)
            button.setObjectName("typeButton")
            button.setCheckable(True)
            button.setMinimumHeight(34)
            self._group.addButton(button, index)
            self._buttons[qr_type] = button
            layout.addWidget(button)
            button.clicked.connect(lambda _checked, qt=qr_type: self.type_changed.emit(qt))

        layout.addStretch(1)
        self._buttons[QRType.URL].setChecked(True)

    def current_type(self) -> QRType:
        """Return the currently selected QRType."""
        for qr_type, button in self._buttons.items():
            if button.isChecked():
                return qr_type
        return QRType.URL

    def set_current_type(self, qr_type: QRType) -> None:
        """Programmatically select a QRType."""
        button = self._buttons[qr_type]
        if not button.isChecked():
            button.setChecked(True)
            self.type_changed.emit(qr_type)
