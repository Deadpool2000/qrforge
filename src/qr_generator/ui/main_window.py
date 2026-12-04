"""Main application window for QR Code Studio."""

from __future__ import annotations

from pathlib import Path

from PyQt6.QtCore import Qt
from PyQt6.QtWidgets import (
    QFrame,
    QHBoxLayout,
    QLabel,
    QMainWindow,
    QPushButton,
    QScrollArea,
    QStackedWidget,
    QVBoxLayout,
    QWidget,
)

from qr_generator.config import APP_NAME, APP_VERSION
from qr_generator.core.generator import generate_qr_image, save_qr_code
from qr_generator.core.models import QRType
from qr_generator.core.payloads import PayloadValidationError
from qr_generator.ui.widgets.forms import (
    BaseQRForm,
    ContactForm,
    CustomForm,
    PhoneForm,
    SocialForm,
    TextForm,
    URLForm,
)
from qr_generator.ui.widgets.preview_panel import PreviewPanel
from qr_generator.ui.widgets.type_selector import TypeSelector


class MainWindow(QMainWindow):
    """Primary desktop window coordinating QR forms, live preview, and file export."""

    def __init__(self, parent: QWidget | None = None) -> None:
        super().__init__(parent)
        self.setWindowTitle(f"{APP_NAME} v{APP_VERSION}")
        self.resize(1180, 660)
        self.setMinimumSize(940, 580)

        central = QWidget(self)
        central.setObjectName("centralWidget")
        self.setCentralWidget(central)

        root = QVBoxLayout(central)
        root.setContentsMargins(0, 0, 0, 0)
        root.setSpacing(0)

        # Header bar
        header = QFrame(central)
        header.setObjectName("headerBar")
        header_layout = QHBoxLayout(header)
        header_layout.setContentsMargins(18, 9, 18, 9)

        title_col = QVBoxLayout()
        title_col.setSpacing(2)
        title_label = QLabel(APP_NAME, header)
        title_label.setObjectName("appTitle")
        subtitle_label = QLabel(
            "Generate high-resolution QR codes for URLs, Contacts, Socials, Text, Phone, and Custom payloads",
            header,
        )
        subtitle_label.setObjectName("appSubtitle")
        title_col.addWidget(title_label)
        title_col.addWidget(subtitle_label)
        header_layout.addLayout(title_col, 1)

        self.clear_btn = QPushButton("Reset Current Form", header)
        self.clear_btn.setObjectName("secondaryButton")
        self.clear_btn.clicked.connect(self._reset_current_form)
        header_layout.addWidget(self.clear_btn)
        root.addWidget(header)

        # Body content
        body = QWidget(central)
        body_layout = QVBoxLayout(body)
        body_layout.setContentsMargins(14, 10, 14, 10)
        body_layout.setSpacing(10)

        self.type_selector = TypeSelector(body)
        self.type_selector.type_changed.connect(self._on_type_changed)
        body_layout.addWidget(self.type_selector)

        content_row = QHBoxLayout()
        content_row.setSpacing(14)

        # Left card: scrollable input form stack
        form_card = QFrame(body)
        form_card.setObjectName("card")
        form_card_layout = QVBoxLayout(form_card)
        form_card_layout.setContentsMargins(4, 4, 4, 4)

        scroll = QScrollArea(form_card)
        scroll.setWidgetResizable(True)
        scroll.setHorizontalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAlwaysOff)

        scroll_inner = QWidget(scroll)
        scroll_inner.setObjectName("formScrollContent")
        scroll_layout = QVBoxLayout(scroll_inner)
        scroll_layout.setContentsMargins(14, 12, 14, 12)

        self.form_stack = QStackedWidget(scroll_inner)
        self._forms: dict[QRType, BaseQRForm] = {
            QRType.URL: URLForm(self.form_stack),
            QRType.CONTACT: ContactForm(self.form_stack),
            QRType.SOCIAL: SocialForm(self.form_stack),
            QRType.PLAIN_TEXT: TextForm(self.form_stack),
            QRType.PHONE: PhoneForm(self.form_stack),
            QRType.CUSTOM: CustomForm(self.form_stack),
        }

        self._type_indices: dict[QRType, int] = {}
        for qr_type, form in self._forms.items():
            idx = self.form_stack.addWidget(form)
            self._type_indices[qr_type] = idx
            form.changed.connect(self.refresh_preview)

        scroll_layout.addWidget(self.form_stack)
        scroll.setWidget(scroll_inner)
        form_card_layout.addWidget(scroll)

        content_row.addWidget(form_card, 3)

        # Right card: live preview & export controls
        self.preview_panel = PreviewPanel(body)
        self.preview_panel.setMinimumWidth(450)
        self.preview_panel.setMaximumWidth(540)
        self.preview_panel.config_changed.connect(self.refresh_preview)
        self.preview_panel.save_requested.connect(self.save_current_qr)
        self.preview_panel.auto_name_requested.connect(self._apply_suggested_filename)
        content_row.addWidget(self.preview_panel, 2)

        body_layout.addLayout(content_row, 1)
        root.addWidget(body, 1)

        self.statusBar().showMessage("Ready — Output folder: Output/")
        self._on_type_changed(QRType.URL)

    def current_form(self) -> BaseQRForm:
        """Return the currently active QR form widget."""
        qr_type = self.type_selector.current_type()
        return self._forms[qr_type]

    def _on_type_changed(self, qr_type: QRType) -> None:
        self.form_stack.setCurrentIndex(self._type_indices[qr_type])
        self.preview_panel.clear_banner()
        self.refresh_preview()

    def _reset_current_form(self) -> None:
        self.current_form().clear()
        self.preview_panel.clear_banner()
        self.refresh_preview()

    def _apply_suggested_filename(self) -> None:
        suggested = self.current_form().suggested_filename()
        self.preview_panel.set_filename(suggested)

    def refresh_preview(self) -> None:
        """Rebuild the payload from the active form and update the live preview."""
        form = self.current_form()
        try:
            payload = form.build_payload()
            config = self.preview_panel.build_config()
            preview_img = generate_qr_image(payload, config)
        except PayloadValidationError as exc:
            self.preview_panel.show_placeholder(str(exc))
            return
        except ValueError as exc:
            self.preview_panel.show_placeholder(str(exc))
            return

        self.preview_panel.clear_banner()
        self.preview_panel.show_qr_preview(preview_img)

    def save_current_qr(self) -> Path | None:
        """Validate inputs, generate the QR image, and save it to the Output folder."""
        form = self.current_form()
        try:
            payload = form.build_payload()
        except PayloadValidationError as exc:
            self.preview_panel.show_error(str(exc))
            self.statusBar().showMessage(f"Validation error: {exc}")
            return None

        config = self.preview_panel.build_config()
        try:
            saved_path = save_qr_code(payload, config)
        except Exception as exc:
            self.preview_panel.show_error(f"Failed to save QR code: {exc}")
            self.statusBar().showMessage(f"Save failed: {exc}")
            return None

        self.preview_panel.show_success(f"Saved: {saved_path}")
        self.statusBar().showMessage(f"QR code saved to {saved_path}")
        return saved_path
