import cv2
from ultralytics import YOLO
import time

# Load YOLOv8 model
model = YOLO("yolov8n.pt")

# Vehicle class IDs
VEHICLE_CLASSES = [2, 3, 5, 7]  # car, motorcycle, bus, truck

# Open video
cap = cv2.VideoCapture("static/videos/demo.mp4")

prev_time = 0
while cap.isOpened():
    ret, frame = cap.read()
    if not ret:
        break

    # Run YOLO detection
    results = model(frame, classes=VEHICLE_CLASSES, conf=0.4)

    vehicle_count = 0

    for r in results:
        boxes = r.boxes
        vehicle_count += len(boxes)

    # Density classification
    if vehicle_count < 5:
        density = "LOW"
        color = (0, 255, 0)
    elif vehicle_count < 15:
        density = "MEDIUM"
        color = (0, 255, 255)
    else:
        density = "HIGH"
        color = (0, 0, 255)

    # Annotated frame
    annotated_frame = results[0].plot()

    # FPS calculation
    curr_time = time.time()
    fps = 1 / (curr_time - prev_time)
    prev_time = curr_time

    # Display information
    cv2.putText(annotated_frame, f"Vehicles: {vehicle_count}", (20,40),
                cv2.FONT_HERSHEY_SIMPLEX, 1, color, 2)

    cv2.putText(annotated_frame, f"Density: {density}", (20,80),
                cv2.FONT_HERSHEY_SIMPLEX, 1, color, 2)

    cv2.putText(annotated_frame, f"FPS: {int(fps)}", (20,120),
                cv2.FONT_HERSHEY_SIMPLEX, 1, (255,255,255), 2)

    cv2.imshow("AI Traffic Density", annotated_frame)

    if cv2.waitKey(1) & 0xFF == ord('q'):
        break

cap.release()
cv2.destroyAllWindows()