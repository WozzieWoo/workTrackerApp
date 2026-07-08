from __future__ import annotations

from PySide6.QtCore import QDate
from PySide6.QtWidgets import (
    QAbstractItemView,
    QComboBox,
    QDateEdit,
    QFileDialog,
    QHBoxLayout,
    QLabel,
    QMessageBox,
    QPushButton,
    QTableWidget,
    QVBoxLayout,
    QWidget,
)

from controllers.client_controller import ClientController
from reports.report_service import export_jobs_to_excel, generate_job_pdf, get_filtered_jobs
from views.common import fill_table, table_selected_id


class ReportsView(QWidget):
    def __init__(self, main_window):
        super().__init__()
        self.main_window = main_window
        self.setObjectName("pageRoot")

        root = QVBoxLayout(self)
        title = QLabel("Reportes")
        title.setObjectName("titleLabel")
        root.addWidget(title)

        filter_bar = QHBoxLayout()
        self.start_date = QDateEdit()
        self.start_date.setCalendarPopup(True)
        self.start_date.setDisplayFormat("yyyy-MM-dd")
        self.start_date.setDate(QDate.currentDate().addMonths(-1))
        self.end_date = QDateEdit()
        self.end_date.setCalendarPopup(True)
        self.end_date.setDisplayFormat("yyyy-MM-dd")
        self.end_date.setDate(QDate.currentDate())
        self.client_filter = QComboBox()
        self.estado_filter = QComboBox()
        self.estado_filter.addItems(["Todos", "Pendiente", "Pagado", "Cancelado"])
        self.btn_filter = QPushButton("Aplicar filtro")
        self.btn_excel = QPushButton("Exportar Excel")
        self.btn_pdf = QPushButton("Generar PDF")

        self.btn_filter.clicked.connect(self.refresh_data)
        self.btn_excel.clicked.connect(self.export_excel)
        self.btn_pdf.clicked.connect(self.generate_pdf)

        filter_bar.addWidget(QLabel("Desde"))
        filter_bar.addWidget(self.start_date)
        filter_bar.addWidget(QLabel("Hasta"))
        filter_bar.addWidget(self.end_date)
        filter_bar.addWidget(self.client_filter)
        filter_bar.addWidget(self.estado_filter)
        filter_bar.addWidget(self.btn_filter)
        filter_bar.addWidget(self.btn_excel)
        filter_bar.addWidget(self.btn_pdf)
        root.addLayout(filter_bar)

        self.table = QTableWidget(0, 8)
        self.table.setSelectionBehavior(QAbstractItemView.SelectRows)
        self.table.setEditTriggers(QAbstractItemView.NoEditTriggers)
        self.table.setAlternatingRowColors(True)
        root.addWidget(self.table)

        self.refresh_clients()
        self.refresh_data()

    def refresh_clients(self) -> None:
        current = self.client_filter.currentData()
        self.client_filter.clear()
        self.client_filter.addItem("Todos los clientes", None)
        for client in ClientController.list_client_options():
            self.client_filter.addItem(client["nombre"], client["id"])
        if current is not None:
            idx = self.client_filter.findData(current)
            if idx >= 0:
                self.client_filter.setCurrentIndex(idx)

    def refresh_data(self) -> None:
        self.refresh_clients()
        rows = get_filtered_jobs(
            start_date=self.start_date.date().toString("yyyy-MM-dd"),
            end_date=self.end_date.date().toString("yyyy-MM-dd"),
            client_id=self.client_filter.currentData() if self.client_filter.currentData() not in (None, 0) else None,
            estado=self.estado_filter.currentText(),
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

    def export_excel(self) -> None:
        file_name, _ = QFileDialog.getSaveFileName(self, "Guardar Excel", "trabajos.xlsx", "Excel (*.xlsx)")
        if not file_name:
            return
        try:
            jobs = get_filtered_jobs(
                self.start_date.date().toString("yyyy-MM-dd"),
                self.end_date.date().toString("yyyy-MM-dd"),
                self.client_filter.currentData() if self.client_filter.currentData() not in (None, 0) else None,
                self.estado_filter.currentText(),
            )
            export_jobs_to_excel(jobs, file_name)
            QMessageBox.information(self, "Reportes", "El archivo Excel se generó correctamente.")
        except Exception as exc:
            QMessageBox.warning(self, "Error", str(exc))

    def generate_pdf(self) -> None:
        job_id = table_selected_id(self.table)
        if not job_id:
            QMessageBox.information(self, "Reportes", "Selecciona un trabajo para generar el comprobante PDF.")
            return
        file_name, _ = QFileDialog.getSaveFileName(self, "Guardar PDF", f"trabajo_{job_id}.pdf", "PDF (*.pdf)")
        if not file_name:
            return
        try:
            generate_job_pdf(job_id, file_name)
            QMessageBox.information(self, "Reportes", "El comprobante PDF se generó correctamente.")
        except Exception as exc:
            QMessageBox.warning(self, "Error", str(exc))

