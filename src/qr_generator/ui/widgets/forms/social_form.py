"""Social media QR code input form."""

from __future__ import annotations

from PyQt6.QtWidgets import (
    QButtonGroup,
    QHBoxLayout,
    QLabel,
    QLineEdit,
    QPushButton,
    QVBoxLayout,
    QWidget,
)

from qr_generator.core.models import SOCIAL_PLATFORMS, SocialPlatform, SocialPlatformInfo
from qr_generator.core.payloads import build_social_payload

from .base_form import BaseQRForm


class SocialForm(BaseQRForm):
    """Form with platform selector matching Facebook, YouTube, Instagram, WhatsApp, X, LinkedIn, Snapchat, TikTok, and Spotify."""

    def __init__(self, parent: QWidget | None = None) -> None:
        super().__init__(parent)
        self._group = QButtonGroup(self)
        self._group.setExclusive(True)
        self._buttons: dict[SocialPlatform, QPushButton] = {}
        self._info_map: dict[SocialPlatform, SocialPlatformInfo] = {
            item.platform: item for item in SOCIAL_PLATFORMS
        }
        self._current_platform = SocialPlatform.FACEBOOK

        layout = QVBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(14)

        title = QLabel("Easily share any social link")
        title.setObjectName("sectionTitle")
        layout.addWidget(title)

        platforms_row = QHBoxLayout()
        platforms_row.setSpacing(8)
        for index, info in enumerate(SOCIAL_PLATFORMS):
            btn = QPushButton(info.short_label, self)
            btn.setObjectName("socialButton")
            btn.setCheckable(True)
            btn.setToolTip(info.name)
            btn.setStyleSheet(f"QPushButton#socialButton {{ color: {info.accent_color}; }}")
            self._group.addButton(btn, index)
            self._buttons[info.platform] = btn
            platforms_row.addWidget(btn)
            btn.clicked.connect(lambda _checked, p=info.platform: self.select_platform(p))

        platforms_row.addStretch(1)
        layout.addLayout(platforms_row)

        self.input_label = QLabel(self)
        self.input_label.setObjectName("fieldLabel")
        layout.addWidget(self.input_label)

        self.social_input = QLineEdit(self)
        self.social_input.textChanged.connect(self.changed.emit)
        layout.addWidget(self.social_input)

        self.example_hint = QLabel(self)
        self.example_hint.setObjectName("hintLabel")
        layout.addWidget(self.example_hint)

        handle_tip = QLabel("Tip: Paste a full profile URL or just type your username/handle.")
        handle_tip.setObjectName("hintLabel")
        layout.addWidget(handle_tip)
        layout.addStretch(1)

        self._buttons[self._current_platform].setChecked(True)
        self._refresh_platform_labels()

    def select_platform(self, platform: SocialPlatform) -> None:
        """Activate a social platform and update the input prompt."""
        self._current_platform = platform
        self._buttons[platform].setChecked(True)
        self._refresh_platform_labels()
        self.changed.emit()

    def current_platform(self) -> SocialPlatform:
        """Return the active SocialPlatform."""
        return self._current_platform

    def _refresh_platform_labels(self) -> None:
        info = self._info_map[self._current_platform]
        self.input_label.setText(f"Enter your {info.name} URL")
        self.social_input.setPlaceholderText(f"Try something like {info.placeholder}")
        self.example_hint.setText(f"Platform: {info.name}  •  Example: {info.placeholder}")

    def build_payload(self) -> str:
        return build_social_payload(self._current_platform, self.social_input.text())

    def suggested_filename(self) -> str:
        return f"{self._current_platform.value}_social_qr"

    def clear(self) -> None:
        self.social_input.clear()
