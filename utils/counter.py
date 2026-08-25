from collections import Counter
from config import HILO_VALUES

def calculate_iou(box1, box2):
    """Считает Intersection over Union (IoU) для двух bbox: [x1, y1, x2, y2]"""
    x1 = max(box1[0], box2[0])
    y1 = max(box1[1], box2[1])
    x2 = min(box1[2], box2[2])
    y2 = min(box1[3], box2[3])

    intersection = max(0, x2 - x1) * max(0, y2 - y1)
    if intersection == 0:
        return 0.0

    area1 = (box1[2] - box1[0]) * (box1[3] - box1[1])
    area2 = (box2[2] - box2[0]) * (box2[3] - box2[1])
    union = area1 + area2 - intersection

    return intersection / union if union > 0 else 0.0


class TrackedCard:
    def __init__(self, card_id, name, bbox):
        self.id = card_id
        self.bbox = bbox
        
        self.history_names = [name] 
        
        self.hits = 1           # Сколько кадров подряд видим карту
        self.lost_frames = 0    # Сколько кадров не видим (из-за перекрытия рукой)
        self.is_counted = False # Посчитана ли уже в Hi-Lo
        self.final_name = None  # Замороженное имя карты после зачета

    def update(self, name, bbox):
        self.bbox = bbox
        self.hits += 1
        self.lost_frames = 0

        if not self.is_counted:
            self.history_names.append(name)
            if len(self.history_names) > 7:
                self.history_names.pop(0)

    def get_stable_name(self):
        """Возвращает самое часто встречающееся имя карты из последних кадров"""
        if self.final_name:
            return self.final_name
            
        most_common_name, count = Counter(self.history_names).most_common(1)[0]
        return most_common_name


class HiLoCounter:
    def __init__(self, total_decks=6):
        self.total_decks = int(total_decks)
        self.running_count = 0
        
        self.tracked_cards = []
        self.next_card_id = 0
        self.min_hits_to_count = 5   
        self.max_lost_frames = 60    
        self.iou_threshold = 0.30     

    def set_decks(self, total_decks):
        self.total_decks = int(total_decks)

    def process_detections(self, detected_objects):
        """
        detected_objects: list of dicts [{'name': '10', 'bbox': [x1, y1, x2, y2]}, ...]
        """

        for track in self.tracked_cards:
            track.lost_frames += 1

        unmatched_detections = []

        for det in detected_objects:
            det_name = det['name']
            det_bbox = det['bbox']

            best_match = None
            best_iou = 0.0

            for track in self.tracked_cards:
                iou = calculate_iou(det_bbox, track.bbox)
                if iou > best_iou and iou >= self.iou_threshold:
                    best_iou = iou
                    best_match = track

            if best_match is not None:
                best_match.update(det_name, det_bbox)
            else:
                unmatched_detections.append(det)

        for det in unmatched_detections:
            new_card = TrackedCard(self.next_card_id, det['name'], det['bbox'])
            self.tracked_cards.append(new_card)
            self.next_card_id += 1

        for track in self.tracked_cards:
            if not track.is_counted and track.hits >= self.min_hits_to_count:
                stable_name = track.get_stable_name()
                
                if stable_name in HILO_VALUES:
                    self.running_count += HILO_VALUES[stable_name]
                    track.is_counted = True
                    track.final_name = stable_name

        self.tracked_cards = [
            t for t in self.tracked_cards if t.lost_frames <= self.max_lost_frames
        ]

    def get_true_count(self, remaining_decks=None):
        if remaining_decks is None or remaining_decks <= 0:
            remaining_decks = self.total_decks
        return round(self.running_count / remaining_decks, 1)

    def reset_all(self):
        """Полный сброс (при смене шуза)"""
        self.running_count = 0
        self.tracked_cards.clear()
        self.next_card_id = 0