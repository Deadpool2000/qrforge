"""URL QR code input form."""

from __future__ import annotations

from urllib.parse import urlparse

from PyQt6.QtWidgets import QLabel, QLineEdit, QVBoxLayout, QWidget

from qr_generator.core.payloads import build_url_payload

from .base_form import BaseQRForm


class URLForm(BaseQRForm):
    """Form for website and link QR codes."""

    def __init__(self, parent: QWidget | None = None) -> None:
        super().__init__(parent)
        layout = QVBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(12)

        title = QLabel("Website URL")
        title.setObjectName("sectionTitle")
        layout.addWidget(title)

        subtitle = QLabel("Enter any website or landing page link to encode into your QR code.")
        subtitle.setObjectName("hintLabel")
        subtitle.setWordWrap(True)
        layout.addWidget(subtitle)

        self.url_input = QLineEdit(self)
        self.url_input.setPlaceholderText("https://example.com")
        self.url_input.textChanged.connect(self.changed.emit)
        layout.addWidget(self.make_field_block("Destination URL", self.url_input, required=True))

        tip = QLabel("Tip: If you omit https://, it will be added automatically.")
        tip.setObjectName("hintLabel")
        layout.addWidget(tip)
        layout.addStretch(1)

    def build_payload(self) -> str:
        return build_url_payload(self.url_input.text())

    def suggested_filename(self) -> str:
        raw = self.url_input.text().strip()
        if not raw:
            return "url_qr"
        parsed = urlparse(raw if "://" in raw else f"https://{raw}")
        host = parsed.netloc.replace("www.", "").replace(".", "_")
        return f"{host}_qr" if host else "url_qr"

    def clear(self) -> None:
        self.url_input.clear()
