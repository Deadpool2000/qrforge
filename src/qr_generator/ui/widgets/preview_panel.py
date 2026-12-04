"""Right-hand QR preview, customization, and export panel."""

from __future__ import annotations

from pathlib import Path

from PIL import Image
from PyQt6.QtCore import Qt, QUrl, pyqtSignal
from PyQt6.QtGui import QColor, QDesktopServices, QImage, QPixmap
from PyQt6.QtWidgets import (
    QCheckBox,
    QColorDialog,
    QComboBox,
    QFileDialog,
    QFrame,
    QGridLayout,
    QHBoxLayout,
    QLabel,
    QLineEdit,
    QPushButton,
    QScrollArea,
    QSizePolicy,
    QSpinBox,
    QVBoxLayout,
    QWidget,
)

from qr_generator.config import (
    DEFAULT_BG_COLOR,
    DEFAULT_BORDER,
    DEFAULT_FG_COLOR,
    DEFAULT_OUTPUT_DIR,
    DEFAULT_QR_SIZE,
    MAX_BORDER,
    MAX_QR_SIZE,
    MIN_BORDER,
    MIN_QR_SIZE,
    SIZE_PRESETS,
)
from qr_generator.core.generator import sanitize_filename
from qr_generator.core.models import ErrorCorrection, ImageFormat, QRConfig


def pil_image_to_pixmap(image: Image.Image) -> QPixmap:
    """Convert a PIL RGB image into a detached QPixmap."""
    rgb = image.convert("RGB")
    data = rgb.tobytes("raw", "RGB")
    qimage = QImage(
        data,
        rgb.width,
        rgb.height,
        rgb.width * 3,
        QImage.Format.Format_RGB888,
    )
    return QPixmap.fromImage(qimage.copy())


