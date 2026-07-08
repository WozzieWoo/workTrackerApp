from __future__ import annotations

from PySide6.QtWidgets import (
    QAbstractItemView,
    QHBoxLayout,
    QLabel,
    QMessageBox,
    QPushButton,
    QTableWidget,
    QVBoxLayout,
    QWidget,
)

from controllers.job_controller import JobController
from controllers.payment_controller import PaymentController
from views.common import fill_table, table_selected_id
from views.dialogs import PaymentDialog


class PaymentsView(QWidget):
    def __init__(self, main_window):
        super().__init__()
        self.main_window = main_window
        self.setObjectName("pageRoot")

        root = QVBoxLayout(self)
        title = QLabel("Pagos pendientes")
        title.setObjectName("titleLabel")
        root.addWidget(title)

        bar = QHBoxLayout()
        self.btn_refresh = QPushButton("Actualizar")
        self.btn_pay = QPushButton("Registrar pago")
        self.btn_refresh.clicked.connect(self.refresh_data)
        self.btn_pay.clicked.connect(self.register_payment)
        bar.addWidget(self.btn_refresh)
        bar.addWidget(self.btn_pay)
        bar.addStretch()
        root.addLayout(bar)

        self.table = QTableWidget(0, 7)
        self.table.setSelectionBehavior(QAbstractItemView.SelectRows)
        self.table.setEditTriggers(QAbstractItemView.NoEditTriggers)
        self.table.setAlternatingRowColors(True)
        self.table.doubleClicked.connect(self.register_payment)
        root.addWidget(self.table)

        self.refresh_data()

    def refresh_data(self) -> None:
        rows = JobController.get_pending_jobs()
        fill_table(
            self.table,
            rows,
            [
                ("ID", "id"),
                ("Cliente", "cliente_nombre"),
                ("Descripción", "descripcion"),
                ("Fecha", "fecha_trabajo"),
                ("Cobro total", "cobro_total"),
                ("Saldo", "saldo"),
                ("Estado", "estado"),
            ],
        )

    def register_payment(self, *args) -> None:
        job_id = table_selected_id(self.table)
        if not job_id:
            QMessageBox.information(self, "Pagos", "Selecciona un trabajo.")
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
