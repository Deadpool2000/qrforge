"""Offscreen PyQt6 UI integration tests."""

from __future__ import annotations

import os
import tempfile
import unittest
from pathlib import Path

os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")

from PIL import Image
from PyQt6.QtWidgets import QApplication

from qr_generator.core.models import ImageFormat, QRType, SocialPlatform
from qr_generator.ui.main_window import MainWindow
from qr_generator.ui.widgets.forms import (
    ContactForm,
    CustomForm,
    PhoneForm,
    SocialForm,
    TextForm,
    URLForm,
)


class TestMainWindowUI(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls._app = QApplication.instance() or QApplication([])

    def test_switch_all_types_and_save_outputs(self) -> None:
        window = MainWindow()
        with tempfile.TemporaryDirectory() as tmpdir:
            out_dir = Path(tmpdir) / "Output"
            window.preview_panel.set_output_dir(out_dir)

            # 1. URL
            window.type_selector.set_current_type(QRType.URL)
            url_form = window.current_form()
            assert isinstance(url_form, URLForm)
            url_form.url_input.setText("https://openai.com")
            self.assertFalse(window.preview_panel.preview_label.pixmap().isNull())

            # 2. Contact (with dynamic extra URL)
            window.type_selector.set_current_type(QRType.CONTACT)
            contact_form = window.current_form()
            assert isinstance(contact_form, ContactForm)
            contact_form.first_name_input.setText("Alice")
            contact_form.last_name_input.setText("Smith")
            contact_form.organization_input.setText("TechLabs")
            contact_form.email_input.setText("alice@techlabs.io")
            contact_form.add_url_btn.click()
            contact_form._url_rows[0][1].setText("https://techlabs.io")
            contact_form._url_rows[1][1].setText("https://github.com/alice")
            vcard = contact_form.build_payload()
            self.assertIn("FN:Alice Smith", vcard)
            self.assertIn("URL:https://github.com/alice", vcard)

            # 3. Social
            window.type_selector.set_current_type(QRType.SOCIAL)
            social_form = window.current_form()
            assert isinstance(social_form, SocialForm)
            social_form.select_platform(SocialPlatform.INSTAGRAM)
            social_form.social_input.setText("designstudio")
            self.assertEqual(social_form.build_payload(), "https://instagram.com/designstudio")

            # 4. Plain Text
            window.type_selector.set_current_type(QRType.PLAIN_TEXT)
            text_form = window.current_form()
            assert isinstance(text_form, TextForm)
            text_form.text_edit.setPlainText("Sample plain text QR")
            self.assertEqual(text_form.build_payload(), "Sample plain text QR")

            # 5. Phone
            window.type_selector.set_current_type(QRType.PHONE)
            phone_form = window.current_form()
            assert isinstance(phone_form, PhoneForm)
            phone_form.phone_input.setText("+1 555 987 6543")
            self.assertEqual(phone_form.build_payload(), "tel:+15559876543")

            # 6. Custom & export with custom size + WEBP/JPG/PNG
            window.type_selector.set_current_type(QRType.CUSTOM)
            custom_form = window.current_form()
            assert isinstance(custom_form, CustomForm)
            custom_form.raw_edit.setPlainText("custom://payload/42")

            window.preview_panel.size_spin.setValue(480)
            for idx, (fmt, expected_name) in enumerate(
                [
                    (ImageFormat.PNG, "my_custom_png.png"),
                    (ImageFormat.JPG, "my_custom_jpg.jpg"),
                    (ImageFormat.WEBP, "my_custom_webp.webp"),
                ]
            ):
                fmt_index = window.preview_panel.format_combo.findData(fmt)
                window.preview_panel.format_combo.setCurrentIndex(fmt_index)
                window.preview_panel.set_filename(expected_name.rsplit(".", 1)[0])
                saved = window.save_current_qr()
                self.assertIsNotNone(saved)
                assert saved is not None
                self.assertTrue(saved.exists())
                self.assertEqual(saved.name, expected_name)
                with Image.open(saved) as img:
                    self.assertEqual(img.size, (480, 480))

        window.close()


if __name__ == "__main__":
    unittest.main()
