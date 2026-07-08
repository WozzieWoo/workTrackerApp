from __future__ import annotations

from pathlib import Path

from PySide6.QtWidgets import (
    QFileDialog,
    QHBoxLayout,
    QLabel,
    QMessageBox,
    QPushButton,
    QTextEdit,
    QVBoxLayout,
    QWidget,
)

from controllers.backup_controller import BackupController
from database.db import seed_sample_data
from utils import USER_DATA_DIR, ensure_dir


class BackupsView(QWidget):
    def __init__(self, main_window):
        super().__init__()
        self.main_window = main_window
        self.setObjectName("pageRoot")

        root = QVBoxLayout(self)
        title = QLabel("Respaldos")
        title.setObjectName("titleLabel")
        root.addWidget(title)

        self.info = QTextEdit()
        self.info.setReadOnly(True)
        self.info.setFixedHeight(120)
        self.info.setPlainText(
            "Desde aquí puedes crear una copia de seguridad de la base de datos SQLite, "
            "restaurar una copia existente o cargar datos de prueba opcionales."
        )
        root.addWidget(self.info)

        bar = QHBoxLayout()
        self.btn_backup = QPushButton("Respaldar base de datos")
        self.btn_restore = QPushButton("Restaurar respaldo")
        self.btn_seed = QPushButton("Cargar datos de prueba")
        self.btn_backup.clicked.connect(self.create_backup)
        self.btn_restore.clicked.connect(self.restore_backup)
        self.btn_seed.clicked.connect(self.load_seed_data)
        bar.addWidget(self.btn_backup)
        bar.addWidget(self.btn_restore)
        bar.addWidget(self.btn_seed)
        bar.addStretch()
        root.addLayout(bar)

    def create_backup(self) -> None:
        folder = QFileDialog.getExistingDirectory(self, "Elegir carpeta destino", str(USER_DATA_DIR))
        if not folder:
            return
        try:
            destination = BackupController.create_backup(folder)
            QMessageBox.information(self, "Respaldos", f"Respaldo creado en:\n{destination}")
        except Exception as exc:
            QMessageBox.warning(self, "Error", str(exc))

    def restore_backup(self) -> None:
        file_name, _ = QFileDialog.getOpenFileName(self, "Seleccionar respaldo", str(USER_DATA_DIR), "SQLite (*.db)")
        if not file_name:
            return
        reply = QMessageBox.question(
            self,
            "Restaurar respaldo",
            "Se reemplazará la base de datos actual. ¿Deseas continuar?",
        )
        if reply != QMessageBox.Yes:
            return
        try:
            BackupController.restore_backup(file_name)
            self.main_window.refresh_all()
            QMessageBox.information(self, "Respaldos", "La base de datos se restauró correctamente.")
        except Exception as exc:
            QMessageBox.warning(self, "Error", str(exc))

    def load_seed_data(self) -> None:
        reply = QMessageBox.question(
            self,
            "Datos de prueba",
            "Esto cargará clientes y trabajos de ejemplo si la base está vacía. ¿Continuar?",
        )
        if reply != QMessageBox.Yes:
            return
        try:
            seed_sample_data()
            self.main_window.refresh_all()
            QMessageBox.information(self, "Respaldos", "Datos de prueba cargados.")
        except Exception as exc:
            QMessageBox.warning(self, "Error", str(exc))
