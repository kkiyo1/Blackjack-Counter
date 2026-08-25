import time
from PyQt6.QtCore import QThread, pyqtSignal
from models.detector import CardDetector
from utils.counter import HiLoCounter
from utils.screen_grab import ScreenGrabber

class ProcessingThread(QThread):
    counts_updated = pyqtSignal(int)
    frame_processed = pyqtSignal(object)

    def __init__(self, selected_roi, show_bboxes_flag):
        super().__init__()
        self.selected_roi = selected_roi
        self.show_bboxes = show_bboxes_flag
        self.grabber = ScreenGrabber()
        self.detector = CardDetector()
        self.counter = HiLoCounter()
        self.is_running = False

    def run(self):
        self.is_running = True
        
        while self.is_running:
            if not self.selected_roi:
                time.sleep(0.1)
                continue
            frame = self.grabber.grab_region(self.selected_roi)
            detected_objects, yolo_result = self.detector.detect(frame)
            self.counter.process_detections(detected_objects)
            r_count = self.counter.running_count
            self.counts_updated.emit(r_count)

            if self.show_bboxes:
                annotated_frame = yolo_result.plot()
                self.frame_processed.emit(annotated_frame)

            time.sleep(0.1)

    def update_settings(self, show_bboxes):
        """Метод для обновления настроек «на лету» из главного потока"""
        self.show_bboxes = show_bboxes

    def reset_counter(self):
        if self.counter:
            self.counter.reset_all()
            self.counts_updated.emit(0)

    def stop(self):
        self.is_running = False
        self.wait()