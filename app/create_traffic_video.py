# create_traffic_video.py
import urllib.request
import os
import cv2
import numpy as np
import json

OUTPUT_FILE = "sample_traffic.mp4"
SAMPLE_VIDEO_URL = "https://github.com/intel-iot-devkit/sample-videos/raw/master/traffic.mp4"

def download_sample_video():
    print("Attempting to download real traffic sample video...")
    try:
        req = urllib.request.Request(
            SAMPLE_VIDEO_URL,
            headers={'User-Agent': 'Mozilla/5.0'}
        )
        with urllib.request.urlopen(req) as response, open(OUTPUT_FILE, 'wb') as out_file:
            out_file.write(response.read())
        print(f"Successfully downloaded traffic video: {OUTPUT_FILE}")
        return True
    except Exception as e:
        print(f"Download failed ({e}). Generating synthetic 4-way intersection video instead...")
        return False

def generate_synthetic_video(width=640, height=480, duration_sec=20, fps=25):
    print("Generating simulated 4-way traffic video...")
    fourcc = cv2.VideoWriter_fourcc(*'mp4v')
    out = cv2.VideoWriter(OUTPUT_FILE, fourcc, fps, (width, height))

    total_frames = duration_sec * fps
    
    # Define simulated vehicles (lane, type, start_frame, speed, color)
    vehicles = [
        {"lane": "N", "type": "Car", "pos": -40, "speed": 3, "color": (50, 50, 220), "size": (25, 45)},
        {"lane": "N", "type": "Truck", "pos": -150, "speed": 2, "color": (80, 150, 80), "size": (30, 70)},
        {"lane": "S", "type": "Car", "pos": height + 40, "speed": -3, "color": (220, 100, 50), "size": (25, 45)},
        {"lane": "S", "type": "Motorcycle", "pos": height + 140, "speed": -4, "color": (200, 200, 50), "size": (15, 25)},
        {"lane": "E", "type": "Car", "pos": width + 40, "speed": -3, "color": (50, 200, 220), "size": (45, 25)},
        {"lane": "E", "type": "Ambulance", "pos": width + 180, "speed": -5, "color": (255, 255, 255), "size": (50, 30)},
        {"lane": "W", "type": "Bus", "pos": -80, "speed": 2, "color": (20, 180, 20), "size": (65, 30)},
        {"lane": "W", "type": "Car", "pos": -200, "speed": 3.5, "color": (180, 50, 180), "size": (45, 25)},
    ]

    for frame_idx in range(total_frames):
        # Background: asphalt road
        frame = np.ones((height, width, 3), dtype=np.uint8) * 45
        
        # Roads (Cross intersection)
        cx, cy = width // 2, height // 2
        road_w = 140
        
        # Draw Roads
        cv2.rectangle(frame, (cx - road_w // 2, 0), (cx + road_w // 2, height), (70, 70, 70), -1)
        cv2.rectangle(frame, (0, cy - road_w // 2), (width, cy + road_w // 2), (70, 70, 70), -1)

        # Lane dividers (Dashed lines)
        for y in range(0, height, 30):
            if abs(y - cy) > road_w // 2:
                cv2.line(frame, (cx, y), (cx, y + 15), (255, 255, 255), 2)
        for x in range(0, width, 30):
            if abs(x - cx) > road_w // 2:
                cv2.line(frame, (x, cy), (x + 15, cy), (255, 255, 255), 2)

        # Draw and update vehicles
        for v in vehicles:
            v["pos"] += v["speed"]

            if v["lane"] == "N":
                vx = cx - road_w // 4
                vy = int(v["pos"])
                if vy > height + 60: v["pos"] = -60
            elif v["lane"] == "S":
                vx = cx + road_w // 4
                vy = int(v["pos"])
                if vy < -60: v["pos"] = height + 60
            elif v["lane"] == "E":
                vx = int(v["pos"])
                vy = cy - road_w // 4
                if vx < -60: v["pos"] = width + 60
            elif v["lane"] == "W":
                vx = int(v["pos"])
                vy = cy + road_w // 4
                if vx > width + 60: v["pos"] = -60

            w_box, h_box = v["size"]
            x1, y1 = vx - w_box // 2, vy - h_box // 2
            x2, y2 = vx + w_box // 2, vy + h_box // 2

            # Vehicle body
            cv2.rectangle(frame, (x1, y1), (x2, y2), v["color"], -1)
            cv2.rectangle(frame, (x1, y1), (x2, y2), (255, 255, 255), 1)

            # Red siren on Ambulance
            if v["type"] == "Ambulance":
                siren_color = (0, 0, 255) if (frame_idx // 5) % 2 == 0 else (255, 0, 0)
                cv2.circle(frame, (vx, vy), 4, siren_color, -1)

        out.write(frame)

    out.release()
    print(f"Synthetic video generated: {OUTPUT_FILE}")

def generate_default_lanes_config():
    lanes = {
        "North_Lane": [[250, 20], [390, 20], [390, 170], [250, 170]],
        "South_Lane": [[250, 310], [390, 310], [390, 460], [250, 460]],
        "East_Lane": [[390, 170], [620, 170], [620, 310], [390, 310]],
        "West_Lane": [[20, 170], [250, 170], [250, 310], [20, 310]]
    }
    with open("lanes_config.json", "w") as f:
        json.dump(lanes, f, indent=4)
    print("Auto-calibrated 'lanes_config.json' created.")

if __name__ == "__main__":
    if not download_sample_video():
        generate_synthetic_video()
    generate_default_lanes_config()