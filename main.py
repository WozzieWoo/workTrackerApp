from __future__ import annotations

import sys

from PySide6.QtWidgets import QApplication, QMessageBox

from database.db import init_db
from views.main_window import MainWindow
from views.styles import app_stylesheet


def exception_hook(exc_type, exc_value, exc_traceback):
    QMessageBox.critical(None, "Error inesperado", f"{exc_type.__name__}: {exc_value}")
    sys.__excepthook__(exc_type, exc_value, exc_traceback)


def main() -> int:
    init_db()
    app = QApplication(sys.argv)
    app.setStyleSheet(app_stylesheet())
    sys.excepthook = exception_hook

    window = MainWindow()
    window.show()
    return app.exec()


if __name__ == "__main__":
    raise SystemExit(main())

