from __future__ import annotations

import shutil
from datetime import datetime
from pathlib import Path

from database.db import DB_PATH, backup_database, init_db
from utils import ensure_dir


class BackupController:
    @staticmethod
    def create_backup(destination_dir: str | Path) -> Path:
        destination_dir = Path(destination_dir)
        ensure_dir(destination_dir)
        filename = f"registro_trabajos_backup_{datetime.now().strftime('%Y%m%d_%H%M%S')}.db"
        destination = destination_dir / filename
        backup_database(destination)
        return destination

    @staticmethod
    def restore_backup(source_file: str | Path) -> None:
        source_file = Path(source_file)
        if not source_file.exists():
            raise FileNotFoundError("La copia de seguridad no existe.")
        init_db()
        shutil.copy2(source_file, DB_PATH)
