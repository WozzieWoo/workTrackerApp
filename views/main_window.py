from __future__ import annotations

from PySide6.QtCore import Qt
from PySide6.QtWidgets import (
    QApplication,
    QHBoxLayout,
    QLabel,
    QListWidget,
    QListWidgetItem,
    QMainWindow,
    QMessageBox,
    QStackedWidget,
    QVBoxLayout,
    QWidget,
)

from views.backups_view import BackupsView
from views.clients_view import ClientsView
from views.dashboard_view import DashboardView
from views.jobs_view import JobsView
from views.payments_view import PaymentsView
from views.reports_view import ReportsView


class MainWindow(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("Work Tracker")
        self.setMinimumSize(1280, 820)

        central = QWidget()
        self.setCentralWidget(central)
        layout = QHBoxLayout(central)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(0)

        self.sidebar = QListWidget()
        self.sidebar.setObjectName("sidebar")
        self.sidebar.setFixedWidth(240)
        self.sidebar.addItems(
            [
                "Dashboard",
                "Clientes",
                "Trabajos",
                "Pagos pendientes",
                "Reportes",
                "Respaldos",
            ]
        )
        self.sidebar.currentRowChanged.connect(self.switch_page)

        sidebar_container = QWidget()
        sidebar_layout = QVBoxLayout(sidebar_container)
        sidebar_layout.setContentsMargins(18, 18, 18, 18)
        sidebar_title = QLabel("Registro de Trabajos")
        sidebar_title.setStyleSheet("font-size: 18px; font-weight: 700; color: white;")
        sidebar_layout.addWidget(sidebar_title)
        sidebar_layout.addWidget(self.sidebar)

        self.stack = QStackedWidget()

        self.dashboard_view = DashboardView(self)
        self.clients_view = ClientsView(self)
        self.jobs_view = JobsView(self)
        self.payments_view = PaymentsView(self)
        self.reports_view = ReportsView(self)
        self.backups_view = BackupsView(self)

        for page in [
            self.dashboard_view,
            self.clients_view,
            self.jobs_view,
            self.payments_view,
            self.reports_view,
            self.backups_view,
        ]:
            self.stack.addWidget(page)

        layout.addWidget(sidebar_container)
        layout.addWidget(self.stack, 1)
        self.sidebar.setCurrentRow(0)

    def switch_page(self, index: int) -> None:
        if index < 0:
            return
        self.stack.setCurrentIndex(index)
        if index == 0:
            self.dashboard_view.refresh_data()
        elif index == 1:
            self.clients_view.refresh_data()
        elif index == 2:
            self.jobs_view.refresh_data()
        elif index == 3:
            self.payments_view.refresh_data()
        elif index == 4:
            self.reports_view.refresh_data()

    def show_dashboard(self) -> None:
        self.sidebar.setCurrentRow(0)

    def show_clients(self) -> None:
        self.sidebar.setCurrentRow(1)

    def show_jobs(self) -> None:
        self.sidebar.setCurrentRow(2)

    def show_pending_payments(self) -> None:
        self.sidebar.setCurrentRow(3)

    def show_reports(self) -> None:
        self.sidebar.setCurrentRow(4)

    def show_backups(self) -> None:
        self.sidebar.setCurrentRow(5)

    def open_new_client(self) -> None:
        self.show_clients()
        self.clients_view.add_client()

    def open_new_job(self) -> None:
        self.show_jobs()
        self.jobs_view.add_job()

    def refresh_dashboard(self) -> None:
        self.dashboard_view.refresh_data()

    def refresh_all(self) -> None:
        self.dashboard_view.refresh_data()
        self.clients_view.refresh_data()
        self.jobs_view.refresh_data()
        self.payments_view.refresh_data()
        self.reports_view.refresh_data()
