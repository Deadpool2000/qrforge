"""Unit tests for QR image rendering and Output folder file export."""

from __future__ import annotations

import tempfile
import unittest
from pathlib import Path

from PIL import Image

from qr_generator.core.generator import generate_qr_image, sanitize_filename, save_qr_code
from qr_generator.core.models import ErrorCorrection, ImageFormat, QRConfig


class TestGenerator(unittest.TestCase):
    def test_sanitize_filename(self) -> None:
        self.assertEqual(sanitize_filename("my:qr/file?.png"), "my_qr_file_")
        self.assertEqual(sanitize_filename("report.webp"), "report")
        self.assertEqual(sanitize_filename("   "), "qr_code")

    def test_generate_custom_size(self) -> None:
        cfg = QRConfig(size=360, error_correction=ErrorCorrection.H, border=2)
        img = generate_qr_image("https://example.com", cfg)
        self.assertEqual(img.size, (360, 360))
        self.assertEqual(img.mode, "RGB")

    def test_save_all_formats_in_output_folder(self) -> None:
        with tempfile.TemporaryDirectory() as tmpdir:
            output_dir = Path(tmpdir) / "Output"
            cases = [
                (ImageFormat.PNG, "PNG", 256, "custom_png"),
                (ImageFormat.JPG, "JPEG", 400, "custom_jpg"),
                (ImageFormat.WEBP, "WEBP", 640, "custom_webp"),
            ]
            for fmt, pillow_fmt, size, name in cases:
                cfg = QRConfig(
                    size=size,
                    image_format=fmt,
                    output_dir=output_dir,
                    filename=name,
                )
                saved = save_qr_code("https://example.com", cfg)
                self.assertTrue(saved.exists())
                self.assertEqual(saved.parent, output_dir)
                self.assertEqual(saved.name, f"{name}{fmt.extension}")

                with Image.open(saved) as loaded:
                    self.assertEqual(loaded.format, pillow_fmt)
                    self.assertEqual(loaded.size, (size, size))

    def test_non_overwrite_increments_filename(self) -> None:
        with tempfile.TemporaryDirectory() as tmpdir:
            output_dir = Path(tmpdir) / "Output"
            cfg = QRConfig(size=256, image_format=ImageFormat.PNG, output_dir=output_dir, filename="badge")
            first = save_qr_code("hello", cfg)
            second = save_qr_code("hello", cfg)
            self.assertEqual(first.name, "badge.png")
            self.assertEqual(second.name, "badge_1.png")

            cfg.overwrite = True
            third = save_qr_code("hello", cfg)
            self.assertEqual(third.name, "badge.png")


if __name__ == "__main__":
    unittest.main()
