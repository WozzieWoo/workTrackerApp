from __future__ import annotations

from datetime import datetime
from pathlib import Path

from database.db import fetch_all, fetch_one
from utils import money


def get_filtered_jobs(
    start_date: str = "",
    end_date: str = "",
    client_id: int | None = None,
    estado: str = "",
) -> list[dict]:
    conditions = []
    params: list[object] = []
    if start_date:
        conditions.append("COALESCE(t.fecha_trabajo, '') >= ?")
        params.append(start_date)
    if end_date:
        conditions.append("COALESCE(t.fecha_trabajo, '') <= ?")
        params.append(end_date)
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


def export_jobs_to_excel(jobs: list[dict], file_path: str | Path) -> Path:
    try:
        from openpyxl import Workbook
        from openpyxl.styles import Font, Alignment, PatternFill
    except ImportError as exc:
        raise RuntimeError("Falta instalar openpyxl. Ejecuta `pip install -r requirements.txt`.") from exc

    file_path = Path(file_path)
    wb = Workbook()
    ws = wb.active
    ws.title = "Trabajos"

    headers = [
        "ID",
        "Cliente",
        "Descripción",
        "Fecha",
        "Cobro total",
        "Abono",
        "Saldo",
        "Estado",
    ]
    ws.append(headers)
    for job in jobs:
        ws.append(
            [
                job.get("id"),
                job.get("cliente_nombre", ""),
                job.get("descripcion", ""),
                job.get("fecha_trabajo", ""),
                float(job.get("cobro_total") or 0),
                float(job.get("abono") or 0),
                float(job.get("saldo") or 0),
                job.get("estado", ""),
            ]
        )

    header_fill = PatternFill("solid", fgColor="1F4E78")
    header_font = Font(color="FFFFFF", bold=True)
    for cell in ws[1]:
        cell.fill = header_fill
        cell.font = header_font
        cell.alignment = Alignment(horizontal="center")

    widths = [8, 24, 36, 14, 14, 14, 14, 14]
    for i, width in enumerate(widths, start=1):
        ws.column_dimensions[chr(64 + i)].width = width

    for row in ws.iter_rows(min_row=2):
        for cell in row:
            cell.alignment = Alignment(vertical="top")

    wb.save(file_path)
    return file_path


def generate_job_pdf(job_id: int, file_path: str | Path) -> Path:
    try:
        from reportlab.lib.pagesizes import A4
        from reportlab.pdfgen import canvas
    except ImportError as exc:
        raise RuntimeError("Falta instalar reportlab. Ejecuta `pip install -r requirements.txt`.") from exc

    file_path = Path(file_path)
    job = fetch_one(
        """
        SELECT t.*, c.nombre AS cliente_nombre, c.telefono, c.direccion, c.observacion
        FROM trabajos t
        JOIN clientes c ON c.id = t.cliente_id
        WHERE t.id = ?
        """,
        (job_id,),
    )
    if not job:
        raise ValueError("No se encontró el trabajo.")

    pagos = fetch_all("SELECT * FROM pagos WHERE trabajo_id = ? ORDER BY fecha_pago ASC, id ASC", (job_id,))
    c = canvas.Canvas(str(file_path), pagesize=A4)
    width, height = A4
    y = height - 50

    def draw(line: str, size: int = 11, bold: bool = False, gap: int = 16) -> None:
        nonlocal y
        c.setFont("Helvetica-Bold" if bold else "Helvetica", size)
        c.drawString(50, y, line)
        y -= gap

    draw("Comprobante de Trabajo", 16, True, 24)
    draw(f"Fecha de emisión: {datetime.now().strftime('%Y-%m-%d %H:%M')}")
    draw(f"Trabajo ID: {job['id']}")
    draw(f"Cliente: {job['cliente_nombre']}")
    draw(f"Teléfono: {job['telefono'] or ''}")
    draw(f"Dirección: {job['direccion'] or ''}")
    draw(f"Descripción: {job['descripcion']}")
    draw(f"Fecha del trabajo: {job['fecha_trabajo'] or ''}")
    draw(f"Cobro total: {money(job['cobro_total'])}")
    draw(f"Abono: {money(job['abono'])}")
    draw(f"Saldo: {money(job['saldo'])}")
    draw(f"Estado: {job['estado']}")
    y -= 8
    draw("Pagos registrados", 12, True, 18)
    for pago in pagos:
        draw(
            f"- {pago['fecha_pago'] or ''} | {money(pago['monto'])} | {pago['metodo_pago'] or ''}",
            10,
            False,
            14,
        )
        if y < 80:
            c.showPage()
            y = height - 50

    c.save()
    return file_path

