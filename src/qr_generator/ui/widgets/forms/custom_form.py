"""Custom QR code input form with raw payload and structured templates."""

from __future__ import annotations

from PyQt6.QtWidgets import (
    QCheckBox,
    QComboBox,
    QHBoxLayout,
    QLabel,
    QLineEdit,
    QPlainTextEdit,
    QStackedWidget,
    QVBoxLayout,
    QWidget,
)

from qr_generator.core.models import CustomData, CustomTemplate
from qr_generator.core.payloads import build_custom_payload

from .base_form import BaseQRForm

_TEMPLATE_OPTIONS: tuple[tuple[CustomTemplate, str], ...] = (
    (CustomTemplate.RAW, "Custom Raw Data / URI"),
    (CustomTemplate.WIFI, "Wi-Fi Network (WIFI:)"),
    (CustomTemplate.EMAIL, "Email Message (mailto:)"),
    (CustomTemplate.SMS, "SMS Message (SMSTO:)"),
    (CustomTemplate.GEO, "Geo Location (geo:)"),
)


class CustomForm(BaseQRForm):
    """Flexible custom QR input supporting raw payloads and structured URI templates."""

    def __init__(self, parent: QWidget | None = None) -> None:
        super().__init__(parent)
        root = QVBoxLayout(self)
        root.setContentsMargins(0, 0, 0, 0)
        root.setSpacing(12)

        title = QLabel("Custom QR Payload")
        title.setObjectName("sectionTitle")
        root.addWidget(title)

        subtitle = QLabel(
            "Encode any custom payload (JSON, deep link, UPI, custom URI) or pick a structured template."
        )
        subtitle.setObjectName("hintLabel")
        subtitle.setWordWrap(True)
        root.addWidget(subtitle)

        self.template_combo = QComboBox(self)
        for template, label in _TEMPLATE_OPTIONS:
            self.template_combo.addItem(label, template)
        self.template_combo.currentIndexChanged.connect(self._on_template_changed)
        root.addWidget(self.make_field_block("Payload Mode", self.template_combo))

        self.stack = QStackedWidget(self)
        root.addWidget(self.stack)

        self._build_raw_page()
        self._build_wifi_page()
        self._build_email_page()
        self._build_sms_page()
        self._build_geo_page()

        root.addStretch(1)

    def _build_raw_page(self) -> None:
        page = QWidget(self)
        layout = QVBoxLayout(page)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(8)

        self.raw_edit = QPlainTextEdit(page)
        self.raw_edit.setPlaceholderText("Enter raw string, JSON, custom URI scheme (e.g. myapp://open?id=42)...")
        self.raw_edit.setMinimumHeight(150)
        self.raw_edit.textChanged.connect(self.changed.emit)
        layout.addWidget(self.make_field_block("Raw Payload", self.raw_edit, required=True))
        self.stack.addWidget(page)

    def _build_wifi_page(self) -> None:
        page = QWidget(self)
        layout = QVBoxLayout(page)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(10)

        self.wifi_ssid = QLineEdit(page)
        self.wifi_ssid.setPlaceholderText("MyHomeWiFi")
        self.wifi_ssid.textChanged.connect(self.changed.emit)
        layout.addWidget(self.make_field_block("Network Name (SSID)", self.wifi_ssid, required=True))

        row = QHBoxLayout()
        row.setSpacing(10)

        self.wifi_security = QComboBox(page)
        self.wifi_security.addItems(["WPA", "WEP", "nopass"])
        self.wifi_security.currentTextChanged.connect(self._on_wifi_security_changed)
        row.addWidget(self.make_field_block("Security", self.wifi_security), 1)

        self.wifi_password = QLineEdit(page)
        self.wifi_password.setPlaceholderText("Network password")
        self.wifi_password.textChanged.connect(self.changed.emit)
        row.addWidget(self.make_field_block("Password", self.wifi_password), 2)
        layout.addLayout(row)

        self.wifi_hidden = QCheckBox("Hidden SSID", page)
        self.wifi_hidden.toggled.connect(self.changed.emit)
        layout.addWidget(self.wifi_hidden)

        self.stack.addWidget(page)

    def _build_email_page(self) -> None:
        page = QWidget(self)
        layout = QVBoxLayout(page)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(10)

        self.email_to = QLineEdit(page)
        self.email_to.setPlaceholderText("hello@example.com")
        self.email_to.textChanged.connect(self.changed.emit)
        layout.addWidget(self.make_field_block("Recipient Email", self.email_to, required=True))

        self.email_subject = QLineEdit(page)
        self.email_subject.setPlaceholderText("Subject line")
        self.email_subject.textChanged.connect(self.changed.emit)
        layout.addWidget(self.make_field_block("Subject", self.email_subject))

        self.email_body = QPlainTextEdit(page)
        self.email_body.setPlaceholderText("Optional email message body...")
        self.email_body.setMaximumHeight(90)
        self.email_body.textChanged.connect(self.changed.emit)
        layout.addWidget(self.make_field_block("Body", self.email_body))

        self.stack.addWidget(page)

    def _build_sms_page(self) -> None:
        page = QWidget(self)
        layout = QVBoxLayout(page)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(10)

        self.sms_number = QLineEdit(page)
        self.sms_number.setPlaceholderText("+1 555 123 4567")
        self.sms_number.textChanged.connect(self.changed.emit)
        layout.addWidget(self.make_field_block("Recipient Phone", self.sms_number, required=True))

        self.sms_message = QPlainTextEdit(page)
        self.sms_message.setPlaceholderText("Prefilled SMS message...")
        self.sms_message.setMaximumHeight(100)
        self.sms_message.textChanged.connect(self.changed.emit)
        layout.addWidget(self.make_field_block("Message", self.sms_message))

        self.stack.addWidget(page)

    def _build_geo_page(self) -> None:
        page = QWidget(self)
        layout = QVBoxLayout(page)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(10)

        row = QHBoxLayout()
        row.setSpacing(10)

        self.geo_lat = QLineEdit(page)
        self.geo_lat.setPlaceholderText("37.7749")
        self.geo_lat.textChanged.connect(self.changed.emit)
        row.addWidget(self.make_field_block("Latitude", self.geo_lat, required=True))

        self.geo_lon = QLineEdit(page)
        self.geo_lon.setPlaceholderText("-122.4194")
        self.geo_lon.textChanged.connect(self.changed.emit)
        row.addWidget(self.make_field_block("Longitude", self.geo_lon, required=True))

        layout.addLayout(row)
        self.stack.addWidget(page)

    def _on_template_changed(self, index: int) -> None:
        self.stack.setCurrentIndex(index)
        self.changed.emit()

    def _on_wifi_security_changed(self, text: str) -> None:
        self.wifi_password.setEnabled(text.lower() != "nopass")
        self.changed.emit()

    def current_template(self) -> CustomTemplate:
        data = self.template_combo.currentData()
        return data if isinstance(data, CustomTemplate) else CustomTemplate.RAW

    def to_custom_data(self) -> CustomData:
        return CustomData(
            template=self.current_template(),
            raw_text=self.raw_edit.toPlainText(),
            wifi_ssid=self.wifi_ssid.text(),
            wifi_password=self.wifi_password.text(),
            wifi_security=self.wifi_security.currentText(),
            wifi_hidden=self.wifi_hidden.isChecked(),
            email_to=self.email_to.text(),
            email_subject=self.email_subject.text(),
            email_body=self.email_body.toPlainText(),
            sms_number=self.sms_number.text(),
            sms_message=self.sms_message.toPlainText(),
            geo_lat=self.geo_lat.text(),
            geo_lon=self.geo_lon.text(),
        )

    def build_payload(self) -> str:
        return build_custom_payload(self.to_custom_data())

    def suggested_filename(self) -> str:
        template = self.current_template()
        if template == CustomTemplate.WIFI and self.wifi_ssid.text().strip():
            return f"wifi_{self.wifi_ssid.text().strip()}"
        return f"{template.value}_qr"

    def clear(self) -> None:
        self.raw_edit.clear()
        self.wifi_ssid.clear()
        self.wifi_password.clear()
        self.wifi_hidden.setChecked(False)
        self.email_to.clear()
        self.email_subject.clear()
        self.email_body.clear()
        self.sms_number.clear()
        self.sms_message.clear()
        self.geo_lat.clear()
        self.geo_lon.clear()
