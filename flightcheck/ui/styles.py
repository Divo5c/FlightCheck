"""QSS Styles für FlightCheck"""

MAIN_STYLE = """
QMainWindow {
    background-color: #f5f5f5;
}

QWidget {
    font-family: 'Segoe UI', Arial, sans-serif;
    font-size: 13px;
    color: #333333;
}

QPushButton {
    background-color: #2196F3;
    color: white;
    border: none;
    padding: 8px 16px;
    border-radius: 4px;
    font-weight: 500;
}

QPushButton:hover {
    background-color: #1976D2;
}

QPushButton:pressed {
    background-color: #0D47A1;
}

QPushButton:disabled {
    background-color: #BDBDBD;
    color: #757575;
}

QPushButton#dangerButton {
    background-color: #f44336;
}

QPushButton#dangerButton:hover {
    background-color: #d32f2f;
}

QPushButton#secondaryButton {
    background-color: #757575;
}

QPushButton#secondaryButton:hover {
    background-color: #616161;
}

QLineEdit, QTextEdit, QComboBox, QSpinBox, QDoubleSpinBox, QDateEdit, QTimeEdit {
    border: 1px solid #BDBDBD;
    border-radius: 4px;
    padding: 6px;
    background-color: white;
}

QLineEdit:focus, QTextEdit:focus, QComboBox:focus, QSpinBox:focus, QDoubleSpinBox:focus {
    border: 2px solid #2196F3;
}

QListWidget, QTreeWidget, QTableWidget {
    border: 1px solid #BDBDBD;
    border-radius: 4px;
    background-color: white;
    alternate-background-color: #fafafa;
}

QListWidget::item, QTreeWidget::item {
    padding: 8px;
    border-bottom: 1px solid #EEEEEE;
}

QListWidget::item:selected, QTreeWidget::item:selected {
    background-color: #E3F2FD;
    color: #1565C0;
}

QListWidget::item:hover, QTreeWidget::item:hover {
    background-color: #F5F5F5;
}

QHeaderView::section {
    background-color: #E0E0E0;
    padding: 8px;
    border: none;
    border-right: 1px solid #BDBDBD;
    font-weight: 600;
}

QTabWidget::pane {
    border: 1px solid #BDBDBD;
    border-radius: 4px;
    background-color: white;
}

QTabBar::tab {
    background-color: #E0E0E0;
    padding: 10px 20px;
    margin-right: 2px;
    border-top-left-radius: 4px;
    border-top-right-radius: 4px;
}

QTabBar::tab:selected {
    background-color: white;
    border-bottom: 2px solid #2196F3;
}

QTabBar::tab:hover:!selected {
    background-color: #EEEEEE;
}

QGroupBox {
    font-weight: 600;
    border: 1px solid #BDBDBD;
    border-radius: 4px;
    margin-top: 12px;
    padding-top: 16px;
}

QGroupBox::title {
    subcontrol-origin: margin;
    left: 12px;
    padding: 0 8px;
    color: #424242;
}

QCheckBox {
    spacing: 8px;
}

QCheckBox::indicator {
    width: 18px;
    height: 18px;
    border: 2px solid #BDBDBD;
    border-radius: 3px;
    background-color: white;
}

QCheckBox::indicator:checked {
    background-color: #2196F3;
    border-color: #2196F3;
    image: url(data:image/svg+xml;base64,PHN2ZyB3aWR0aD0iMTIiIGhlaWdodD0iOSIgdmlld0JveD0iMCAwIDEyIDkiIGZpbGw9Im5vbmUiIHhtbG5zPSJodHRwOi8vd3d3LnczLm9yZy8yMDAwL3N2ZyI+CjxwYXRoIGQ9Ik0xIDQuNUw0LjUgOEwxMSAxIiBzdHJva2U9IndoaXRlIiBzdHJva2Utd2lkdGg9IjIiIHN0cm9rZS1saW5lY2FwPSJyb3VuZCIgc3Ryb2tlLWxpbmVqb2luPSJyb3VuZCIvPgo8L3N2Zz4=);
}

QCheckBox::indicator:hover {
    border-color: #2196F3;
}

QScrollBar:vertical {
    border: none;
    background: #F5F5F5;
    width: 10px;
    margin: 0;
}

QScrollBar::handle:vertical {
    background: #BDBDBD;
    border-radius: 5px;
    min-height: 30px;
}

QScrollBar::handle:vertical:hover {
    background: #9E9E9E;
}

QScrollBar::add-line:vertical, QScrollBar::sub-line:vertical {
    height: 0;
}

QMenuBar {
    background-color: #FAFAFA;
    border-bottom: 1px solid #E0E0E0;
}

QMenuBar::item {
    padding: 8px 16px;
    background-color: transparent;
}

QMenuBar::item:selected {
    background-color: #E3F2FD;
}

QMenu {
    background-color: white;
    border: 1px solid #BDBDBD;
    border-radius: 4px;
}

QMenu::item {
    padding: 8px 24px;
}

QMenu::item:selected {
    background-color: #E3F2FD;
}

QStatusBar {
    background-color: #FAFAFA;
    border-top: 1px solid #E0E0E0;
}

QLabel#titleLabel {
    font-size: 24px;
    font-weight: 600;
    color: #1565C0;
}

QLabel#subtitleLabel {
    font-size: 14px;
    color: #757575;
}

QLabel#statLabel {
    font-size: 18px;
    font-weight: 600;
    color: #212121;
}

QLabel#statValue {
    font-size: 28px;
    font-weight: 700;
    color: #1565C0;
}

QDialog {
    background-color: #fafafa;
}

QDialogButtonBox QPushButton {
    min-width: 80px;
}
"""

