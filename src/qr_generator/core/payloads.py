"""Payload validation and serialization for each QR code type."""

from __future__ import annotations

import re
from urllib.parse import quote, urlparse

from .models import (
    ContactData,
    CustomData,
    CustomTemplate,
    SOCIAL_PLATFORMS,
    SocialPlatform,
)

_PHONE_PATTERN = re.compile(r"^\+?[0-9\s().-]{3,25}$")
_EMAIL_PATTERN = re.compile(r"^[^@\s]+@[^@\s]+\.[^@\s]+$")
_SOCIAL_BY_KEY = {item.platform: item for item in SOCIAL_PLATFORMS}


class PayloadValidationError(ValueError):
    """Raised when user input cannot form a valid QR payload."""


def _normalize_url(raw_url: str, default_scheme: str = "https://") -> str:
    """Normalize and validate a web URL."""
    cleaned = raw_url.strip()
    if not cleaned:
        raise PayloadValidationError("URL cannot be empty.")

    if "://" not in cleaned:
        cleaned = f"{default_scheme}{cleaned}"

    parsed = urlparse(cleaned)
    if parsed.scheme not in {"http", "https"} or not parsed.netloc or "." not in parsed.netloc:
        raise PayloadValidationError("Please enter a valid URL (e.g. https://example.com).")

    return cleaned


def build_url_payload(url: str) -> str:
    """Validate and normalize a URL QR payload."""
    return _normalize_url(url)


def _escape_vcard(value: str) -> str:
    """Escape special characters according to RFC 2426 (vCard 3.0)."""
    return (
        value.strip()
        .replace("\\", "\\\\")
        .replace("\r\n", "\\n")
        .replace("\n", "\\n")
        .replace(";", "\\;")
        .replace(",", "\\,")
    )


def build_contact_payload(contact: ContactData) -> str:
    """Build a vCard 3.0 payload from structured contact fields."""
    first = contact.first_name.strip()
    if not first:
        raise PayloadValidationError("First name is required for Contact QR codes.")

    email = contact.email.strip()
    if email and not _EMAIL_PATTERN.match(email):
        raise PayloadValidationError("Please enter a valid email address.")

    last = contact.last_name.strip()
    prefix = contact.prefix.strip()
    full_name_parts = [part for part in (prefix, first, last) if part]
    full_name = " ".join(full_name_parts)

    lines = [
        "BEGIN:VCARD",
        "VERSION:3.0",
        f"N:{_escape_vcard(last)};{_escape_vcard(first)};;{_escape_vcard(prefix)};",
        f"FN:{_escape_vcard(full_name)}",
    ]

    if contact.organization.strip():
        lines.append(f"ORG:{_escape_vcard(contact.organization)}")
    if contact.job_title.strip():
        lines.append(f"TITLE:{_escape_vcard(contact.job_title)}")
    if email:
        lines.append(f"EMAIL;TYPE=INTERNET:{_escape_vcard(email)}")
    if contact.phone.strip():
        lines.append(f"TEL;TYPE=WORK,VOICE:{_escape_vcard(contact.phone)}")
    if contact.mobile_phone.strip():
        lines.append(f"TEL;TYPE=CELL,VOICE:{_escape_vcard(contact.mobile_phone)}")
    if contact.fax.strip():
        lines.append(f"TEL;TYPE=FAX:{_escape_vcard(contact.fax)}")

    addr_parts = [
        contact.street.strip(),
        contact.city.strip(),
        contact.region.strip(),
        contact.postcode.strip(),
        contact.country.strip(),
    ]
    if any(addr_parts):
        escaped_addr = ";".join(_escape_vcard(part) for part in addr_parts)
        lines.append(f"ADR;TYPE=WORK:;;{escaped_addr}")

    for raw_url in contact.urls:
        cleaned_url = raw_url.strip()
        if cleaned_url:
            if "://" not in cleaned_url and "." in cleaned_url:
                cleaned_url = f"https://{cleaned_url}"
            lines.append(f"URL:{cleaned_url}")

    lines.append("END:VCARD")
    return "\n".join(lines)


