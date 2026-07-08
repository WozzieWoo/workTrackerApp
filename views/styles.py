def app_stylesheet() -> str:
    return """
    QWidget {
        font-family: Segoe UI;
        font-size: 12px;
        color: #f8fbff;
    }

    QMainWindow, QWidget#pageRoot {
        background: #102033;
    }

    QLabel#titleLabel {
        font-size: 22px;
        font-weight: 700;
        color: #ffffff;
    }

    QLabel#sectionLabel {
        font-size: 15px;
        font-weight: 600;
        color: #e4eef8;
    }

    QWidget#sidebar {
        background: #12243a;
        color: white;
    }

    QListWidget#sidebar {
        background: #12243a;
        color: white;
        border: none;
        outline: none;
    }

    QListWidget#sidebar::item {
        padding: 12px 10px;
        margin-bottom: 4px;
    }

    QListWidget#sidebar::item:selected {
        background: #1b527f;
    }

    QPushButton {
        background: #1b527f;
        color: white;
        border: none;
        padding: 9px 14px;
        font-weight: 600;
    }

    QPushButton:hover {
        background: #246193;
    }

    QPushButton:pressed {
        background: #173e61;
    }

    QPushButton#secondaryButton {
        background: #27557e;
    }

    QPushButton#dangerButton {
        background: #2d648e;
    }

    QPushButton#quickButton {
        font-size: 13px;
        padding: 12px 16px;
        min-height: 42px;
    }

    QLineEdit, QTextEdit, QComboBox, QDateEdit, QDoubleSpinBox {
        background: #14283f;
        border: 1px solid #34516c;
        padding: 7px 10px;
        selection-background-color: #246193;
        color: #ffffff;
    }

    QComboBox::drop-down {
        border: none;
        width: 24px;
    }

    QTableWidget {
        background: #14283f;
        border: 1px solid #34516c;
        gridline-color: #284766;
        selection-background-color: #246193;
        selection-color: #ffffff;
        color: #ffffff;
        alternate-background-color: #18324a;
    }

    QHeaderView::section {
        background: #1b527f;
        color: #ffffff;
        padding: 8px;
        border: none;
        font-weight: 600;
    }

    QGroupBox {
        border: 1px solid #34516c;
        margin-top: 12px;
        background: #14283f;
    }

    QGroupBox::title {
        subcontrol-origin: margin;
        left: 12px;
        padding: 0 6px;
        color: #ffffff;
        font-weight: 600;
    }

    QMessageBox {
        background: #14283f;
        color: #ffffff;
    }
    """