DARK_STYLE = """
QMainWindow {
    background-color: #1e1e1e;
}

QWidget {
    font-family: 'Segoe UI', Arial, sans-serif;
    font-size: 13px;
    color: #e0e0e0;
}

QPushButton {
    background-color: #1976D2;
    color: white;
    border: none;
    padding: 8px 16px;
    border-radius: 4px;
    font-weight: 500;
}

QPushButton:hover {
    background-color: #1565C0;
}

QPushButton:pressed {
    background-color: #0D47A1;
}

QPushButton:disabled {
    background-color: #424242;
    color: #757575;
}

QPushButton#dangerButton {
    background-color: #c62828;
}

QPushButton#dangerButton:hover {
    background-color: #b71c1c;
}

QPushButton#secondaryButton {
    background-color: #616161;
}

QPushButton#secondaryButton:hover {
    background-color: #424242;
}

QLineEdit, QTextEdit, QComboBox, QSpinBox, QDoubleSpinBox, QDateEdit, QTimeEdit {
    border: 1px solid #424242;
    border-radius: 4px;
    padding: 6px;
    background-color: #2d2d2d;
    color: #e0e0e0;
}

QLineEdit:focus, QTextEdit:focus, QComboBox:focus, QSpinBox:focus, QDoubleSpinBox:focus {
    border: 2px solid #1976D2;
}

QListWidget, QTreeWidget, QTableWidget {
    border: 1px solid #424242;
    border-radius: 4px;
    background-color: #2d2d2d;
    alternate-background-color: #333333;
}

QListWidget::item, QTreeWidget::item {
    padding: 8px;
    border-bottom: 1px solid #3d3d3d;
}

QListWidget::item:selected, QTreeWidget::item:selected {
    background-color: #1a3a5c;
    color: #90caf9;
}

QListWidget::item:hover, QTreeWidget::item:hover {
    background-color: #333333;
}

QHeaderView::section {
    background-color: #3d3d3d;
    padding: 8px;
    border: none;
    border-right: 1px solid #424242;
    font-weight: 600;
    color: #e0e0e0;
}

QTabWidget::pane {
    border: 1px solid #424242;
    border-radius: 4px;
    background-color: #2d2d2d;
}

QTabBar::tab {
    background-color: #3d3d3d;
    padding: 10px 20px;
    margin-right: 2px;
    border-top-left-radius: 4px;
    border-top-right-radius: 4px;
    color: #e0e0e0;
}

QTabBar::tab:selected {
    background-color: #2d2d2d;
    border-bottom: 2px solid #1976D2;
}

QTabBar::tab:hover:!selected {
    background-color: #424242;
}

QGroupBox {
    font-weight: 600;
    border: 1px solid #424242;
    border-radius: 4px;
    margin-top: 12px;
    padding-top: 16px;
    color: #e0e0e0;
}

QGroupBox::title {
    subcontrol-origin: margin;
    left: 12px;
    padding: 0 8px;
    color: #b0b0b0;
}

QCheckBox {
    spacing: 8px;
}

QCheckBox::indicator {
    width: 18px;
    height: 18px;
    border: 2px solid #424242;
    border-radius: 3px;
    background-color: #2d2d2d;
}

QCheckBox::indicator:checked {
    background-color: #1976D2;
    border-color: #1976D2;
}

QCheckBox::indicator:hover {
    border-color: #1976D2;
}

QScrollBar:vertical {
    border: none;
    background: #2d2d2d;
    width: 10px;
    margin: 0;
}

QScrollBar::handle:vertical {
    background: #424242;
    border-radius: 5px;
    min-height: 30px;
}

QScrollBar::handle:vertical:hover {
    background: #616161;
}

QScrollBar::add-line:vertical, QScrollBar::sub-line:vertical {
    height: 0;
}

QMenuBar {
    background-color: #252525;
    border-bottom: 1px solid #3d3d3d;
}

QMenuBar::item {
    padding: 8px 16px;
    background-color: transparent;
}

QMenuBar::item:selected {
    background-color: #1a3a5c;
}

QMenu {
    background-color: #2d2d2d;
    border: 1px solid #424242;
    border-radius: 4px;
}

QMenu::item {
    padding: 8px 24px;
}

QMenu::item:selected {
    background-color: #1a3a5c;
}

QStatusBar {
    background-color: #252525;
    border-top: 1px solid #3d3d3d;
}

QLabel#titleLabel {
    font-size: 24px;
    font-weight: 600;
    color: #90caf9;
}

QLabel#subtitleLabel {
    font-size: 14px;
    color: #9e9e9e;
}

QLabel#statLabel {
    font-size: 18px;
    font-weight: 600;
    color: #e0e0e0;
}

QLabel#statValue {
    font-size: 28px;
    font-weight: 700;
    color: #90caf9;
}

QDialog {
    background-color: #252525;
}

QDialogButtonBox QPushButton {
    min-width: 80px;
}
"""


def apply_style(app, dark_mode: bool = False):
    """Wendet den Style auf die Applikation an"""
    if dark_mode:
        app.setStyleSheet(DARK_STYLE)
    else:
        app.setStyleSheet(MAIN_STYLE)