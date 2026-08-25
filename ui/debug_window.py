# ui/debug_window.py

from PyQt6.QtCore import Qt, pyqtSignal
from PyQt6.QtWidgets import QWidget, QLabel, QVBoxLayout
from PyQt6.QtGui import QImage, QPixmap
import cv2

class DebugWindow(QWidget):
    closed_by_user = pyqtSignal()

    def __init__(self):
        super().__init__()
        self.setWindowTitle("BJ Counter — Card Detection Debug")
        self.setWindowFlags(Qt.WindowType.WindowStaysOnTopHint)
        self.resize(640, 480)

        layout = QVBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)

        self.img_label = QLabel()
        self.img_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        layout.addWidget(self.img_label)

    def update_frame(self, cv_img):
        """Принимает BGR кадр OpenCV и выводит его на экран"""
        h, w, ch = cv_img.shape
        bytes_per_line = ch * w
        converted_img = cv2.cvtColor(cv_img, cv2.COLOR_BGR2RGB)
        qt_img = QImage(converted_img.data, w, h, bytes_per_line, QImage.Format.Format_RGB888)
        
        scaled_pixmap = QPixmap.fromImage(qt_img).scaled(
            self.img_label.size(), 
            Qt.AspectRatioMode.KeepAspectRatio, 
            Qt.TransformationMode.SmoothTransformation
        )
        self.img_label.setPixmap(scaled_pixmap)

    def closeEvent(self, event):
        """Генерирует сигнал при закритии на крестик"""
        self.closed_by_user.emit()
        event.accept()