from __future__ import annotations

from database.db import execute, fetch_all, fetch_one
from utils import parse_date_for_db, safe_float


class PaymentController:
    @staticmethod
    def list_payments(job_id: int) -> list[dict]:
        rows = fetch_all("SELECT * FROM pagos WHERE trabajo_id = ? ORDER BY fecha_pago DESC, id DESC", (job_id,))
        return [dict(row) for row in rows]

    @staticmethod
    def register_payment(data: dict) -> int:
        trabajo_id = int(data.get("trabajo_id") or 0)
        monto = safe_float(data.get("monto"), 0.0)
        if trabajo_id <= 0:
            raise ValueError("Debes seleccionar un trabajo.")
        if monto <= 0:
            raise ValueError("El monto del pago debe ser mayor que cero.")

        trabajo = fetch_one("SELECT * FROM trabajos WHERE id = ?", (trabajo_id,))
        if not trabajo:
            raise ValueError("El trabajo seleccionado no existe.")
        if trabajo["estado"] == "Cancelado":
            raise ValueError("No se pueden registrar pagos en un trabajo cancelado.")

        abono_actual = float(trabajo["abono"] or 0)
        cobro_total = float(trabajo["cobro_total"] or 0)
        saldo_actual = max(cobro_total - abono_actual, 0.0)
        if monto > saldo_actual:
            raise ValueError("El pago no puede ser mayor que el saldo pendiente.")
        nuevo_abono = abono_actual + monto
        saldo = max(cobro_total - nuevo_abono, 0.0)
        estado = "Pagado" if saldo == 0 else "Pendiente"

        pago_id = execute(
            """
            INSERT INTO pagos (trabajo_id, monto, fecha_pago, metodo_pago)
            VALUES (?, ?, ?, ?)
            """,
            (
                trabajo_id,
                monto,
                parse_date_for_db(data.get("fecha_pago")),
                (data.get("metodo_pago") or "").strip(),
            ),
        )

        execute(
            """
            UPDATE trabajos
            SET abono = ?, saldo = ?, estado = ?
            WHERE id = ?
            """,
            (nuevo_abono, saldo, estado, trabajo_id),
        )
        return pago_id

    @staticmethod
    def get_jobs_with_balance() -> list[dict]:
        rows = fetch_all(
            """
            SELECT t.*, c.nombre AS cliente_nombre
            FROM trabajos t
            JOIN clientes c ON c.id = t.cliente_id
            WHERE t.saldo > 0 AND t.estado != 'Cancelado'
            ORDER BY t.saldo DESC, COALESCE(t.fecha_trabajo, '') DESC
            """
        )
        return [dict(row) for row in rows]
