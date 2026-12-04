"""Plain text QR code input form."""

from __future__ import annotations

from PyQt6.QtWidgets import QHBoxLayout, QLabel, QPlainTextEdit, QVBoxLayout, QWidget

from qr_generator.core.payloads import build_text_payload

from .base_form import BaseQRForm


class TextForm(BaseQRForm):
    """Form for encoding arbitrary plain text."""

    def __init__(self, parent: QWidget | None = None) -> None:
        super().__init__(parent)
        layout = QVBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(12)

        title = QLabel("Plain Text")
        title.setObjectName("sectionTitle")
        layout.addWidget(title)

        subtitle = QLabel("Enter any message, note, coupon code, or text snippet.")
        subtitle.setObjectName("hintLabel")
        subtitle.setWordWrap(True)
        layout.addWidget(subtitle)

        self.text_edit = QPlainTextEdit(self)
        self.text_edit.setPlaceholderText("Write your text here...")
        self.text_edit.setMinimumHeight(170)
        self.text_edit.textChanged.connect(self._on_text_changed)
        layout.addWidget(self.make_field_block("Text Content", self.text_edit, required=True))

        footer = QHBoxLayout()
        self.char_count_label = QLabel("0 characters", self)
        self.char_count_label.setObjectName("hintLabel")
        footer.addWidget(self.char_count_label)
        footer.addStretch(1)
        layout.addLayout(footer)
        layout.addStretch(1)

    def _on_text_changed(self) -> None:
        count = len(self.text_edit.toPlainText())
        self.char_count_label.setText(f"{count} character{'s' if count != 1 else ''}")
        self.changed.emit()

    def build_payload(self) -> str:
        return build_text_payload(self.text_edit.toPlainText())

    def suggested_filename(self) -> str:
        return "text_qr"

    def clear(self) -> None:
        self.text_edit.clear()
