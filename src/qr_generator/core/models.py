"""Domain models and configuration dataclasses for QR Code Studio."""

from __future__ import annotations

from dataclasses import dataclass, field
from enum import Enum
from pathlib import Path

from qr_generator.config import (
    DEFAULT_BG_COLOR,
    DEFAULT_BORDER,
    DEFAULT_FG_COLOR,
    DEFAULT_OUTPUT_DIR,
    DEFAULT_QR_SIZE,
)


class QRType(str, Enum):
    """Supported QR code content categories."""

    URL = "url"
    CONTACT = "contact"
    SOCIAL = "social"
    PLAIN_TEXT = "plain_text"
    PHONE = "phone"
    CUSTOM = "custom"


class ImageFormat(str, Enum):
    """Supported output image formats."""

    PNG = "png"
    JPG = "jpg"
    WEBP = "webp"

    @property
    def pillow_format(self) -> str:
        """Return the Pillow format identifier."""
        return {
            ImageFormat.PNG: "PNG",
            ImageFormat.JPG: "JPEG",
            ImageFormat.WEBP: "WEBP",
        }[self]

    @property
    def extension(self) -> str:
        """Return the canonical lowercase file extension with leading dot."""
        return f".{self.value}"


class ErrorCorrection(str, Enum):
    """QR code Reed-Solomon error correction levels."""

    L = "L"
    M = "M"
    Q = "Q"
    H = "H"


class SocialPlatform(str, Enum):
    """Supported social network presets."""

    FACEBOOK = "facebook"
    YOUTUBE = "youtube"
    INSTAGRAM = "instagram"
    WHATSAPP = "whatsapp"
    X = "x"
    LINKEDIN = "linkedin"
    SNAPCHAT = "snapchat"
    TIKTOK = "tiktok"
    SPOTIFY = "spotify"


@dataclass(frozen=True, slots=True)
class SocialPlatformInfo:
    """Display and placeholder metadata for a social platform."""

    platform: SocialPlatform
    name: str
    short_label: str
    accent_color: str
    placeholder: str
    base_url: str


SOCIAL_PLATFORMS: tuple[SocialPlatformInfo, ...] = (
    SocialPlatformInfo(
        platform=SocialPlatform.FACEBOOK,
        name="Facebook",
        short_label="FB",
        accent_color="#1877F2",
        placeholder="https://facebook.com/yourname",
        base_url="https://facebook.com/",
    ),
    SocialPlatformInfo(
        platform=SocialPlatform.YOUTUBE,
        name="YouTube",
        short_label="YT",
        accent_color="#FF0000",
        placeholder="https://youtube.com/@yourchannel",
        base_url="https://youtube.com/@",
    ),
    SocialPlatformInfo(
        platform=SocialPlatform.INSTAGRAM,
        name="Instagram",
        short_label="IG",
        accent_color="#E4405F",
        placeholder="https://instagram.com/yourhandle",
        base_url="https://instagram.com/",
    ),
    SocialPlatformInfo(
        platform=SocialPlatform.WHATSAPP,
        name="WhatsApp",
        short_label="WA",
        accent_color="#25D366",
        placeholder="https://wa.me/15551234567",
        base_url="https://wa.me/",
    ),
    SocialPlatformInfo(
        platform=SocialPlatform.X,
        name="X (Twitter)",
        short_label="X",
        accent_color="#111827",
        placeholder="https://x.com/yourhandle",
        base_url="https://x.com/",
    ),
    SocialPlatformInfo(
        platform=SocialPlatform.LINKEDIN,
        name="LinkedIn",
        short_label="in",
        accent_color="#0A66C2",
        placeholder="https://linkedin.com/in/yourname",
        base_url="https://linkedin.com/in/",
    ),
    SocialPlatformInfo(
        platform=SocialPlatform.SNAPCHAT,
        name="Snapchat",
        short_label="SC",
        accent_color="#D97706",
        placeholder="https://snapchat.com/add/yourname",
        base_url="https://snapchat.com/add/",
    ),
    SocialPlatformInfo(
        platform=SocialPlatform.TIKTOK,
        name="TikTok",
        short_label="TT",
        accent_color="#0F172A",
        placeholder="https://tiktok.com/@yourhandle",
        base_url="https://tiktok.com/@",
    ),
    SocialPlatformInfo(
        platform=SocialPlatform.SPOTIFY,
        name="Spotify",
        short_label="SP",
        accent_color="#1DB954",
        placeholder="https://open.spotify.com/user/yourname",
        base_url="https://open.spotify.com/",
    ),
)


class CustomTemplate(str, Enum):
    """Structured templates available inside the Custom QR type."""

    RAW = "raw"
    WIFI = "wifi"
    EMAIL = "email"
    SMS = "sms"
    GEO = "geo"


@dataclass(slots=True)
class ContactData:
    """Contact fields matching standard vCard 3.0 QR details."""

    first_name: str
    last_name: str = ""
    prefix: str = ""
    organization: str = ""
    job_title: str = ""
    email: str = ""
    phone: str = ""
    mobile_phone: str = ""
    fax: str = ""
    street: str = ""
    city: str = ""
    region: str = ""
    postcode: str = ""
    country: str = ""
    urls: list[str] = field(default_factory=list)


@dataclass(slots=True)
class CustomData:
    """Payload inputs for the Custom QR tab."""

    template: CustomTemplate = CustomTemplate.RAW
    raw_text: str = ""
    wifi_ssid: str = ""
    wifi_password: str = ""
    wifi_security: str = "WPA"
    wifi_hidden: bool = False
    email_to: str = ""
    email_subject: str = ""
    email_body: str = ""
    sms_number: str = ""
    sms_message: str = ""
    geo_lat: str = ""
    geo_lon: str = ""


@dataclass(slots=True)
class QRConfig:
    """Configuration controlling QR rendering and file export."""

    size: int = DEFAULT_QR_SIZE
    image_format: ImageFormat = ImageFormat.PNG
    error_correction: ErrorCorrection = ErrorCorrection.M
    border: int = DEFAULT_BORDER
    fg_color: str = DEFAULT_FG_COLOR
    bg_color: str = DEFAULT_BG_COLOR
    output_dir: Path = DEFAULT_OUTPUT_DIR
    filename: str = "qr_code"
    overwrite: bool = False
