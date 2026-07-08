from __future__ import annotations

from PySide6.QtCore import QDate
from PySide6.QtWidgets import (
    QComboBox,
    QDateEdit,
    QDialog,
    QDialogButtonBox,
    QFileDialog,
    QFormLayout,
    QDoubleSpinBox,
    QHBoxLayout,
    QLabel,
    QLineEdit,
    QMessageBox,
    QPushButton,
    QTextEdit,
    QVBoxLayout,
    QWidget,
)

from controllers.client_controller import ClientController
from controllers.job_controller import JobController
from utils import money, today_str


class ClientDialog(QDialog):
    def __init__(self, parent=None, client: dict | None = None):
        super().__init__(parent)
        self.setWindowTitle("Cliente")
        self.setMinimumWidth(460)
        self._client = client or {}
        self.nombre = QLineEdit(self._client.get("nombre", ""))
        self.telefono = QLineEdit(self._client.get("telefono", ""))
        self.direccion = QLineEdit(self._client.get("direccion", ""))
        self.observacion = QTextEdit(self._client.get("observacion", ""))
        self.observacion.setFixedHeight(90)
        self.fecha = QLineEdit(self._client.get("fecha_creacion", today_str()))
        self.fecha.setReadOnly(True)

        form = QFormLayout()
        form.addRow("Nombre *", self.nombre)
        form.addRow("Teléfono", self.telefono)
        form.addRow("Dirección", self.direccion)
        form.addRow("Observación", self.observacion)
        form.addRow("Fecha creación", self.fecha)

        buttons = QDialogButtonBox(QDialogButtonBox.Cancel | QDialogButtonBox.Save)
        buttons.accepted.connect(self.accept)
        buttons.rejected.connect(self.reject)

        layout = QVBoxLayout(self)
        layout.addLayout(form)
        layout.addWidget(buttons)

    def get_data(self) -> dict:
        return {
            "nombre": self.nombre.text(),
            "telefono": self.telefono.text(),
            "direccion": self.direccion.text(),
            "observacion": self.observacion.toPlainText(),
            "fecha_creacion": self.fecha.text(),
        }

    def accept(self) -> None:
        if not self.nombre.text().strip():
            QMessageBox.warning(self, "Validación", "El nombre es obligatorio.")
            return
        super().accept()


class JobDialog(QDialog):
    def __init__(self, parent=None, job: dict | None = None):
        super().__init__(parent)
        self.setWindowTitle("Trabajo")
        self.setMinimumWidth(560)
        self._job = job or {}

        self.cliente = QComboBox()
        self.refresh_clients()
        client_id = self._job.get("cliente_id")
        if client_id:
            index = self.cliente.findData(client_id)
            if index >= 0:
                self.cliente.setCurrentIndex(index)

        self.descripcion = QTextEdit(self._job.get("descripcion", ""))
        self.descripcion.setFixedHeight(110)
        self.fecha = QDateEdit()
        self.fecha.setCalendarPopup(True)
        self.fecha.setDisplayFormat("yyyy-MM-dd")
        self.fecha.setDate(QDate.currentDate())
        if self._job.get("fecha_trabajo"):
            self.fecha.setDate(QDate.fromString(self._job.get("fecha_trabajo"), "yyyy-MM-dd"))

        self.cobro_total = QDoubleSpinBox()
        self.cobro_total.setMaximum(999999999)
        self.cobro_total.setDecimals(2)
        self.cobro_total.setPrefix("$ ")
        self.cobro_total.setValue(float(self._job.get("cobro_total") or 0))

        self.abono = QDoubleSpinBox()
        self.abono.setMaximum(999999999)
        self.abono.setDecimals(2)
        self.abono.setPrefix("$ ")
        self.abono.setValue(float(self._job.get("abono") or 0))

        self.estado = QComboBox()
        self.estado.addItems(["Pendiente", "Pagado", "Cancelado"])
        estado = self._job.get("estado")
        if estado:
            index = self.estado.findText(estado)
            if index >= 0:
                self.estado.setCurrentIndex(index)

        self.saldo_label = QLabel()
        self._update_saldo()
        self.cobro_total.valueChanged.connect(self._update_saldo)
        self.abono.valueChanged.connect(self._update_saldo)

        form = QFormLayout()
        form.addRow("Cliente *", self.cliente)
        form.addRow("Descripción *", self.descripcion)
        form.addRow("Fecha trabajo", self.fecha)
        form.addRow("Cobro total", self.cobro_total)
        form.addRow("Abono", self.abono)
        form.addRow("Saldo", self.saldo_label)
        form.addRow("Estado", self.estado)

        buttons = QDialogButtonBox(QDialogButtonBox.Cancel | QDialogButtonBox.Save)
        buttons.accepted.connect(self.accept)
        buttons.rejected.connect(self.reject)

        layout = QVBoxLayout(self)
        layout.addLayout(form)
        layout.addWidget(buttons)

    def refresh_clients(self) -> None:
        self.cliente.clear()
        for client in ClientController.list_client_options():
            self.cliente.addItem(client["nombre"], client["id"])

    def _update_saldo(self) -> None:
        saldo = max(self.cobro_total.value() - self.abono.value(), 0)
        self.saldo_label.setText(money(saldo))

    def get_data(self) -> dict:
        return {
            "cliente_id": self.cliente.currentData(),
            "descripcion": self.descripcion.toPlainText(),
            "fecha_trabajo": self.fecha.date().toString("yyyy-MM-dd"),
            "cobro_total": self.cobro_total.value(),
            "abono": self.abono.value(),
            "estado": self.estado.currentText(),
        }

    def accept(self) -> None:
        if self.cliente.currentData() is None:
            QMessageBox.warning(self, "Validación", "Debes seleccionar un cliente.")
            return
        if not self.descripcion.toPlainText().strip():
            QMessageBox.warning(self, "Validación", "La descripción es obligatoria.")
            return
        if self.cobro_total.value() < 0 or self.abono.value() < 0:
            QMessageBox.warning(self, "Validación", "Los importes no pueden ser negativos.")
            return
        if self.abono.value() > self.cobro_total.value():
            QMessageBox.warning(self, "Validación", "El abono no puede ser mayor al cobro total.")
            return
        super().accept()


