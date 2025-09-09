import os
import glob
from pathlib import Path
from dataclasses import dataclass
from typing import Optional

from dotenv import load_dotenv


# Load .env from project root
PROJECT_ROOT = Path(__file__).resolve().parents[1]
load_dotenv(PROJECT_ROOT / ".env")


@dataclass
class Paths:
    project_root: Path
    data_dir: Path
    reports_dir: Path
    # Detected source files (if available)
    toast_file: Optional[Path] = None
    resy_file: Optional[Path] = None
    opentable_file: Optional[Path] = None


def _find_first(patterns: list[str], base: Path) -> Optional[Path]:
    for pat in patterns:
        matches = sorted(glob.glob(str(base / pat)))
        if matches:
            return Path(matches[-1])
    return None


def get_paths() -> Paths:
    data_dir = PROJECT_ROOT / "Data"
    reports_dir = PROJECT_ROOT / "reports"
    reports_dir.mkdir(exist_ok=True)

    toast = _find_first([
        "guests.csv",
        "toast_guests*.csv",
        "*toast*guests*.csv",
    ], data_dir)

    resy = _find_first([
        "Resy OS Guestbook*.csv",
        "resy_*guest*.csv",
        "*resy*guest*.csv",
    ], data_dir)

    opentable = _find_first([
        "GuestCenter__*.csv",
        "opentable_*.csv",
        "*opentable*guest*.csv",
    ], data_dir)

    return Paths(
        project_root=PROJECT_ROOT,
        data_dir=data_dir,
        reports_dir=reports_dir,
        toast_file=toast,
        resy_file=resy,
        opentable_file=opentable,
    )


# Env accessors
BREVO_API_KEY = os.getenv("BREVO_API_KEY")
BREVO_SENDER_EMAIL = os.getenv("BREVO_SENDER_EMAIL", "")

TOAST_CLIENT_ID = os.getenv("TOAST_CLIENT_ID", "")
TOAST_CLIENT_SECRET = os.getenv("TOAST_CLIENT_SECRET", "")
TOAST_RESTAURANT_GUID = os.getenv("TOAST_RESTAURANT_GUID", "")
TOAST_LOCATION_ID = os.getenv("TOAST_LOCATION_ID", "")

DATABASE_HOST = os.getenv("DATABASE_HOST", "localhost")
DATABASE_NAME = os.getenv("DATABASE_NAME", "bistro_marketing")
DATABASE_USER = os.getenv("DATABASE_USER", "postgres")
DATABASE_PASSWORD = os.getenv("DATABASE_PASSWORD", "")
OLLAMA_HOST = os.getenv("OLLAMA_HOST", "localhost:11434")

