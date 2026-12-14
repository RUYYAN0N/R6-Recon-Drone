import cv2
import threading
import time
from typing import cast
from ultralytics import YOLO
from ultralytics.engine.results import Results

class RoomVisionSystem:
    def __init__(self, model_path="yolo11n.pt", camera_index=0):
        self.model = YOLO(model_path)
        self.cap = cv2.VideoCapture(camera_index)
        self.cap.set(cv2.CAP_PROP_FRAME_WIDTH, 640)
        self.cap.set(cv2.CAP_PROP_FRAME_HEIGHT, 480)

        self.current_room = "SCANNING..."
        self.confidence = 0.0
        self.latest_jpeg = None
        self.running = False
        self._lock = threading.Lock()

    def start(self):
        if self.running:
            return
        self.running = True
        threading.Thread(target=self._capture_loop, daemon=True).start()

    def _capture_loop(self):
        while self.running:
            success, frame = self.cap.read()
            if not success:
                time.sleep(0.1)
                continue

            # Run YOLOv11n inference
            prediction = self.model(frame, verbose=False)
            results = cast(Results, next(iter(prediction)))
            annotated = results.plot()

            # Grab highest-confidence detection as the room/zone label
            boxes = getattr(results, "boxes", None)
            if boxes is not None and len(boxes) > 0:
                best_idx = int(boxes.conf.argmax())
                cls_id = int(boxes.cls[best_idx])
                conf = float(boxes.conf[best_idx])
                label = results.names[cls_id].upper()

                if conf > 0.45:
                    with self._lock:
                        self.current_room = label
                        self.confidence = round(conf, 2)

            ok, buffer = cv2.imencode(".jpg", annotated, [cv2.IMWRITE_JPEG_QUALITY, 75])
            if ok:
                with self._lock:
                    self.latest_jpeg = buffer.tobytes()

            time.sleep(0.03)

    def get_room(self):
        with self._lock:
            return self.current_room

    def generate_mjpeg(self):
        while self.running:
            with self._lock:
                frame = self.latest_jpeg
            if frame is not None:
                yield (
                    b"--frame\r\n"
                    b"Content-Type: image/jpeg\r\n\r\n" + frame + b"\r\n"
                )
            time.sleep(0.04)