class PaymentDialog(QDialog):
    def __init__(self, parent=None, jobs: list[dict] | None = None, job_id: int | None = None):
        super().__init__(parent)
        self.setWindowTitle("Registrar pago")
        self.setMinimumWidth(460)
        self._jobs = jobs or JobController.get_pending_jobs()

        self.trabajo = QComboBox()
        for job in self._jobs:
            label = f"#{job['id']} - {job['cliente_nombre']} - {job['descripcion'][:40]}"
            self.trabajo.addItem(label, job["id"])
        if job_id:
            index = self.trabajo.findData(job_id)
            if index >= 0:
                self.trabajo.setCurrentIndex(index)

        self.monto = QDoubleSpinBox()
        self.monto.setMaximum(999999999)
        self.monto.setDecimals(2)
        self.monto.setPrefix("$ ")
        self.monto.setValue(0)

        self.fecha = QDateEdit()
        self.fecha.setCalendarPopup(True)
        self.fecha.setDisplayFormat("yyyy-MM-dd")
        self.fecha.setDate(QDate.currentDate())

        self.metodo = QLineEdit()

        form = QFormLayout()
        form.addRow("Trabajo *", self.trabajo)
        form.addRow("Monto *", self.monto)
        form.addRow("Fecha pago", self.fecha)
        form.addRow("Método de pago", self.metodo)

        buttons = QDialogButtonBox(QDialogButtonBox.Cancel | QDialogButtonBox.Save)
        buttons.accepted.connect(self.accept)
        buttons.rejected.connect(self.reject)

        layout = QVBoxLayout(self)
        layout.addLayout(form)
        layout.addWidget(buttons)

    def get_data(self) -> dict:
        return {
            "trabajo_id": self.trabajo.currentData(),
            "monto": self.monto.value(),
            "fecha_pago": self.fecha.date().toString("yyyy-MM-dd"),
            "metodo_pago": self.metodo.text(),
        }

    def accept(self) -> None:
        if self.trabajo.currentData() is None:
            QMessageBox.warning(self, "Validación", "Debes seleccionar un trabajo.")
            return
        if self.monto.value() <= 0:
            QMessageBox.warning(self, "Validación", "El monto debe ser mayor que cero.")
            return
        super().accept()


class PhotoDialog(QDialog):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setWindowTitle("Agregar foto")
        self.setMinimumWidth(500)

        self.path = QLineEdit()
        self.path.setReadOnly(True)
        browse = QPushButton("Buscar")
        browse.clicked.connect(self._browse)

        path_row_widget = QWidget()
        path_row = QHBoxLayout(path_row_widget)
        path_row.setContentsMargins(0, 0, 0, 0)
        path_row.addWidget(self.path)
        path_row.addWidget(browse)

        self.tipo = QComboBox()
        self.tipo.addItems(["antes", "despues"])

        form = QFormLayout()
        form.addRow("Archivo de imagen *", path_row_widget)
        form.addRow("Tipo", self.tipo)

        buttons = QDialogButtonBox(QDialogButtonBox.Cancel | QDialogButtonBox.Save)
        buttons.accepted.connect(self.accept)
        buttons.rejected.connect(self.reject)

        layout = QVBoxLayout(self)
        layout.addLayout(form)
        layout.addWidget(buttons)

    def _browse(self) -> None:
        file_name, _ = QFileDialog.getOpenFileName(
            self,
            "Seleccionar imagen",
            "",
            "Imágenes (*.png *.jpg *.jpeg *.bmp *.webp)",
        )
        if file_name:
            self.path.setText(file_name)

    def get_data(self) -> dict:
        return {
            "source_path": self.path.text(),
            "tipo": self.tipo.currentText(),
        }

    def accept(self) -> None:
        if not self.path.text().strip():
            QMessageBox.warning(self, "Validación", "Debes seleccionar un archivo de imagen.")
            return
        super().accept()
