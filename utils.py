from __future__ import annotations

import os
import shutil
import uuid
from datetime import datetime, date, timedelta
from pathlib import Path


BASE_DIR = Path(__file__).resolve().parent
APP_NAME = "Registro de Trabajos"


def get_user_data_dir() -> Path:
    if os.name == "nt":
        appdata = os.environ.get("APPDATA")
        if appdata:
            return Path(appdata) / APP_NAME
    return Path.home() / f".{APP_NAME.lower().replace(' ', '_')}"


USER_DATA_DIR = get_user_data_dir()
DB_DIR = USER_DATA_DIR / "database"
PHOTOS_DIR = USER_DATA_DIR / "fotos"
ASSETS_DIR = BASE_DIR / "assets"


def ensure_dir(path: Path) -> Path:
    path.mkdir(parents=True, exist_ok=True)
    return path


def today_str() -> str:
    return date.today().isoformat()


def now_str() -> str:
    return datetime.now().strftime("%Y-%m-%d %H:%M:%S")


def month_bounds(target: date | None = None) -> tuple[str, str]:
    target = target or date.today()
    start = target.replace(day=1)
    if target.month == 12:
      next_month = target.replace(year=target.year + 1, month=1, day=1)
    else:
      next_month = target.replace(month=target.month + 1, day=1)
    end = next_month - timedelta(days=1)
    return start.isoformat(), end.isoformat()


def safe_float(value, default: float = 0.0) -> float:
    try:
        if value in ("", None):
            return default
        return float(value)
    except (TypeError, ValueError):
        return default


def money(value: float | int | str | None) -> str:
    amount = safe_float(value, 0.0)
    return f"${amount:,.2f}"


def copy_file_to_folder(source_path: str, folder: Path, prefix: str = "foto") -> Path:
    ensure_dir(folder)
    source = Path(source_path)
    suffix = source.suffix.lower() or ".jpg"
    unique_name = f"{prefix}_{datetime.now().strftime('%Y%m%d_%H%M%S')}_{uuid.uuid4().hex[:8]}{suffix}"
    destination = folder / unique_name
    shutil.copy2(source, destination)
    return destination


def parse_date_for_db(value: str | None) -> str:
    if not value:
        return today_str()
    return value[:10]
