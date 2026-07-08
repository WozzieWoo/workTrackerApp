from __future__ import annotations

from PySide6.QtWidgets import QAbstractItemView, QFrame, QGridLayout, QHBoxLayout, QLabel, QPushButton, QTableWidget, QVBoxLayout, QWidget

from controllers.dashboard_controller import DashboardController
from utils import money
from views.common import fill_table


class DashboardView(QWidget):
    def __init__(self, main_window):
        super().__init__()
        self.main_window = main_window

        self.setObjectName("pageRoot")
        root = QVBoxLayout(self)

        title = QLabel("Dashboard")
        title.setObjectName("titleLabel")
        subtitle = QLabel("Resumen general de la actividad del mes")
        subtitle.setStyleSheet("color: #e4eef8;")
        root.addWidget(title)
        root.addWidget(subtitle)

        metrics_row = QGridLayout()
        self.metric_total_cobrado = self._metric_card("Total cobrado del mes")
        self.metric_cantidad = self._metric_card("Trabajos del mes")
        self.metric_pendiente = self._metric_card("Total pendiente")
        metrics_row.addWidget(self.metric_total_cobrado, 0, 0)
        metrics_row.addWidget(self.metric_cantidad, 0, 1)
        metrics_row.addWidget(self.metric_pendiente, 0, 2)
        root.addLayout(metrics_row)

        quick_bar = QHBoxLayout()
        self.btn_client = QPushButton("Nuevo cliente")
        self.btn_job = QPushButton("Nuevo trabajo")
        self.btn_pending = QPushButton("Pagos pendientes")
        self.btn_client.setObjectName("quickButton")
        self.btn_job.setObjectName("quickButton")
        self.btn_pending.setObjectName("quickButton")
        self.btn_client.clicked.connect(self.main_window.open_new_client)
        self.btn_job.clicked.connect(self.main_window.open_new_job)
        self.btn_pending.clicked.connect(self.main_window.show_pending_payments)
        quick_bar.addWidget(self.btn_client)
        quick_bar.addWidget(self.btn_job)
        quick_bar.addWidget(self.btn_pending)
        quick_bar.addStretch()
        root.addLayout(quick_bar)

        recent_title = QLabel("Últimos trabajos registrados")
        recent_title.setObjectName("sectionLabel")
        root.addWidget(recent_title)

        self.recent_table = QTableWidget(0, 5)
        self.recent_table.setHorizontalHeaderLabels(["ID", "Cliente", "Descripción", "Fecha", "Estado"])
        self.recent_table.setSelectionBehavior(QAbstractItemView.SelectRows)
        self.recent_table.setEditTriggers(QAbstractItemView.NoEditTriggers)
        self.recent_table.setAlternatingRowColors(True)
        root.addWidget(self.recent_table)

        self.refresh_data()

    def _metric_card(self, title: str) -> QWidget:
        card = QFrame()
        card.setObjectName("metricCard")
        card.setFrameShape(QFrame.StyledPanel)
        card.setStyleSheet(
            """
            QFrame#metricCard {
                background: #14283f;
                border: 1px solid #34516c;
            }
            """
        )
        layout = QVBoxLayout(card)
        label = QLabel(title)
        label.setStyleSheet("background: transparent; border: none; color: #e4eef8; font-weight: 600;")
        value = QLabel("$ 0.00")
        value.setStyleSheet("background: transparent; border: none; font-size: 22px; font-weight: 700; color: #ffffff;")
        layout.addWidget(label)
        layout.addWidget(value)
        card.value_label = value
        return card

    def refresh_data(self) -> None:
        data = DashboardController.summary()
        self.metric_total_cobrado.value_label.setText(money(data["total_cobrado_mes"]))
        self.metric_cantidad.value_label.setText(str(data["cantidad_trabajos_mes"]))
        self.metric_pendiente.value_label.setText(money(data["total_pendiente"]))

        fill_table(
            self.recent_table,
            data["ultimos_trabajos"],
            [
                ("ID", "id"),
                ("Cliente", "cliente_nombre"),
                ("Descripción", "descripcion"),
                ("Fecha", "fecha_trabajo"),
                ("Estado", "estado"),
            ],
        )
