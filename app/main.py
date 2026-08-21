# main.py
import asyncio
import cv2
from fastapi import FastAPI, WebSocket
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse, StreamingResponse
from traffic_engine import TrafficEngine

app = FastAPI(title="Smart Traffic Management System")
app.add_middleware(
    CORSMiddleware, allow_origins=["*"], allow_methods=["*"], allow_headers=["*"]
)

VIDEO_SOURCE = "sample_traffic.mp4"
engine = TrafficEngine()
cap = cv2.VideoCapture(VIDEO_SOURCE)

latest_telemetry = {}


def generate_frames():
  global cap, latest_telemetry
  while True:
    success, frame = cap.read()
    if not success:
      cap.set(cv2.CAP_PROP_POS_FRAMES, 0)
      continue

    # Resize frame for smooth playback
    frame = cv2.resize(frame, (640, 480))
    annotated_frame, telemetry = engine.process_frame(frame)
    latest_telemetry = telemetry

    ret, buffer = cv2.imencode(
        ".jpg", annotated_frame, [int(cv2.IMWRITE_JPEG_QUALITY), 80]
    )
    if not ret:
      continue

    yield (
        b"--frame\r\n"
        b"Content-Type: image/jpeg\r\n\r\n" + buffer.tobytes() + b"\r\n"
    )


@app.get("/")
def get_dashboard():
  return FileResponse("dashboard.html")


@app.get("/video_feed")
def video_feed():
  return StreamingResponse(
      generate_frames(), media_type="multipart/x-mixed-replace; boundary=frame"
  )


@app.websocket("/ws/telemetry")
async def websocket_endpoint(websocket: WebSocket):
  await websocket.accept()
  try:
    while True:
      if latest_telemetry:
        await websocket.send_json(latest_telemetry)
      await asyncio.sleep(0.3)
  except Exception:
    pass


@app.post("/api/emergency_override/{lane_name}")
def emergency_override(lane_name: str):
  if lane_name in engine.lane_keys:
    engine.emergency_lane = lane_name
    return {"status": "success", "override_lane": lane_name}
  return {"status": "error", "message": "Invalid lane"}


@app.post("/api/clear_emergency")
def clear_emergency():
  engine.emergency_lane = None
  return {"status": "success", "message": "Emergency cleared"}


if __name__ == "__main__":
  import uvicorn

  uvicorn.run(app, host="127.0.0.1", port=8000)