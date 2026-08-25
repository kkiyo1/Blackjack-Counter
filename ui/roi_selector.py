from PyQt6.QtCore import Qt, QRect, QPoint, pyqtSignal
from PyQt6.QtWidgets import QWidget
from PyQt6.QtGui import QPainter, QColor, QPen

class ROISelector(QWidget):
    region_selected = pyqtSignal(dict)

    def __init__(self):
        super().__init__()
        self.setWindowFlags(
            Qt.WindowType.FramelessWindowHint |
            Qt.WindowType.WindowStaysOnTopHint |
            Qt.WindowType.Tool
        )
        self.setWindowOpacity(0.3)
        self.setStyleSheet("background-color: black;")
        self.setCursor(Qt.CursorShape.CrossCursor)
        
        self.start_point = QPoint()
        self.end_point = QPoint()
        self.is_selecting = False

    def show_full_screen(self, screen_geometry):
        self.setGeometry(screen_geometry)
        self.show()

    def mousePressEvent(self, event):
        if event.button() == Qt.MouseButton.LeftButton:
            self.start_point = event.pos()
            self.end_point = event.pos()
            self.is_selecting = True
            self.update()

    def mouseMoveEvent(self, event):
        if self.is_selecting:
            self.end_point = event.pos()
            self.update()

    def mouseReleaseEvent(self, event):
        if event.button() == Qt.MouseButton.LeftButton and self.is_selecting:
            self.is_selecting = False
            rect = QRect(self.start_point, self.end_point).normalized()
            
            if rect.width() > 20 and rect.height() > 20:
                region = {
                    'left': rect.x(),
                    'top': rect.y(),
                    'width': rect.width(),
                    'height': rect.height()
                }
                self.region_selected.emit(region)
            
            self.close()

    def paintEvent(self, event):
        if self.is_selecting:
            painter = QPainter(self)
            pen = QPen(QColor(41, 128, 185), 2, Qt.PenStyle.SolidLine)
            painter.setPen(pen)
            painter.setBrush(QColor(52, 152, 219, 50))
            
            rect = QRect(self.start_point, self.end_point).normalized()
            painter.drawRect(rect)