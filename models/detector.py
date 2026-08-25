import os
import sys
from ultralytics import YOLO

def resource_path(relative_path):
    """Возвращает корректный путь к файлу для скрипта и для собранного exe (PyInstaller)"""
    try:
        base_path = sys._MEIPASS
    except Exception:
        base_path = os.path.abspath(".")
    return os.path.join(base_path, relative_path)

class CardDetector:
    def __init__(self, model_path=None):
        if model_path is None:
            model_path = resource_path("best.pt")
            
        self.model = YOLO(model_path)

    def detect(self, frame, conf_threshold=0.55):
        results = self.model.predict(source=frame, conf=conf_threshold, verbose=False)
        detected_objects = []

        if results and len(results) > 0:
            boxes = results[0].boxes
            for box in boxes:
                cls_id = int(box.cls[0])
                card_name = self.model.names[cls_id]
                xyxy = box.xyxy[0].tolist()  # [x1, y1, x2, y2]

                detected_objects.append({
                    'name': card_name,
                    'bbox': xyxy
                })

        return detected_objects, results[0]