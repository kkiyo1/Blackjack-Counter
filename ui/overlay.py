# ui/overlay.py

from PyQt6.QtWidgets import QWidget, QVBoxLayout, QLabel, QPushButton
from PyQt6.QtCore import Qt, pyqtSignal
from ui.styles import OVERLAY_STYLE
from config import TRANSLATIONS

class FloatingOverlay(QWidget):
    reset_requested = pyqtSignal()

    def __init__(self, parent=None):
        super().__init__(parent)
        self.current_lang = 'RU'
        self.init_ui()

    def init_ui(self):
        self.setWindowFlags(
            Qt.WindowType.FramelessWindowHint |
            Qt.WindowType.WindowStaysOnTopHint |
            Qt.WindowType.Tool
        )
        self.setAttribute(Qt.WidgetAttribute.WA_TranslucentBackground)
        self.setStyleSheet(OVERLAY_STYLE)

        layout = QVBoxLayout(self)

        self.lbl_running_count = QLabel("0")
        self.lbl_running_count.setObjectName("lbl_running")
        self.lbl_running_count.setAlignment(Qt.AlignmentFlag.AlignCenter)

        self.btn_reset = QPushButton("RESET (Key: 0)")
        self.btn_reset.setObjectName("btn_reset")
        self.btn_reset.clicked.connect(self.on_reset_clicked)

        layout.addWidget(self.lbl_running_count)
        layout.addWidget(self.btn_reset)

        self.update_language(self.current_lang)

    def on_reset_clicked(self):
        self.reset_requested.emit()

    def keyPressEvent(self, event):
        if event.key() in (Qt.Key.Key_0, Qt.Key.Key_Keypad0):
            self.reset_requested.emit()
        else:
            super().keyPressEvent(event)

    def update_language(self, lang):
        self.current_lang = lang
        t = TRANSLATIONS[self.current_lang]
        if 'btn_reset' in t:
            self.btn_reset.setText(t['btn_reset'])