def build_social_payload(platform: SocialPlatform, value: str) -> str:
    """Build a validated social link payload for the selected platform."""
    cleaned = value.strip()
    if not cleaned:
        info = _SOCIAL_BY_KEY[platform]
        raise PayloadValidationError(f"Please enter your {info.name} URL or handle.")

    if "://" in cleaned or "." in cleaned:
        return _normalize_url(cleaned)

    handle = cleaned.lstrip("@").strip("/")
    if not handle:
        raise PayloadValidationError("Please enter a valid social handle or URL.")

    base = _SOCIAL_BY_KEY[platform].base_url
    return f"{base}{handle}"


def build_text_payload(text: str) -> str:
    """Validate and return a plain-text QR payload."""
    cleaned = text.strip()
    if not cleaned:
        raise PayloadValidationError("Plain text cannot be empty.")
    return cleaned


def build_phone_payload(phone: str) -> str:
    """Validate and format a phone number as a tel: URI."""
    cleaned = phone.strip()
    if not cleaned:
        raise PayloadValidationError("Phone number cannot be empty.")

    if cleaned.lower().startswith("tel:"):
        cleaned = cleaned[4:].strip()

    if not _PHONE_PATTERN.match(cleaned):
        raise PayloadValidationError("Please enter a valid phone number (e.g. +1 555 123 4567).")

    compact = re.sub(r"[\s().-]", "", cleaned)
    return f"tel:{compact}"


def _escape_wifi(value: str) -> str:
    """Escape special delimiters in Wi-Fi QR payloads."""
    return (
        value.replace("\\", "\\\\")
        .replace(";", "\\;")
        .replace(",", "\\,")
        .replace(":", "\\:")
        .replace('"', '\\"')
    )


def build_custom_payload(data: CustomData) -> str:
    """Build a custom QR payload from raw text or a structured template."""
    if data.template == CustomTemplate.RAW:
        cleaned = data.raw_text.strip()
        if not cleaned:
            raise PayloadValidationError("Custom payload cannot be empty.")
        return cleaned

    if data.template == CustomTemplate.WIFI:
        ssid = data.wifi_ssid.strip()
        if not ssid:
            raise PayloadValidationError("Wi-Fi network name (SSID) is required.")
        security = data.wifi_security.upper()
        if security not in {"WPA", "WEP", "NOPASS"}:
            security = "WPA"
        password = "" if security == "NOPASS" else data.wifi_password
        if security != "NOPASS" and not password:
            raise PayloadValidationError("Password is required unless security is set to None.")
        hidden = "true" if data.wifi_hidden else "false"
        return f"WIFI:T:{security};S:{_escape_wifi(ssid)};P:{_escape_wifi(password)};H:{hidden};;"

    if data.template == CustomTemplate.EMAIL:
        to = data.email_to.strip()
        if not _EMAIL_PATTERN.match(to):
            raise PayloadValidationError("Please enter a valid recipient email address.")
        params: list[str] = []
        if data.email_subject.strip():
            params.append(f"subject={quote(data.email_subject.strip())}")
        if data.email_body.strip():
            params.append(f"body={quote(data.email_body.strip())}")
        query = f"?{'&'.join(params)}" if params else ""
        return f"mailto:{to}{query}"

    if data.template == CustomTemplate.SMS:
        number = data.sms_number.strip()
        if not _PHONE_PATTERN.match(number):
            raise PayloadValidationError("Please enter a valid SMS recipient number.")
        compact = re.sub(r"[\s().-]", "", number)
        return f"SMSTO:{compact}:{data.sms_message.strip()}"

    if data.template == CustomTemplate.GEO:
        try:
            lat = float(data.geo_lat.strip())
            lon = float(data.geo_lon.strip())
        except ValueError as exc:
            raise PayloadValidationError("Latitude and longitude must be valid decimal numbers.") from exc
        if not (-90.0 <= lat <= 90.0 and -180.0 <= lon <= 180.0):
            raise PayloadValidationError("Latitude must be in [-90, 90] and longitude in [-180, 180].")
        return f"geo:{lat},{lon}"

    raise PayloadValidationError(f"Unsupported custom template: {data.template}")
