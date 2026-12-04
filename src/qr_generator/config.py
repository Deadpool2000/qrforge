"""Application configuration and constants."""

from pathlib import Path

APP_NAME = "QR Code Studio"
APP_VERSION = "1.0.0"

PROJECT_ROOT = Path(__file__).resolve().parents[2]
DEFAULT_OUTPUT_DIR = PROJECT_ROOT / "Output"
ASSETS_DIR = PROJECT_ROOT / "assets"
STYLESHEET_PATH = ASSETS_DIR / "styles" / "theme.qss"

SIZE_PRESETS = (256, 512, 1024, 2048)
MIN_QR_SIZE = 128
MAX_QR_SIZE = 4096
DEFAULT_QR_SIZE = 512
DEFAULT_BORDER = 4
MIN_BORDER = 0
MAX_BORDER = 12
DEFAULT_FG_COLOR = "#111827"
DEFAULT_BG_COLOR = "#FFFFFF"
