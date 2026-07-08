from __future__ import annotations

from dataclasses import dataclass


@dataclass
class Client:
    id: int | None
    nombre: str
    telefono: str = ""
    direccion: str = ""
    observacion: str = ""
    fecha_creacion: str = ""

