from __future__ import annotations

import sqlite3
from pathlib import Path
from typing import Any, Iterable

from utils import ASSETS_DIR, DB_DIR, PHOTOS_DIR, ensure_dir, today_str


ensure_dir(DB_DIR)
DB_PATH = DB_DIR / "registro_trabajos.db"


def get_connection() -> sqlite3.Connection:
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys = ON")
    return conn


def init_db() -> None:
    ensure_dir(ASSETS_DIR)
    ensure_dir(PHOTOS_DIR)
    ensure_dir(PHOTOS_DIR / "antes")
    ensure_dir(PHOTOS_DIR / "despues")

    schema = """
    CREATE TABLE IF NOT EXISTS clientes (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        nombre TEXT NOT NULL,
        telefono TEXT,
        direccion TEXT,
        observacion TEXT,
        fecha_creacion TEXT
    );

    CREATE TABLE IF NOT EXISTS trabajos (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        cliente_id INTEGER NOT NULL,
        descripcion TEXT NOT NULL,
        fecha_trabajo TEXT,
        cobro_total REAL DEFAULT 0,
        abono REAL DEFAULT 0,
        saldo REAL DEFAULT 0,
        estado TEXT DEFAULT 'Pendiente',
        FOREIGN KEY(cliente_id) REFERENCES clientes(id) ON DELETE CASCADE
    );

    CREATE TABLE IF NOT EXISTS pagos (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        trabajo_id INTEGER NOT NULL,
        monto REAL NOT NULL,
        fecha_pago TEXT,
        metodo_pago TEXT,
        FOREIGN KEY(trabajo_id) REFERENCES trabajos(id) ON DELETE CASCADE
    );

    CREATE TABLE IF NOT EXISTS fotos_trabajo (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        trabajo_id INTEGER NOT NULL,
        ruta_foto TEXT NOT NULL,
        tipo TEXT,
        FOREIGN KEY(trabajo_id) REFERENCES trabajos(id) ON DELETE CASCADE
    );
    """

    with get_connection() as conn:
        conn.executescript(schema)
        conn.commit()


def execute(query: str, params: Iterable[Any] = ()) -> int:
    with get_connection() as conn:
        cur = conn.execute(query, tuple(params))
        conn.commit()
        return cur.lastrowid


def executemany(query: str, params_list: Iterable[Iterable[Any]]) -> None:
    with get_connection() as conn:
        conn.executemany(query, [tuple(params) for params in params_list])
        conn.commit()


def fetch_all(query: str, params: Iterable[Any] = ()) -> list[sqlite3.Row]:
    with get_connection() as conn:
        cur = conn.execute(query, tuple(params))
        return cur.fetchall()


def fetch_one(query: str, params: Iterable[Any] = ()) -> sqlite3.Row | None:
    with get_connection() as conn:
        cur = conn.execute(query, tuple(params))
        return cur.fetchone()


def seed_sample_data() -> None:
    if fetch_one("SELECT id FROM clientes LIMIT 1"):
        return

    clientes = [
        ("Juan Pérez", "912345678", "Av. Central 123", "Cliente frecuente", today_str()),
        ("María Soto", "987654321", "Calle Norte 456", "Pago al contado", today_str()),
        ("Constructora Andina", "22223333", "Sector Industrial", "Trabajo por contrato", today_str()),
    ]
    client_ids: list[int] = []
    for cliente in clientes:
        client_ids.append(
            execute(
                """
                INSERT INTO clientes (nombre, telefono, direccion, observacion, fecha_creacion)
                VALUES (?, ?, ?, ?, ?)
                """,
                cliente,
            )
        )

    trabajos = [
        (client_ids[0], "Cambio de chapa principal", today_str(), 85000, 30000, 55000, "Pendiente"),
        (client_ids[1], "Instalación de luminaria exterior", today_str(), 120000, 120000, 0, "Pagado"),
        (client_ids[2], "Mantención de portón eléctrico", today_str(), 200000, 50000, 150000, "Pendiente"),
    ]
    for trabajo in trabajos:
        execute(
            """
            INSERT INTO trabajos (cliente_id, descripcion, fecha_trabajo, cobro_total, abono, saldo, estado)
            VALUES (?, ?, ?, ?, ?, ?, ?)
            """,
            trabajo,
        )


def backup_database(destination: Path) -> None:
    ensure_dir(destination.parent)
    with get_connection() as conn:
        dest_conn = sqlite3.connect(destination)
        try:
            conn.backup(dest_conn)
        finally:
            dest_conn.close()
