"""Contact (vCard 3.0) QR code input form."""

from __future__ import annotations

from PyQt6.QtCore import Qt
from PyQt6.QtWidgets import (
    QFrame,
    QGridLayout,
    QHBoxLayout,
    QLabel,
    QLineEdit,
    QPushButton,
    QVBoxLayout,
    QWidget,
)

from qr_generator.core.models import ContactData
from qr_generator.core.payloads import build_contact_payload

from .base_form import BaseQRForm


class ContactForm(BaseQRForm):
    """Form matching all vCard contact fields with dynamic URL/Website/Social rows."""

    def __init__(self, parent: QWidget | None = None) -> None:
        super().__init__(parent)
        self._url_rows: list[tuple[QWidget, QLineEdit]] = []

        root = QVBoxLayout(self)
        root.setContentsMargins(0, 0, 0, 0)
        root.setSpacing(10)

        header_row = QHBoxLayout()
        title_box = QVBoxLayout()
        title_box.setSpacing(2)

        title = QLabel("Share contact details easily")
        title.setObjectName("sectionTitle")
        title_box.addWidget(title)

        req_note = QLabel("<span style='color:#dc2626;'>*</span> Indicates required field")
        req_note.setObjectName("hintLabel")
        title_box.addWidget(req_note)
        header_row.addLayout(title_box, 1)

        # Mini live contact card preview matching the design reference.
        badge = QFrame(self)
        badge.setObjectName("contactBadge")
        badge_layout = QHBoxLayout(badge)
        badge_layout.setContentsMargins(10, 8, 12, 8)
        badge_layout.setSpacing(10)

        self.initials_label = QLabel("JD", badge)
        self.initials_label.setObjectName("contactInitials")
        self.initials_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.initials_label.setFixedSize(46, 46)
        badge_layout.addWidget(self.initials_label)

        badge_text = QVBoxLayout()
        badge_text.setSpacing(1)
        self.badge_name = QLabel("John Doe", badge)
        self.badge_name.setStyleSheet("font-weight: 700; color: #0f172a;")
        self.badge_title = QLabel("Your Title", badge)
        self.badge_title.setObjectName("hintLabel")
        self.badge_org = QLabel("Your Organization", badge)
        self.badge_org.setObjectName("hintLabel")
        badge_text.addWidget(self.badge_name)
        badge_text.addWidget(self.badge_title)
        badge_text.addWidget(self.badge_org)
        badge_layout.addLayout(badge_text)
        header_row.addWidget(badge)
        root.addLayout(header_row)

        grid = QGridLayout()
        grid.setHorizontalSpacing(12)
        grid.setVerticalSpacing(6)

        self.first_name_input = QLineEdit(self)
        self.first_name_input.setPlaceholderText("John")
        self.last_name_input = QLineEdit(self)
        self.last_name_input.setPlaceholderText("Doe")
        self.prefix_input = QLineEdit(self)
        self.prefix_input.setPlaceholderText("Mr. / Dr.")
        self.organization_input = QLineEdit(self)
        self.organization_input.setPlaceholderText("Acme Corp")
        self.job_title_input = QLineEdit(self)
        self.job_title_input.setPlaceholderText("Software Engineer")
        self.email_input = QLineEdit(self)
        self.email_input.setPlaceholderText("john@example.com")
        self.phone_input = QLineEdit(self)
        self.phone_input.setPlaceholderText("+1 555 010 2000")
        self.mobile_phone_input = QLineEdit(self)
        self.mobile_phone_input.setPlaceholderText("+1 555 010 3000")
        self.fax_input = QLineEdit(self)
        self.fax_input.setPlaceholderText("+1 555 010 4000")
        self.street_input = QLineEdit(self)
        self.street_input.setPlaceholderText("123 Main Street")
        self.city_input = QLineEdit(self)
        self.city_input.setPlaceholderText("San Francisco")
        self.region_input = QLineEdit(self)
        self.region_input.setPlaceholderText("CA")
        self.postcode_input = QLineEdit(self)
        self.postcode_input.setPlaceholderText("94105")
        self.country_input = QLineEdit(self)
        self.country_input.setPlaceholderText("United States")

        fields = [
            ("First name", self.first_name_input, True, 0, 0),
            ("Last name", self.last_name_input, False, 0, 1),
            ("Prefix", self.prefix_input, False, 1, 0),
            ("Organization", self.organization_input, False, 1, 1),
            ("Job title", self.job_title_input, False, 2, 0),
            ("Email", self.email_input, False, 2, 1),
            ("Phone", self.phone_input, False, 3, 0),
            ("Mobile phone", self.mobile_phone_input, False, 3, 1),
            ("Fax", self.fax_input, False, 4, 0),
            ("Street", self.street_input, False, 4, 1),
            ("City", self.city_input, False, 5, 0),
            ("Region", self.region_input, False, 5, 1),
            ("Postcode", self.postcode_input, False, 6, 0),
            ("Country", self.country_input, False, 6, 1),
        ]

        for label_text, widget, required, row, col in fields:
            widget.textChanged.connect(self._on_field_changed)
            grid.addWidget(self.make_field_block(label_text, widget, required=required), row, col)

        root.addLayout(grid)

        urls_header = QHBoxLayout()
        urls_label = QLabel("URL / Website / Social")
        urls_label.setObjectName("fieldLabel")
        urls_header.addWidget(urls_label)
        urls_header.addStretch(1)

        self.add_url_btn = QPushButton("+ Add URL", self)
        self.add_url_btn.setObjectName("secondaryButton")
        self.add_url_btn.setToolTip("Add another URL, website, or social link")
        self.add_url_btn.clicked.connect(lambda: self._add_url_row())
        urls_header.addWidget(self.add_url_btn)
        root.addLayout(urls_header)

        self.urls_container = QVBoxLayout()
        self.urls_container.setSpacing(6)
        root.addLayout(self.urls_container)

        self._add_url_row(removable=False)
        root.addStretch(1)

    def _add_url_row(self, removable: bool = True) -> None:
        row_widget = QWidget(self)
        row_layout = QHBoxLayout(row_widget)
        row_layout.setContentsMargins(0, 0, 0, 0)
        row_layout.setSpacing(6)

        line_edit = QLineEdit(row_widget)
        line_edit.setPlaceholderText("https://yourwebsite.com or social profile")
        line_edit.textChanged.connect(self._on_field_changed)
        row_layout.addWidget(line_edit, 1)

        if removable:
            remove_btn = QPushButton("-", row_widget)
            remove_btn.setObjectName("secondaryButton")
            remove_btn.setFixedWidth(34)
            remove_btn.setToolTip("Remove URL")
            remove_btn.clicked.connect(lambda: self._remove_url_row(row_widget))
            row_layout.addWidget(remove_btn)

        self._url_rows.append((row_widget, line_edit))
        self.urls_container.addWidget(row_widget)

    def _remove_url_row(self, target_widget: QWidget) -> None:
        for index, (row_widget, _edit) in enumerate(self._url_rows):
            if row_widget is target_widget:
                self._url_rows.pop(index)
                self.urls_container.removeWidget(row_widget)
                row_widget.deleteLater()
                self.changed.emit()
                break

    def _on_field_changed(self) -> None:
        self._update_badge()
        self.changed.emit()

    def _update_badge(self) -> None:
        first = self.first_name_input.text().strip()
        last = self.last_name_input.text().strip()
        prefix = self.prefix_input.text().strip()
        title = self.job_title_input.text().strip()
        org = self.organization_input.text().strip()

        full_name = " ".join(part for part in (prefix, first, last) if part) or "John Doe"
        initials = ((first[:1] + last[:1]) if (first or last) else "JD").upper()

        self.initials_label.setText(initials)
        self.badge_name.setText(full_name)
        self.badge_title.setText(title or "Your Title")
        self.badge_org.setText(org or "Your Organization")

    def to_contact_data(self) -> ContactData:
        """Collect all current contact form fields into ContactData."""
        return ContactData(
            first_name=self.first_name_input.text(),
            last_name=self.last_name_input.text(),
            prefix=self.prefix_input.text(),
            organization=self.organization_input.text(),
            job_title=self.job_title_input.text(),
            email=self.email_input.text(),
            phone=self.phone_input.text(),
            mobile_phone=self.mobile_phone_input.text(),
            fax=self.fax_input.text(),
            street=self.street_input.text(),
            city=self.city_input.text(),
            region=self.region_input.text(),
            postcode=self.postcode_input.text(),
            country=self.country_input.text(),
            urls=[edit.text() for _row, edit in self._url_rows if edit.text().strip()],
        )

    def build_payload(self) -> str:
        return build_contact_payload(self.to_contact_data())

    def suggested_filename(self) -> str:
        parts = [self.first_name_input.text().strip(), self.last_name_input.text().strip()]
        joined = "_".join(part for part in parts if part)
        return f"{joined}_contact" if joined else "contact_qr"

    def clear(self) -> None:
        for field in (
            self.first_name_input,
            self.last_name_input,
            self.prefix_input,
            self.organization_input,
            self.job_title_input,
            self.email_input,
            self.phone_input,
            self.mobile_phone_input,
            self.fax_input,
            self.street_input,
            self.city_input,
            self.region_input,
            self.postcode_input,
            self.country_input,
        ):
            field.clear()

        while len(self._url_rows) > 1:
            row_widget, _edit = self._url_rows[-1]
            self._remove_url_row(row_widget)
        if self._url_rows:
            self._url_rows[0][1].clear()
        self._update_badge()
