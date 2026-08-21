# backend/app/detector.py
import cv2
import numpy as np
from ultralytics import YOLO

# Standard COCO classes: 2: car, 3: motorcycle, 5: bus, 7: truck
VEHICLE_CLASSES = [2, 3, 5, 7]
# PCU (Passenger Car Unit) weights
CLASS_WEIGHTS = {2: 1.0, 3: 0.5, 5: 2.5, 7: 3.0}

class TrafficAnalyzer:
    def __init__(self, model_path="yolov8n.pt"):
        self.model = YOLO(model_path)

    def process_frame(self, frame, lane_polygons):
        """
        lane_polygons: Dict of {'lane_1': np.array([[x1,y1], ...]), ...}
        """
        results = self.model.track(frame, persist=True, classes=VEHICLE_CLASSES, verbose=False)
        lane_counts = {lane: 0.0 for lane in lane_polygons}
        detections = []

        if results[0].boxes.id is not None:
            boxes = results[0].boxes.xyxy.cpu().numpy()
            classes = results[0].boxes.cls.cpu().numpy().astype(int)
            track_ids = results[0].boxes.id.cpu().numpy().astype(int)

            for box, cls_id, track_id in zip(boxes, classes, track_ids):
                x1, y1, x2, y2 = box
                cx, cy = int((x1 + x2) / 2), int((y1 + y2) / 2)
                
                # Determine which lane the vehicle centroid belongs to
                for lane_name, polygon in lane_polygons.items():
                    if cv2.pointPolygonTest(polygon, (cx, cy), False) >= 0:
                        weight = CLASS_WEIGHTS.get(cls_id, 1.0)
                        lane_counts[lane_name] += weight
                        break
                
                detections.append({"box": [x1, y1, x2, y2], "class": cls_id, "id": track_id})

        return lane_counts, detections