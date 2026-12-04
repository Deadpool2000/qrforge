"""QR code image generation and export utilities."""

from __future__ import annotations

import re
from pathlib import Path

import qrcode
from PIL import Image

from qr_generator.config import MAX_BORDER, MAX_QR_SIZE, MIN_BORDER, MIN_QR_SIZE

from .models import ErrorCorrection, ImageFormat, QRConfig

_EC_MAP = {
    ErrorCorrection.L: qrcode.constants.ERROR_CORRECT_L,
    ErrorCorrection.M: qrcode.constants.ERROR_CORRECT_M,
    ErrorCorrection.Q: qrcode.constants.ERROR_CORRECT_Q,
    ErrorCorrection.H: qrcode.constants.ERROR_CORRECT_H,
}

_INVALID_FILENAME_CHARS = re.compile(r'[<>:"/\\|?*\x00-\x1f]')
_KNOWN_EXTENSIONS = {".png", ".jpg", ".jpeg", ".webp"}


def sanitize_filename(raw_name: str, default: str = "qr_code") -> str:
    """Clean a user-provided filename into a safe cross-platform stem."""
    name = raw_name.strip()
    lowered = name.lower()
    for ext in _KNOWN_EXTENSIONS:
        if lowered.endswith(ext):
            name = name[: -len(ext)]
            break
    cleaned = _INVALID_FILENAME_CHARS.sub("_", name).strip(" .")
    return cleaned or default


def resolve_output_path(
    output_dir: Path,
    filename: str,
    image_format: ImageFormat,
    overwrite: bool = False,
) -> Path:
    """Create the output directory if needed and resolve the target file path."""
    target_dir = Path(output_dir)
    target_dir.mkdir(parents=True, exist_ok=True)

    stem = sanitize_filename(filename)
    ext = image_format.extension
    candidate = target_dir / f"{stem}{ext}"

    if overwrite or not candidate.exists():
        return candidate

    counter = 1
    while True:
        numbered = target_dir / f"{stem}_{counter}{ext}"
        if not numbered.exists():
            return numbered
        counter += 1


def generate_qr_image(payload: str, config: QRConfig) -> Image.Image:
    """Render a crisp, high-contrast QR code PIL image at the configured size."""
    if not payload or not payload.strip():
        raise ValueError("Cannot generate a QR code from an empty payload.")

    if not (MIN_QR_SIZE <= config.size <= MAX_QR_SIZE):
        raise ValueError(f"Size must be between {MIN_QR_SIZE} and {MAX_QR_SIZE} pixels.")

    if not (MIN_BORDER <= config.border <= MAX_BORDER):
        raise ValueError(f"Border must be between {MIN_BORDER} and {MAX_BORDER} modules.")

    qr = qrcode.QRCode(
        version=None,
        error_correction=_EC_MAP[config.error_correction],
        box_size=10,
        border=config.border,
    )
    qr.add_data(payload)
    qr.make(fit=True)

    image = qr.make_image(
        fill_color=config.fg_color,
        back_color=config.bg_color,
    ).convert("RGB")

    if image.size != (config.size, config.size):
        # Nearest-neighbor preserves sharp module boundaries at any target resolution.
        image = image.resize((config.size, config.size), Image.Resampling.NEAREST)

    return image


def save_qr_code(payload: str, config: QRConfig) -> Path:
    """Generate and save a QR code image to the configured Output folder."""
    image = generate_qr_image(payload, config)
    output_path = resolve_output_path(
        output_dir=config.output_dir,
        filename=config.filename,
        image_format=config.image_format,
        overwrite=config.overwrite,
    )

    save_kwargs: dict[str, object] = {}
    if config.image_format == ImageFormat.JPG:
        save_kwargs = {"quality": 95, "subsampling": 0}
    elif config.image_format == ImageFormat.WEBP:
        save_kwargs = {"quality": 95, "lossless": True}

    image.save(output_path, format=config.image_format.pillow_format, **save_kwargs)
    return output_path