class PreviewPanel(QFrame):
    """Displays live QR preview along with size, format, and Output folder controls."""

    config_changed = pyqtSignal()
    save_requested = pyqtSignal()
    auto_name_requested = pyqtSignal()

    def __init__(self, parent: QWidget | None = None) -> None:
        super().__init__(parent)
        self.setObjectName("card")
        self._fg_color = DEFAULT_FG_COLOR
        self._bg_color = DEFAULT_BG_COLOR
        self._output_dir = DEFAULT_OUTPUT_DIR
        self._syncing_size = False
        self._last_image: Image.Image | None = None

        outer_layout = QVBoxLayout(self)
        outer_layout.setContentsMargins(12, 10, 12, 10)
        outer_layout.setSpacing(6)

        title = QLabel("Preview & Export", self)
        title.setObjectName("sectionTitle")
        outer_layout.addWidget(title)

        scroll = QScrollArea(self)
        scroll.setWidgetResizable(True)
        scroll.setHorizontalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAlwaysOff)

        scroll_content = QWidget(scroll)
        scroll_content.setObjectName("previewScrollContent")
        layout = QVBoxLayout(scroll_content)
        layout.setContentsMargins(2, 0, 4, 2)
        layout.setSpacing(5)

        # Preview canvas: expands when window is maximized, compacts cleanly on smaller screens
        self.preview_frame = QFrame(scroll_content)
        self.preview_frame.setObjectName("previewFrame")
        self.preview_frame.setMinimumHeight(124)
        self.preview_frame.setMaximumHeight(240)
        self.preview_frame.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Expanding)
        preview_layout = QVBoxLayout(self.preview_frame)
        preview_layout.setContentsMargins(6, 6, 6, 6)

        self.preview_label = QLabel("Fill in the fields to preview your QR code", self.preview_frame)
        self.preview_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.preview_label.setWordWrap(True)
        self.preview_label.setStyleSheet("color: #64748b; font-size: 13px;")
        preview_layout.addWidget(self.preview_label, 1)
        layout.addWidget(self.preview_frame, 1)

        self.status_banner = QLabel(scroll_content)
        self.status_banner.setWordWrap(True)
        self.status_banner.hide()
        layout.addWidget(self.status_banner)

        # Size & Format row
        export_grid = QGridLayout()
        export_grid.setHorizontalSpacing(8)
        export_grid.setVerticalSpacing(3)

        size_preset_label = QLabel("Size Preset", scroll_content)
        size_preset_label.setObjectName("fieldLabel")
        self.size_preset_combo = QComboBox(scroll_content)
        self.size_preset_combo.setMinimumHeight(28)
        for preset in SIZE_PRESETS:
            self.size_preset_combo.addItem(f"{preset} × {preset} px", preset)
        self.size_preset_combo.addItem("Custom", None)
        self.size_preset_combo.setCurrentIndex(SIZE_PRESETS.index(DEFAULT_QR_SIZE))
        self.size_preset_combo.currentIndexChanged.connect(self._on_preset_changed)

        custom_size_label = QLabel("Custom Size (px)", scroll_content)
        custom_size_label.setObjectName("fieldLabel")
        self.size_spin = QSpinBox(scroll_content)
        self.size_spin.setMinimumHeight(28)
        self.size_spin.setRange(MIN_QR_SIZE, MAX_QR_SIZE)
        self.size_spin.setSingleStep(32)
        self.size_spin.setValue(DEFAULT_QR_SIZE)
        self.size_spin.setSuffix(" px")
        self.size_spin.valueChanged.connect(self._on_spin_changed)

        format_label = QLabel("Image Format", scroll_content)
        format_label.setObjectName("fieldLabel")
        self.format_combo = QComboBox(scroll_content)
        self.format_combo.setMinimumHeight(28)
        self.format_combo.addItem("PNG (.png)", ImageFormat.PNG)
        self.format_combo.addItem("JPG (.jpg)", ImageFormat.JPG)
        self.format_combo.addItem("WEBP (.webp)", ImageFormat.WEBP)
        self.format_combo.currentIndexChanged.connect(self._emit_config_changed)

        ec_label = QLabel("Error Correction", scroll_content)
        ec_label.setObjectName("fieldLabel")
        self.ec_combo = QComboBox(scroll_content)
        self.ec_combo.setMinimumHeight(28)
        self.ec_combo.addItem("L (7% recovery)", ErrorCorrection.L)
        self.ec_combo.addItem("M (15% recovery)", ErrorCorrection.M)
        self.ec_combo.addItem("Q (25% recovery)", ErrorCorrection.Q)
        self.ec_combo.addItem("H (30% recovery)", ErrorCorrection.H)
        self.ec_combo.setCurrentIndex(1)
        self.ec_combo.currentIndexChanged.connect(self._emit_config_changed)

        export_grid.addWidget(size_preset_label, 0, 0)
        export_grid.addWidget(custom_size_label, 0, 1)
        export_grid.addWidget(self.size_preset_combo, 1, 0)
        export_grid.addWidget(self.size_spin, 1, 1)

        export_grid.addWidget(format_label, 2, 0)
        export_grid.addWidget(ec_label, 2, 1)
        export_grid.addWidget(self.format_combo, 3, 0)
        export_grid.addWidget(self.ec_combo, 3, 1)
        layout.addLayout(export_grid)

        # Colors & Border
        style_row = QHBoxLayout()
        style_row.setSpacing(6)

        self.fg_btn = QPushButton("QR Color", scroll_content)
        self.fg_btn.setObjectName("secondaryButton")
        self.fg_btn.setMinimumHeight(28)
        self.fg_btn.clicked.connect(self._pick_fg_color)

        self.bg_btn = QPushButton("Background", scroll_content)
        self.bg_btn.setObjectName("secondaryButton")
        self.bg_btn.setMinimumHeight(28)
        self.bg_btn.clicked.connect(self._pick_bg_color)

        self.border_spin = QSpinBox(scroll_content)
        self.border_spin.setMinimumHeight(28)
        self.border_spin.setRange(MIN_BORDER, MAX_BORDER)
        self.border_spin.setValue(DEFAULT_BORDER)
        self.border_spin.setPrefix("Margin: ")
        self.border_spin.valueChanged.connect(self._emit_config_changed)

        style_row.addWidget(self.fg_btn)
        style_row.addWidget(self.bg_btn)
        style_row.addWidget(self.border_spin)
        layout.addLayout(style_row)
        self._refresh_color_buttons()

        # File name
        fname_label = QLabel("Custom File Name", scroll_content)
        fname_label.setObjectName("fieldLabel")
        layout.addWidget(fname_label)

        fname_row = QHBoxLayout()
        fname_row.setSpacing(6)
        self.filename_input = QLineEdit(scroll_content)
        self.filename_input.setMinimumHeight(28)
        self.filename_input.setPlaceholderText("my_qr_code")
        self.filename_input.setText("qr_code")
        self.filename_input.textChanged.connect(self._refresh_target_hint)
        fname_row.addWidget(self.filename_input, 1)

        self.auto_name_btn = QPushButton("Auto", scroll_content)
        self.auto_name_btn.setObjectName("secondaryButton")
        self.auto_name_btn.setMinimumHeight(28)
        self.auto_name_btn.setToolTip("Suggest filename from current QR content")
        self.auto_name_btn.clicked.connect(self.auto_name_requested.emit)
        fname_row.addWidget(self.auto_name_btn)
        layout.addLayout(fname_row)

        # Output folder
        out_label = QLabel("Output Folder", scroll_content)
        out_label.setObjectName("fieldLabel")
        layout.addWidget(out_label)

        out_row = QHBoxLayout()
        out_row.setSpacing(6)
        self.output_dir_input = QLineEdit(str(self._output_dir), scroll_content)
        self.output_dir_input.setMinimumHeight(28)
        self.output_dir_input.setReadOnly(True)
        out_row.addWidget(self.output_dir_input, 1)

        self.browse_btn = QPushButton("Browse", scroll_content)
        self.browse_btn.setObjectName("secondaryButton")
        self.browse_btn.setMinimumHeight(28)
        self.browse_btn.clicked.connect(self._browse_output_dir)
        out_row.addWidget(self.browse_btn)

        self.open_folder_btn = QPushButton("Open", scroll_content)
        self.open_folder_btn.setObjectName("secondaryButton")
        self.open_folder_btn.setMinimumHeight(28)
        self.open_folder_btn.clicked.connect(self._open_output_dir)
        out_row.addWidget(self.open_folder_btn)
        layout.addLayout(out_row)

        target_row = QHBoxLayout()
        target_row.setSpacing(8)
        self.overwrite_check = QCheckBox("Overwrite if exists", scroll_content)
        target_row.addWidget(self.overwrite_check)

        self.target_hint = QLabel(scroll_content)
        self.target_hint.setObjectName("hintLabel")
        self.target_hint.setAlignment(Qt.AlignmentFlag.AlignRight | Qt.AlignmentFlag.AlignVCenter)
        target_row.addWidget(self.target_hint, 1)
        layout.addLayout(target_row)

        scroll.setWidget(scroll_content)
        outer_layout.addWidget(scroll, 1)

        self.save_button = QPushButton("Generate && Save QR Code", self)
        self.save_button.setObjectName("primaryButton")
        self.save_button.setMinimumHeight(36)
        self.save_button.clicked.connect(self.save_requested.emit)
        outer_layout.addWidget(self.save_button)

        self._refresh_target_hint()

    def _on_preset_changed(self) -> None:
        if self._syncing_size:
            return
        preset = self.size_preset_combo.currentData()
        if isinstance(preset, int):
            self._syncing_size = True
            self.size_spin.setValue(preset)
            self._syncing_size = False
            self._emit_config_changed()

    def _on_spin_changed(self, value: int) -> None:
        if self._syncing_size:
            return
        self._syncing_size = True
        if value in SIZE_PRESETS:
            self.size_preset_combo.setCurrentIndex(SIZE_PRESETS.index(value))
        else:
            self.size_preset_combo.setCurrentIndex(len(SIZE_PRESETS))
        self._syncing_size = False
        self._emit_config_changed()

    def _emit_config_changed(self) -> None:
        self._refresh_target_hint()
        self.config_changed.emit()

    def _pick_fg_color(self) -> None:
        color = QColorDialog.getColor(QColor(self._fg_color), self, "Select QR Foreground Color")
        if color.isValid():
            self._fg_color = color.name().upper()
            self._refresh_color_buttons()
            self._emit_config_changed()

    def _pick_bg_color(self) -> None:
        color = QColorDialog.getColor(QColor(self._bg_color), self, "Select QR Background Color")
        if color.isValid():
            self._bg_color = color.name().upper()
            self._refresh_color_buttons()
            self._emit_config_changed()

    def _refresh_color_buttons(self) -> None:
        self.fg_btn.setText(f"FG {self._fg_color}")
        self.bg_btn.setText(f"BG {self._bg_color}")

    def _browse_output_dir(self) -> None:
        selected = QFileDialog.getExistingDirectory(
            self,
            "Select Output Folder",
            str(self._output_dir),
        )
        if selected:
            self.set_output_dir(Path(selected))

    def _open_output_dir(self) -> None:
        self._output_dir.mkdir(parents=True, exist_ok=True)
        QDesktopServices.openUrl(QUrl.fromLocalFile(str(self._output_dir)))

    def set_output_dir(self, path: Path) -> None:
        """Set the export directory path."""
        self._output_dir = Path(path)
        self.output_dir_input.setText(str(self._output_dir))
        self._refresh_target_hint()

    def set_filename(self, name: str) -> None:
        """Update the custom filename input."""
        self.filename_input.setText(sanitize_filename(name))

    def _refresh_target_hint(self) -> None:
        fmt = self.current_format()
        stem = sanitize_filename(self.filename_input.text())
        folder_name = self._output_dir.name or str(self._output_dir)
        self.target_hint.setText(
            f"{folder_name}/{stem}{fmt.extension} ({self.size_spin.value()}×{self.size_spin.value()})"
        )

    def current_format(self) -> ImageFormat:
        fmt = self.format_combo.currentData()
        return fmt if isinstance(fmt, ImageFormat) else ImageFormat.PNG

    def current_error_correction(self) -> ErrorCorrection:
        ec = self.ec_combo.currentData()
        return ec if isinstance(ec, ErrorCorrection) else ErrorCorrection.M

    def build_config(self) -> QRConfig:
        """Construct a QRConfig snapshot from current UI controls."""
        return QRConfig(
            size=self.size_spin.value(),
            image_format=self.current_format(),
            error_correction=self.current_error_correction(),
            border=self.border_spin.value(),
            fg_color=self._fg_color,
            bg_color=self._bg_color,
            output_dir=self._output_dir,
            filename=self.filename_input.text(),
            overwrite=self.overwrite_check.isChecked(),
        )

    def show_qr_preview(self, image: Image.Image) -> None:
        """Render a PIL image scaled cleanly to the current preview container."""
        self._last_image = image
        self._render_scaled_preview()
        self.save_button.setEnabled(True)

    def _render_scaled_preview(self) -> None:
        if self._last_image is None:
            return
        pixmap = pil_image_to_pixmap(self._last_image)
        side = max(108, min(self.preview_frame.height() - 14, self.preview_frame.width() - 20, 220))
        scaled = pixmap.scaled(
            side,
            side,
            Qt.AspectRatioMode.KeepAspectRatio,
            Qt.TransformationMode.FastTransformation,
        )
        self.preview_label.setPixmap(scaled)
        self.preview_label.setText("")

    def resizeEvent(self, event) -> None:  # type: ignore[override]
        super().resizeEvent(event)
        self._render_scaled_preview()

    def show_placeholder(self, message: str) -> None:
        """Clear the preview image and show a helpful message."""
        self._last_image = None
        self.preview_label.setPixmap(QPixmap())
        self.preview_label.setText(message)

    def show_error(self, message: str) -> None:
        """Show a validation or generation error banner."""
        self.status_banner.setObjectName("errorBanner")
        self.status_banner.style().unpolish(self.status_banner)
        self.status_banner.style().polish(self.status_banner)
        self.status_banner.setText(message)
        self.status_banner.show()

    def show_success(self, message: str) -> None:
        """Show a save confirmation banner."""
        self.status_banner.setObjectName("successBanner")
        self.status_banner.style().unpolish(self.status_banner)
        self.status_banner.style().polish(self.status_banner)
        self.status_banner.setText(message)
        self.status_banner.show()

    def clear_banner(self) -> None:
        """Hide the status banner."""
        self.status_banner.hide()
