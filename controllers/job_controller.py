from __future__ import annotations

import os
from pathlib import Path

from database.db import execute, fetch_all, fetch_one
from utils import PHOTOS_DIR, copy_file_to_folder, parse_date_for_db, safe_float, today_str


class JobController:
    @staticmethod
    def list_jobs(search: str = "", client_id: int | None = None, estado: str = "") -> list[dict]:
        conditions = []
        params: list[object] = []
        if search:
            conditions.append("(t.descripcion LIKE ? OR c.nombre LIKE ?)")
            like = f"%{search.strip()}%"
            params.extend([like, like])
        if client_id:
            conditions.append("t.cliente_id = ?")
            params.append(client_id)
        if estado and estado != "Todos":
            conditions.append("t.estado = ?")
            params.append(estado)

        where = "WHERE " + " AND ".join(conditions) if conditions else ""
        rows = fetch_all(
            f"""
            SELECT t.*, c.nombre AS cliente_nombre
            FROM trabajos t
            JOIN clientes c ON c.id = t.cliente_id
            {where}
            ORDER BY COALESCE(t.fecha_trabajo, '') DESC, t.id DESC
            """,
            params,
        )
        return [dict(row) for row in rows]

    @staticmethod
    def get_job(job_id: int) -> dict | None:
        row = fetch_one(
            """
            SELECT t.*, c.nombre AS cliente_nombre
            FROM trabajos t
            JOIN clientes c ON c.id = t.cliente_id
            WHERE t.id = ?
            """,
            (job_id,),
        )
        return dict(row) if row else None

    @staticmethod
    def create_job(data: dict) -> int:
        cliente_id = int(data.get("cliente_id") or 0)
        descripcion = (data.get("descripcion") or "").strip()
        if not cliente_id:
            raise ValueError("Debes seleccionar un cliente.")
        if not descripcion:
            raise ValueError("La descripción del trabajo es obligatoria.")

        cobro_total = safe_float(data.get("cobro_total"), 0.0)
        abono = safe_float(data.get("abono"), 0.0)
        if cobro_total < 0 or abono < 0:
            raise ValueError("Los importes no pueden ser negativos.")
        if abono > cobro_total:
            raise ValueError("El abono no puede ser mayor al cobro total.")

        saldo = max(cobro_total - abono, 0.0)
        estado_in = (data.get("estado") or "").strip()
        if estado_in == "Cancelado":
            estado = "Cancelado"
        else:
            estado = "Pagado" if saldo == 0 else "Pendiente"

        fecha_trabajo = parse_date_for_db(data.get("fecha_trabajo"))
        return execute(
            """
            INSERT INTO trabajos (cliente_id, descripcion, fecha_trabajo, cobro_total, abono, saldo, estado)
            VALUES (?, ?, ?, ?, ?, ?, ?)
            """,
            (cliente_id, descripcion, fecha_trabajo, cobro_total, abono, saldo, estado),
        )

    @staticmethod
    def update_job(job_id: int, data: dict) -> None:
        cliente_id = int(data.get("cliente_id") or 0)
        descripcion = (data.get("descripcion") or "").strip()
        if not cliente_id:
            raise ValueError("Debes seleccionar un cliente.")
        if not descripcion:
            raise ValueError("La descripción del trabajo es obligatoria.")

        cobro_total = safe_float(data.get("cobro_total"), 0.0)
        abono = safe_float(data.get("abono"), 0.0)
        if cobro_total < 0 or abono < 0:
            raise ValueError("Los importes no pueden ser negativos.")
        if abono > cobro_total:
            raise ValueError("El abono no puede ser mayor al cobro total.")

        saldo = max(cobro_total - abono, 0.0)
        estado_in = (data.get("estado") or "").strip()
        if estado_in == "Cancelado":
            estado = "Cancelado"
        else:
            estado = "Pagado" if saldo == 0 else "Pendiente"

        execute(
            """
            UPDATE trabajos
            SET cliente_id = ?, descripcion = ?, fecha_trabajo = ?, cobro_total = ?, abono = ?, saldo = ?, estado = ?
            WHERE id = ?
            """,
            (
                cliente_id,
                descripcion,
                parse_date_for_db(data.get("fecha_trabajo")),
                cobro_total,
                abono,
                saldo,
                estado,
                job_id,
            ),
        )

    @staticmethod
    def delete_job(job_id: int) -> None:
        execute("DELETE FROM trabajos WHERE id = ?", (job_id,))

    @staticmethod
    def get_job_photos(job_id: int) -> list[dict]:
        rows = fetch_all("SELECT * FROM fotos_trabajo WHERE trabajo_id = ? ORDER BY id DESC", (job_id,))
        return [dict(row) for row in rows]

    @staticmethod
    def add_photo(job_id: int, source_path: str, tipo: str) -> int:
        tipo = tipo if tipo in ("antes", "despues") else "antes"
        folder = PHOTOS_DIR / tipo
        destination = copy_file_to_folder(source_path, folder, prefix=f"trabajo_{job_id}")
        return execute(
            """
            INSERT INTO fotos_trabajo (trabajo_id, ruta_foto, tipo)
            VALUES (?, ?, ?)
            """,
            (job_id, str(destination), tipo),
        )

    @staticmethod
    def get_pending_jobs() -> list[dict]:
        rows = fetch_all(
            """
            SELECT t.*, c.nombre AS cliente_nombre
            FROM trabajos t
            JOIN clientes c ON c.id = t.cliente_id
            WHERE t.estado = 'Pendiente' AND t.saldo > 0
            ORDER BY COALESCE(t.fecha_trabajo, '') DESC, t.id DESC
            """
        )
        return [dict(row) for row in rows]

    @staticmethod
    def get_latest_jobs(limit: int = 5) -> list[dict]:
        rows = fetch_all(
            """
            SELECT t.*, c.nombre AS cliente_nombre
            FROM trabajos t
            JOIN clientes c ON c.id = t.cliente_id
            ORDER BY COALESCE(t.fecha_trabajo, '') DESC, t.id DESC
            LIMIT ?
            """,
            (limit,),
        )
        return [dict(row) for row in rows]
