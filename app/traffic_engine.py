# traffic_engine.py
import cv2
import json
import time
import numpy as np
from ultralytics import YOLO

# Standard COCO vehicle classes
# 2: car, 3: motorcycle, 5: bus, 7: truck
VEHICLE_CLASSES = [2, 3, 5, 7]
PCU_WEIGHTS = {2: 1.0, 3: 0.5, 5: 2.5, 7: 3.0}

class TrafficEngine:
    def __init__(self, config_path="lanes_config.json", model_path="yolov8n.pt"):
        self.model = YOLO(model_path)
        with open(config_path, "r") as f:
            raw_lanes = json.load(f)
        
        self.lanes = {k: np.array(v, np.int32) for k, v in raw_lanes.items()}
        self.lane_keys = list(self.lanes.keys())
        
        # State Machine Parameters
        self.min_green = 10
        self.max_green = 45
        self.yellow_duration = 3
        
        # Signal State
        self.current_phase_idx = 0
        self.current_state = "GREEN"  # "GREEN", "YELLOW"
        self.time_remaining = self.min_green
        self.last_tick = time.time()
        
        # Emergency status
        self.emergency_lane = None

    def process_frame(self, frame):
        results = self.model.track(frame, persist=True, classes=VEHICLE_CLASSES, verbose=False)
        
        lane_densities = {k: 0.0 for k in self.lane_keys}
        lane_raw_counts = {k: 0 for k in self.lane_keys}
        
        annotated_frame = frame.copy()
        
        # Draw lane boundaries
        for lane_name, polygon in self.lanes.items():
            color = (0, 255, 0) if lane_name == self.get_active_lane() else (0, 0, 255)
            cv2.polylines(annotated_frame, [polygon], isClosed=True, color=color, thickness=2)

        # Parse detections
        if results[0].boxes.id is not None:
            boxes = results[0].boxes.xyxy.cpu().numpy()
            classes = results[0].boxes.cls.cpu().numpy().astype(int)
            track_ids = results[0].boxes.id.cpu().numpy().astype(int)

            for box, cls_id, track_id in zip(boxes, classes, track_ids):
                x1, y1, x2, y2 = box.astype(int)
                cx, cy = int((x1 + x2) / 2), int((y1 + y2) / 2)
                
                # Check lane containment
                for lane_name, polygon in self.lanes.items():
                    if cv2.pointPolygonTest(polygon, (float(cx), float(cy)), False) >= 0:
                        weight = PCU_WEIGHTS.get(cls_id, 1.0)
                        lane_densities[lane_name] += weight
                        lane_raw_counts[lane_name] += 1
                        
                        # Draw vehicle bounding box
                        cv2.rectangle(annotated_frame, (x1, y1), (x2, y2), (255, 200, 0), 2)
                        cv2.putText(annotated_frame, f"ID:{track_id}", (x1, y1 - 5),
                                    cv2.FONT_HERSHEY_SIMPLEX, 0.4, (255, 200, 0), 1)
                        break

        # Update Signal State Machine
        self.update_signal_state(lane_densities)

        # Overlay UI info on frame
        self._draw_overlay(annotated_frame, lane_densities, lane_raw_counts)

        return annotated_frame, {
            "active_lane": self.get_active_lane(),
            "signal_state": self.current_state,
            "time_remaining": int(self.time_remaining),
            "densities": lane_densities,
            "vehicle_counts": lane_raw_counts,
            "emergency_override": bool(self.emergency_lane)
        }

    def update_signal_state(self, lane_densities):
        now = time.time()
        elapsed = now - self.last_tick
        self.last_tick = now
        self.time_remaining -= elapsed

        # Handle Emergency Preemption
        if self.emergency_lane and self.emergency_lane != self.get_active_lane():
            self.current_phase_idx = self.lane_keys.index(self.emergency_lane)
            self.current_state = "GREEN"
            self.time_remaining = self.max_green
            return

        if self.time_remaining <= 0:
            if self.current_state == "GREEN":
                self.current_state = "YELLOW"
                self.time_remaining = self.yellow_duration
            elif self.current_state == "YELLOW":
                # Advance to next lane
                self.current_phase_idx = (self.current_phase_idx + 1) % len(self.lane_keys)
                self.current_state = "GREEN"
                
                # Dynamic green time calculation
                next_lane = self.get_active_lane()
                self.time_remaining = self._calculate_dynamic_time(next_lane, lane_densities)

    def _calculate_dynamic_time(self, lane_name, lane_densities):
        total_density = sum(lane_densities.values())
        if total_density == 0:
            return self.min_green
        
        ratio = lane_densities[lane_name] / total_density
        budget = (self.max_green - self.min_green) * len(self.lane_keys)
        allocated = self.min_green + (ratio * budget)
        return int(np.clip(allocated, self.min_green, self.max_green))

    def get_active_lane(self):
        return self.lane_keys[self.current_phase_idx]

    def _draw_overlay(self, frame, densities, counts):
        # Draw stats bar
        h, w = frame.shape[:2]
        cv2.rectangle(frame, (0, 0), (w, 60), (0, 0, 0), -1)
        
        status = f"Active: {self.get_active_lane()} | State: {self.current_state} | Time: {int(self.time_remaining)}s"
        cv2.putText(frame, status, (20, 25), cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 255, 255), 2)
        
        stats = " | ".join([f"{k}: {counts[k]}v ({densities[k]:.1f} PCU)" for k in self.lane_keys])
        cv2.putText(frame, stats, (20, 50), cv2.FONT_HERSHEY_SIMPLEX, 0.5, (200, 200, 200), 1)