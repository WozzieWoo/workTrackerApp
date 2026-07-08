from __future__ import annotations

from datetime import date

from database.db import execute, fetch_all, fetch_one
from utils import today_str


class ClientController:
    @staticmethod
    def list_clients(search: str = "") -> list[dict]:
        if search:
            like = f"%{search.strip()}%"
            rows = fetch_all(
                """
                SELECT * FROM clientes
                WHERE nombre LIKE ? OR telefono LIKE ? OR direccion LIKE ?
                ORDER BY nombre COLLATE NOCASE
                """,
                (like, like, like),
            )
        else:
            rows = fetch_all("SELECT * FROM clientes ORDER BY nombre COLLATE NOCASE")
        return [dict(row) for row in rows]

    @staticmethod
    def get_client(client_id: int) -> dict | None:
        row = fetch_one("SELECT * FROM clientes WHERE id = ?", (client_id,))
        return dict(row) if row else None

    @staticmethod
    def create_client(data: dict) -> int:
        nombre = (data.get("nombre") or "").strip()
        if not nombre:
            raise ValueError("El nombre del cliente es obligatorio.")

        telefono = (data.get("telefono") or "").strip()
        direccion = (data.get("direccion") or "").strip()
        observacion = (data.get("observacion") or "").strip()
        fecha_creacion = (data.get("fecha_creacion") or today_str()).strip()
        return execute(
            """
            INSERT INTO clientes (nombre, telefono, direccion, observacion, fecha_creacion)
            VALUES (?, ?, ?, ?, ?)
            """,
            (nombre, telefono, direccion, observacion, fecha_creacion),
        )

    @staticmethod
    def update_client(client_id: int, data: dict) -> None:
        nombre = (data.get("nombre") or "").strip()
        if not nombre:
            raise ValueError("El nombre del cliente es obligatorio.")

        execute(
            """
            UPDATE clientes
            SET nombre = ?, telefono = ?, direccion = ?, observacion = ?
            WHERE id = ?
            """,
            (
                nombre,
                (data.get("telefono") or "").strip(),
                (data.get("direccion") or "").strip(),
                (data.get("observacion") or "").strip(),
                client_id,
            ),
        )

    @staticmethod
    def delete_client(client_id: int) -> None:
        execute("DELETE FROM clientes WHERE id = ?", (client_id,))

    @staticmethod
    def get_client_history(client_id: int) -> list[dict]:
        rows = fetch_all(
            """
            SELECT t.*, COALESCE(SUM(p.monto), 0) AS total_pagado
            FROM trabajos t
            LEFT JOIN pagos p ON p.trabajo_id = t.id
            WHERE t.cliente_id = ?
            GROUP BY t.id
            ORDER BY t.fecha_trabajo DESC, t.id DESC
            """,
            (client_id,),
        )
        return [dict(row) for row in rows]

    @staticmethod
    def list_client_options() -> list[dict]:
        rows = fetch_all("SELECT id, nombre FROM clientes ORDER BY nombre COLLATE NOCASE")
        return [dict(row) for row in rows]

