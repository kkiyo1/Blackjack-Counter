MAIN_WINDOW_STYLE = """
QMainWindow {
    background-color: #1e1e1e;
}
QWidget {
    color: #ffffff;
    font-family: 'Segoe UI', Arial, sans-serif;
}
QGroupBox {
    border: 1px solid #333333;
    border-radius: 6px;
    margin-top: 10px;
    padding-top: 10px;
    font-weight: bold;
}
QGroupBox::title {
    subcontrol-origin: margin;
    left: 10px;
    padding: 0 5px;
    color: #3498db;
}
QPushButton {
    background-color: #2980b9;
    border: none;
    border-radius: 4px;
    color: white;
    padding: 6px;
    font-weight: bold;
}
QPushButton:hover {
    background-color: #3498db;
}
QPushButton#btn_stop {
    background-color: #c0392b;
}
QPushButton#btn_stop:hover {
    background-color: #e74c3c;
}
QComboBox {
    background-color: #2c3e50;
    border: 1px solid #34495e;
    border-radius: 4px;
    padding: 4px;
    color: white;
}
QCheckBox {
    spacing: 8px;
}
QCheckBox::indicator {
    width: 16px;
    height: 16px;
}
"""

LANG_BTN_STYLE = """
QPushButton {
    background-color: #2c3e50;
    border: 1px solid #34495e;
    border-radius: 4px;
    color: #7f8c8d;
    font-weight: bold;
}
QPushButton:checked {
    background-color: #2980b9;
    color: white;
    border: 1px solid #3498db;
}
"""

OVERLAY_STYLE = """
QWidget {
    background-color: rgba(20, 20, 20, 210);
    border: 2px solid #2980b9;
    border-radius: 10px;
    color: white;
}
QLabel#lbl_running {
    font-size: 28px;
    font-weight: bold;
    color: #2ecc71;
}
QLabel#lbl_true {
    font-size: 13px;
    color: #bdc3c7;
}
QPushButton#btn_reset {
    background-color: #e74c3c;
    color: white;
    border: none;
    border-radius: 4px;
    padding: 5px;
    font-weight: bold;
}
QPushButton#btn_reset:hover {
    background-color: #c0392b;
}
"""