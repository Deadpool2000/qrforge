"""Unit tests for QR payload builders and validation."""

from __future__ import annotations

import unittest

from qr_generator.core.models import ContactData, CustomData, CustomTemplate, SocialPlatform
from qr_generator.core.payloads import (
    PayloadValidationError,
    build_contact_payload,
    build_custom_payload,
    build_phone_payload,
    build_social_payload,
    build_text_payload,
    build_url_payload,
)


class TestPayloads(unittest.TestCase):
    def test_url_payload_normalization(self) -> None:
        self.assertEqual(build_url_payload("example.com/path"), "https://example.com/path")
        self.assertEqual(build_url_payload("http://test.org"), "http://test.org")

        with self.assertRaises(PayloadValidationError):
            build_url_payload("   ")
        with self.assertRaises(PayloadValidationError):
            build_url_payload("not_a_domain")

    def test_contact_payload_all_fields(self) -> None:
        contact = ContactData(
            first_name="John",
            last_name="Doe",
            prefix="Dr.",
            organization="Acme, Inc.",
            job_title="Lead Engineer",
            email="john.doe@example.com",
            phone="+1 555 111 2222",
            mobile_phone="+1 555 333 4444",
            fax="+1 555 555 6666",
            street="123 Main St",
            city="Austin",
            region="TX",
            postcode="78701",
            country="USA",
            urls=["https://johndoe.dev", "linkedin.com/in/johndoe"],
        )
        vcard = build_contact_payload(contact)
        self.assertIn("BEGIN:VCARD", vcard)
        self.assertIn("VERSION:3.0", vcard)
        self.assertIn("N:Doe;John;;Dr.;", vcard)
        self.assertIn("FN:Dr. John Doe", vcard)
        self.assertIn("ORG:Acme\\, Inc.", vcard)
        self.assertIn("TITLE:Lead Engineer", vcard)
        self.assertIn("EMAIL;TYPE=INTERNET:john.doe@example.com", vcard)
        self.assertIn("TEL;TYPE=WORK,VOICE:+1 555 111 2222", vcard)
        self.assertIn("TEL;TYPE=CELL,VOICE:+1 555 333 4444", vcard)
        self.assertIn("TEL;TYPE=FAX:+1 555 555 6666", vcard)
        self.assertIn("ADR;TYPE=WORK:;;123 Main St;Austin;TX;78701;USA", vcard)
        self.assertIn("URL:https://johndoe.dev", vcard)
        self.assertIn("URL:https://linkedin.com/in/johndoe", vcard)
        self.assertTrue(vcard.endswith("END:VCARD"))

    def test_contact_requires_first_name_and_valid_email(self) -> None:
        with self.assertRaises(PayloadValidationError):
            build_contact_payload(ContactData(first_name=""))
        with self.assertRaises(PayloadValidationError):
            build_contact_payload(ContactData(first_name="Jane", email="bad-email"))

    def test_social_payload_url_and_handle(self) -> None:
        self.assertEqual(
            build_social_payload(SocialPlatform.FACEBOOK, "https://facebook.com/myuser"),
            "https://facebook.com/myuser",
        )
        self.assertEqual(
            build_social_payload(SocialPlatform.INSTAGRAM, "@creator"),
            "https://instagram.com/creator",
        )
        with self.assertRaises(PayloadValidationError):
            build_social_payload(SocialPlatform.YOUTUBE, "   ")

    def test_text_and_phone_payloads(self) -> None:
        self.assertEqual(build_text_payload("  Hello QR  "), "Hello QR")
        with self.assertRaises(PayloadValidationError):
            build_text_payload("   ")

        self.assertEqual(build_phone_payload("+1 (555) 123-4567"), "tel:+15551234567")
        self.assertEqual(build_phone_payload("tel:+44 20 7946 0958"), "tel:+442079460958")
        with self.assertRaises(PayloadValidationError):
            build_phone_payload("abc")

    def test_custom_payload_templates(self) -> None:
        raw = build_custom_payload(CustomData(template=CustomTemplate.RAW, raw_text="myapp://home"))
        self.assertEqual(raw, "myapp://home")

        wifi = build_custom_payload(
            CustomData(
                template=CustomTemplate.WIFI,
                wifi_ssid="Studio;Net",
                wifi_password="secret",
                wifi_security="WPA",
                wifi_hidden=True,
            )
        )
        self.assertEqual(wifi, "WIFI:T:WPA;S:Studio\\;Net;P:secret;H:true;;")

        email = build_custom_payload(
            CustomData(
                template=CustomTemplate.EMAIL,
                email_to="hi@example.com",
                email_subject="Hello",
                email_body="Body text",
            )
        )
        self.assertEqual(email, "mailto:hi@example.com?subject=Hello&body=Body%20text")

        sms = build_custom_payload(
            CustomData(template=CustomTemplate.SMS, sms_number="+1 555 222 3333", sms_message="Ping")
        )
        self.assertEqual(sms, "SMSTO:+15552223333:Ping")

        geo = build_custom_payload(
            CustomData(template=CustomTemplate.GEO, geo_lat="37.7749", geo_lon="-122.4194")
        )
        self.assertEqual(geo, "geo:37.7749,-122.4194")

        with self.assertRaises(PayloadValidationError):
            build_custom_payload(CustomData(template=CustomTemplate.GEO, geo_lat="95", geo_lon="0"))


if __name__ == "__main__":
    unittest.main()
