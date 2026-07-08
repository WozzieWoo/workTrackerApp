from __future__ import annotations

from datetime import date

from database.db import fetch_all, fetch_one
from utils import month_bounds


class DashboardController:
    @staticmethod
    def summary() -> dict:
        start, end = month_bounds()
        cobrado = fetch_one(
            """
            SELECT COALESCE(SUM(monto), 0) AS total
            FROM pagos
            WHERE fecha_pago BETWEEN ? AND ?
            """,
            (start, end),
        )
        trabajos = fetch_one(
            """
            SELECT COUNT(*) AS total
            FROM trabajos
            WHERE fecha_trabajo BETWEEN ? AND ?
            """,
            (start, end),
        )
        pendiente = fetch_one(
            """
            SELECT COALESCE(SUM(saldo), 0) AS total
            FROM trabajos
            WHERE estado != 'Cancelado'
            """,
        )
        latest = fetch_all(
            """
            SELECT t.id, t.descripcion, t.fecha_trabajo, t.estado, c.nombre AS cliente_nombre, t.saldo
            FROM trabajos t
            JOIN clientes c ON c.id = t.cliente_id
            ORDER BY COALESCE(t.fecha_trabajo, '') DESC, t.id DESC
            LIMIT 5
            """
        )
        return {
            "total_cobrado_mes": float(cobrado["total"] or 0),
            "cantidad_trabajos_mes": int(trabajos["total"] or 0),
            "total_pendiente": float(pendiente["total"] or 0),
            "ultimos_trabajos": [dict(row) for row in latest],
        }

