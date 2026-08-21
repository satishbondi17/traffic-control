# calibrate_lanes.py
import cv2
import json
import numpy as np

# Configuration
VIDEO_SOURCE = "sample_traffic.mp4"  # Replace with 0 for webcam or your video path
OUTPUT_CONFIG = "lanes_config.json"
LANE_NAMES = ["North_Lane", "South_Lane", "East_Lane", "West_Lane"]

current_lane_idx = 0
points = []
all_lanes = {}

def click_event(event, x, y, flags, param):
    global points, current_lane_idx, all_lanes
    if event == cv2.EVENT_LBUTTONDOWN:
        points.append([x, y])
        print(f"[{LANE_NAMES[current_lane_idx]}] Point added: ({x}, {y})")

def main():
    global points, current_lane_idx, all_lanes
    cap = cv2.VideoCapture(VIDEO_SOURCE)
    ret, frame = cap.read()
    cap.release()

    if not ret:
        print("Error: Unable to read video source.")
        return

    cv2.namedWindow("Calibrate Lanes")
    cv2.setMouseCallback("Calibrate Lanes", click_event)

    print("\n--- INSTRUCTIONS ---")
    print("1. Click 4 or more points to form a polygon for the current lane.")
    print("2. Press 'n' to save the current lane and move to the next.")
    print("3. Press 'r' to reset points for the current lane.")
    print("4. Press 's' when all lanes are marked to save to JSON and exit.\n")

    while True:
        display_frame = frame.copy()

        # Draw already completed lanes
        for lane_name, lane_pts in all_lanes.items():
            pts_array = np.array(lane_pts, np.int32).reshape((-1, 1, 2))
            cv2.polylines(display_frame, [pts_array], isClosed=True, color=(0, 255, 0), thickness=2)
            cv2.putText(display_frame, lane_name, (lane_pts[0][0], lane_pts[0] - 10),
                        cv2.FONT_HERSHEY_SIMPLEX, 0.6, (0, 255, 0), 2)

        # Draw current active lane in progress
        if len(points) > 0:
            for pt in points:
                cv2.circle(display_frame, tuple(pt), 5, (0, 0, 255), -1)
            if len(points) > 1:
                pts_array = np.array(points, np.int32).reshape((-1, 1, 2))
                cv2.polylines(display_frame, [pts_array], isClosed=False, color=(0, 0, 255), thickness=2)

        # Overlay text
        lane_label = LANE_NAMES[current_lane_idx] if current_lane_idx < len(LANE_NAMES) else "All Lanes Defined"
        cv2.putText(display_frame, f"Current: {lane_label} (Press 'n' next, 's' save)", (20, 30),
                    cv2.FONT_HERSHEY_SIMPLEX, 0.7, (255, 255, 255), 2)

        cv2.imshow("Calibrate Lanes", display_frame)
        key = cv2.waitKey(20) & 0xFF

        if key == ord('n'):
            if len(points) >= 3 and current_lane_idx < len(LANE_NAMES):
                all_lanes[LANE_NAMES[current_lane_idx]] = points
                print(f"Saved {LANE_NAMES[current_lane_idx]}.")
                points = []
                current_lane_idx += 1
            else:
                print("Define at least 3 points before progressing.")

        elif key == ord('r'):
            points = []
            print("Reset current points.")

        elif key == ord('s'):
            if points and current_lane_idx < len(LANE_NAMES):
                all_lanes[LANE_NAMES[current_lane_idx]] = points
            with open(OUTPUT_CONFIG, 'w') as f:
                json.dump(all_lanes, f, indent=4)
            print(f"Configuration saved to {OUTPUT_CONFIG}")
            break

        elif key == 27:  # ESC to quit
            break

    cv2.destroyAllWindows()

if __name__ == "__main__":
    main()