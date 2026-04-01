# AI Traffic Control using Reinforcement Learning and YOLO

This project simulates a 4‑way intersection controlled by an AI agent.  
A DQN (Deep Q‑Network) learns how to adjust signal timing based on live traffic density, visualized with a Pygame simulation. A separate YOLOv8 script can estimate vehicle counts from real traffic video.

## Features
- Gymnasium environment for a 4‑approach intersection.
- DQN agent trained with Stable‑Baselines3.
- Pygame visualization with RL‑controlled traffic lights.
- YOLOv8‑based traffic density estimation from video (`traffic_density.py` + `yolov8n.pt`).
- Easy toggle between heuristic and RL control.

## Demo



## Project Structure

- `ai_traffic_master.py` – Main RL + Pygame intersection demo.
- `rl_traffic.py` – Gymnasium environment and DQN trainer (saves `traffic_dqn.zip`).
- `traffic_density.py` – YOLOv8 vehicle detection / density estimation.
- `traffic_sim.py` – Simple heuristic‑based traffic simulation (baseline).
- `traffic_dqn.zip` – Trained DQN model.
- `demo.mp4` / `demo.gif` – Recorded demo of the system.

## Setup

```bash
python -m venv venv
venv\Scripts\activate  # on Windows
pip install -r requirements.txt
