from __future__ import annotations

from PySide6.QtCore import Qt
from PySide6.QtWidgets import (
    QAbstractItemView,
    QHBoxLayout,
    QLabel,
    QLineEdit,
    QMessageBox,
    QPushButton,
    QTableWidget,
    QVBoxLayout,
    QWidget,
    QGroupBox,
)

from controllers.client_controller import ClientController
from views.common import fill_table, table_selected_id
from views.dialogs import ClientDialog


class ClientsView(QWidget):
    def __init__(self, main_window):
        super().__init__()
        self.main_window = main_window
        self.setObjectName("pageRoot")

        root = QVBoxLayout(self)
        title = QLabel("Clientes")
        title.setObjectName("titleLabel")
        root.addWidget(title)

        top = QHBoxLayout()
        self.search = QLineEdit()
        self.search.setPlaceholderText("Buscar por nombre, teléfono o dirección")
        self.btn_search = QPushButton("Buscar")
        self.btn_new = QPushButton("Nuevo")
        self.btn_edit = QPushButton("Editar")
        self.btn_delete = QPushButton("Eliminar")
        self.btn_delete.setObjectName("dangerButton")
        self.btn_search.clicked.connect(self.refresh_data)
        self.btn_new.clicked.connect(self.add_client)
        self.btn_edit.clicked.connect(self.edit_client)
        self.btn_delete.clicked.connect(self.delete_client)
        self.search.returnPressed.connect(self.refresh_data)
        top.addWidget(self.search, 3)
        top.addWidget(self.btn_search)
        top.addWidget(self.btn_new)
        top.addWidget(self.btn_edit)
        top.addWidget(self.btn_delete)
        root.addLayout(top)

        self.table = QTableWidget(0, 6)
        self.table.setSelectionBehavior(QAbstractItemView.SelectRows)
        self.table.setEditTriggers(QAbstractItemView.NoEditTriggers)
        self.table.setAlternatingRowColors(True)
        self.table.itemSelectionChanged.connect(self.load_history_for_selection)
        self.table.doubleClicked.connect(self.edit_client)
        root.addWidget(self.table, 2)

        history_box = QGroupBox("Historial de trabajos del cliente seleccionado")
        history_layout = QVBoxLayout(history_box)
        self.history_table = QTableWidget(0, 6)
        self.history_table.setSelectionBehavior(QAbstractItemView.SelectRows)
        self.history_table.setEditTriggers(QAbstractItemView.NoEditTriggers)
        self.history_table.setAlternatingRowColors(True)
        history_layout.addWidget(self.history_table)
        root.addWidget(history_box, 1)

        self.refresh_data()

    def refresh_data(self) -> None:
        rows = ClientController.list_clients(self.search.text())
        fill_table(
            self.table,
            rows,
            [
                ("ID", "id"),
                ("Nombre", "nombre"),
                ("Teléfono", "telefono"),
                ("Dirección", "direccion"),
                ("Observación", "observacion"),
                ("Fecha creación", "fecha_creacion"),
            ],
        )
        self.load_history_for_selection()

    def selected_client_id(self) -> int | None:
        return table_selected_id(self.table)

    def load_history_for_selection(self) -> None:
        client_id = self.selected_client_id()
        if not client_id:
            self.history_table.setRowCount(0)
            self.history_table.setColumnCount(0)
            return
        history = ClientController.get_client_history(client_id)
        fill_table(
            self.history_table,
            history,
            [
                ("ID", "id"),
                ("Descripción", "descripcion"),
                ("Fecha", "fecha_trabajo"),
                ("Cobro total", "cobro_total"),
                ("Saldo", "saldo"),
                ("Estado", "estado"),
            ],
        )

    def add_client(self) -> None:
        dialog = ClientDialog(self)
        if dialog.exec():
            try:
                ClientController.create_client(dialog.get_data())
                self.refresh_data()
                self.main_window.refresh_dashboard()
            except Exception as exc:
                QMessageBox.warning(self, "Error", str(exc))

    def edit_client(self, *args) -> None:
        client_id = self.selected_client_id()
        if not client_id:
            QMessageBox.information(self, "Clientes", "Selecciona un cliente.")
            return
        client = ClientController.get_client(client_id)
        dialog = ClientDialog(self, client)
        if dialog.exec():
            try:
                ClientController.update_client(client_id, dialog.get_data())
                self.refresh_data()
                self.main_window.refresh_dashboard()
            except Exception as exc:
                QMessageBox.warning(self, "Error", str(exc))

    def delete_client(self) -> None:
        client_id = self.selected_client_id()
        if not client_id:
            QMessageBox.information(self, "Clientes", "Selecciona un cliente.")
            return
        reply = QMessageBox.question(
            self,
            "Eliminar cliente",
            "Esta acción eliminará también sus trabajos y pagos asociados. ¿Deseas continuar?",
        )
        if reply == QMessageBox.Yes:
            try:
                ClientController.delete_client(client_id)
                self.refresh_data()
                self.main_window.refresh_dashboard()
            except Exception as exc:
                QMessageBox.warning(self, "Error", str(exc))
