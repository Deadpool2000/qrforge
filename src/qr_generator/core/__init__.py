"""Core domain models, payload builders, and QR image generator."""

from .generator import generate_qr_image, resolve_output_path, sanitize_filename, save_qr_code
from .models import (
    ContactData,
    CustomData,
    CustomTemplate,
    ErrorCorrection,
    ImageFormat,
    QRConfig,
    QRType,
    SocialPlatform,
    SocialPlatformInfo,
    SOCIAL_PLATFORMS,
)
from .payloads import (
    PayloadValidationError,
    build_contact_payload,
    build_custom_payload,
    build_phone_payload,
    build_social_payload,
    build_text_payload,
    build_url_payload,
)

__all__ = [
    "ContactData",
    "CustomData",
    "CustomTemplate",
    "ErrorCorrection",
    "ImageFormat",
    "PayloadValidationError",
    "QRConfig",
    "QRType",
    "SOCIAL_PLATFORMS",
    "SocialPlatform",
    "SocialPlatformInfo",
    "build_contact_payload",
    "build_custom_payload",
    "build_phone_payload",
    "build_social_payload",
    "build_text_payload",
    "build_url_payload",
    "generate_qr_image",
    "resolve_output_path",
    "sanitize_filename",
    "save_qr_code",
]
