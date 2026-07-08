from __future__ import annotations

from dataclasses import dataclass


@dataclass
class Photo:
    id: int | None
    trabajo_id: int
    ruta_foto: str
    tipo: str = ""

