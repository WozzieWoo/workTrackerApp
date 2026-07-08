from __future__ import annotations

from PySide6.QtCore import Qt
from PySide6.QtWidgets import QHeaderView, QTableWidget, QTableWidgetItem


def fill_table(table: QTableWidget, rows: list[dict], columns: list[tuple[str, str]]) -> None:
    table.setRowCount(len(rows))
    table.setColumnCount(len(columns))
    table.setHorizontalHeaderLabels([header for header, _ in columns])
    for row_index, row in enumerate(rows):
        for col_index, (_, key) in enumerate(columns):
            value = row.get(key, "")
            item = QTableWidgetItem("" if value is None else str(value))
            if col_index == 0:
                item.setData(Qt.UserRole, row.get("id"))
            table.setItem(row_index, col_index, item)
    table.setSortingEnabled(False)
    if columns:
        table.setColumnHidden(0, True)
    header = table.horizontalHeader()
    header.setSectionResizeMode(QHeaderView.Stretch)
    table.resizeRowsToContents()


def table_selected_id(table: QTableWidget) -> int | None:
    row = table.currentRow()
    if row < 0:
        return None
    item = table.item(row, 0)
    if not item:
        return None
    try:
        return int(item.data(Qt.UserRole) or item.text())
    except (TypeError, ValueError):
        return None
