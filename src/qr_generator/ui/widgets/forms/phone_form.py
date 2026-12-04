"""Phone number QR code input form."""

from __future__ import annotations

import re

from PyQt6.QtWidgets import QLabel, QLineEdit, QVBoxLayout, QWidget

from qr_generator.core.payloads import build_phone_payload

from .base_form import BaseQRForm


class PhoneForm(BaseQRForm):
    """Form for encoding a direct call (tel:) QR code."""

    def __init__(self, parent: QWidget | None = None) -> None:
        super().__init__(parent)
        layout = QVBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(12)

        title = QLabel("Phone Number")
        title.setObjectName("sectionTitle")
        layout.addWidget(title)

        subtitle = QLabel("Scanning this QR code opens the phone dialer ready to call this number.")
        subtitle.setObjectName("hintLabel")
        subtitle.setWordWrap(True)
        layout.addWidget(subtitle)

        self.phone_input = QLineEdit(self)
        self.phone_input.setPlaceholderText("+1 555 123 4567")
        self.phone_input.textChanged.connect(self.changed.emit)
        layout.addWidget(self.make_field_block("Phone Number", self.phone_input, required=True))

        tip = QLabel("Tip: Include the international country code (e.g. +1, +44, +91) for global compatibility.")
        tip.setObjectName("hintLabel")
        tip.setWordWrap(True)
        layout.addWidget(tip)
        layout.addStretch(1)

    def build_payload(self) -> str:
        return build_phone_payload(self.phone_input.text())

    def suggested_filename(self) -> str:
        digits = re.sub(r"[^0-9]", "", self.phone_input.text())
        return f"phone_{digits}" if digits else "phone_qr"

    def clear(self) -> None:
        self.phone_input.clear()
