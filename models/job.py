from __future__ import annotations

from dataclasses import dataclass


@dataclass
class Job:
    id: int | None
    cliente_id: int
    descripcion: str
    fecha_trabajo: str = ""
    cobro_total: float = 0.0
    abono: float = 0.0
    saldo: float = 0.0
    estado: str = "Pendiente"

