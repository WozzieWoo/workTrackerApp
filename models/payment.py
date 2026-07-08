from __future__ import annotations

from dataclasses import dataclass


@dataclass
class Payment:
    id: int | None
    trabajo_id: int
    monto: float
    fecha_pago: str = ""
    metodo_pago: str = ""

