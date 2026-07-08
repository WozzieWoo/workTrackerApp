from __future__ import annotations

from PySide6.QtCore import Qt
from PySide6.QtWidgets import (
    QAbstractItemView,
    QComboBox,
    QFileDialog,
    QHBoxLayout,
    QLabel,
    QMessageBox,
    QLineEdit,
    QPushButton,
    QTableWidget,
    QVBoxLayout,
    QWidget,
)

from controllers.client_controller import ClientController
from controllers.job_controller import JobController
from controllers.payment_controller import PaymentController
from views.common import fill_table, table_selected_id
from views.dialogs import JobDialog, PhotoDialog, PaymentDialog


class JobsView(QWidget):
    def __init__(self, main_window):
        super().__init__()
        self.main_window = main_window
        self.setObjectName("pageRoot")

        root = QVBoxLayout(self)
        title = QLabel("Trabajos")
        title.setObjectName("titleLabel")
        root.addWidget(title)

        top = QHBoxLayout()
        self.search = QLineEdit()
        self.search.setPlaceholderText("Buscar por descripción o cliente")
        self.client_filter = QComboBox()
        self.estado_filter = QComboBox()
        self.estado_filter.addItems(["Todos", "Pendiente", "Pagado", "Cancelado"])

        self.btn_refresh = QPushButton("Filtrar")
        self.btn_new = QPushButton("Nuevo")
        self.btn_edit = QPushButton("Editar")
        self.btn_delete = QPushButton("Eliminar")
        self.btn_photo = QPushButton("Agregar fotos")
        self.btn_pay = QPushButton("Registrar pago")
        self.btn_delete.setObjectName("dangerButton")

        self.btn_refresh.clicked.connect(self.refresh_data)
        self.btn_new.clicked.connect(self.add_job)
        self.btn_edit.clicked.connect(self.edit_job)
        self.btn_delete.clicked.connect(self.delete_job)
        self.btn_photo.clicked.connect(self.add_photo)
        self.btn_pay.clicked.connect(self.register_payment)
        self.search.returnPressed.connect(self.refresh_data)

        top.addWidget(self.search, 2)
        top.addWidget(self.client_filter, 2)
        top.addWidget(self.estado_filter, 1)
        top.addWidget(self.btn_refresh)
        top.addWidget(self.btn_new)
        top.addWidget(self.btn_edit)
        top.addWidget(self.btn_delete)
        top.addWidget(self.btn_photo)
        top.addWidget(self.btn_pay)
        root.addLayout(top)

        self.table = QTableWidget(0, 8)
        self.table.setSelectionBehavior(QAbstractItemView.SelectRows)
        self.table.setEditTriggers(QAbstractItemView.NoEditTriggers)
        self.table.setAlternatingRowColors(True)
        self.table.doubleClicked.connect(self.edit_job)
        root.addWidget(self.table)

        self.refresh_filters()
        self.refresh_data()

    def refresh_filters(self) -> None:
        current_client = self.client_filter.currentData()
        self.client_filter.clear()
        self.client_filter.addItem("Todos los clientes", None)
        for client in ClientController.list_client_options():
            self.client_filter.addItem(client["nombre"], client["id"])
        if current_client is not None:
            index = self.client_filter.findData(current_client)
            if index >= 0:
                self.client_filter.setCurrentIndex(index)

    def refresh_data(self) -> None:
        self.refresh_filters()
        client_id = self.client_filter.currentData()
        estado = self.estado_filter.currentText()
        rows = JobController.list_jobs(
            search=self.search.text().strip(),
            client_id=client_id if client_id not in (None, 0) else None,
            estado=estado,
        )
        fill_table(
            self.table,
            rows,
            [
                ("ID", "id"),
                ("Cliente", "cliente_nombre"),
                ("Descripción", "descripcion"),
                ("Fecha", "fecha_trabajo"),
                ("Cobro total", "cobro_total"),
                ("Abono", "abono"),
                ("Saldo", "saldo"),
                ("Estado", "estado"),
            ],
        )

    def selected_job_id(self) -> int | None:
        return table_selected_id(self.table)

    def add_job(self) -> None:
        dialog = JobDialog(self)
        if dialog.exec():
            try:
                JobController.create_job(dialog.get_data())
                self.refresh_data()
                self.main_window.refresh_dashboard()
            except Exception as exc:
                QMessageBox.warning(self, "Error", str(exc))

    def edit_job(self, *args) -> None:
        job_id = self.selected_job_id()
        if not job_id:
            QMessageBox.information(self, "Trabajos", "Selecciona un trabajo.")
            return
        job = JobController.get_job(job_id)
        dialog = JobDialog(self, job)
        if dialog.exec():
            try:
                JobController.update_job(job_id, dialog.get_data())
                self.refresh_data()
                self.main_window.refresh_dashboard()
            except Exception as exc:
                QMessageBox.warning(self, "Error", str(exc))

    def delete_job(self) -> None:
        job_id = self.selected_job_id()
        if not job_id:
            QMessageBox.information(self, "Trabajos", "Selecciona un trabajo.")
            return
        reply = QMessageBox.question(self, "Eliminar trabajo", "¿Deseas eliminar este trabajo?")
        if reply == QMessageBox.Yes:
            try:
                JobController.delete_job(job_id)
                self.refresh_data()
                self.main_window.refresh_dashboard()
            except Exception as exc:
                QMessageBox.warning(self, "Error", str(exc))

    def add_photo(self) -> None:
        job_id = self.selected_job_id()
        if not job_id:
            QMessageBox.information(self, "Fotos", "Selecciona un trabajo.")
            return
        dialog = PhotoDialog(self)
        if dialog.exec():
            data = dialog.get_data()
            try:
                JobController.add_photo(job_id, data["source_path"], data["tipo"])
                QMessageBox.information(self, "Fotos", "La foto se agregó correctamente.")
            except Exception as exc:
                QMessageBox.warning(self, "Error", str(exc))

    def register_payment(self) -> None:
        job_id = self.selected_job_id()
        if not job_id:
            QMessageBox.information(self, "Pagos", "Selecciona un trabajo.")
            return
        job = JobController.get_job(job_id)
        if not job or float(job["saldo"] or 0) <= 0 or job["estado"] == "Cancelado":
            QMessageBox.information(self, "Pagos", "Solo puedes registrar pagos en trabajos con saldo pendiente.")
            return
        pending_jobs = JobController.get_pending_jobs()
        dialog = PaymentDialog(self, pending_jobs, job_id=job_id)
        if dialog.exec():
            try:
                PaymentController.register_payment(dialog.get_data())
                self.refresh_data()
                self.main_window.refresh_dashboard()
            except Exception as exc:
                QMessageBox.warning(self, "Error", str(exc))
