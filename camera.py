"""
Camera Streaming Module.
Supports Raspberry Pi 5 (Picamera2), Windows/USB webcams (OpenCV),
and falls back to an animated tactical R6-style HUD grid when no camera is connected.
"""


import os
import time
import cv2
import numpy as np
import config


class DroneCamera:
    def __init__(self):
        camera_index = getattr(config, "CAMERA_INDEX", 0)
        self.camera_width = getattr(config, "CAMERA_WIDTH", 640)
        self.camera_height = getattr(config, "CAMERA_HEIGHT", 480)
        self.camera_fps = getattr(config, "CAMERA_FPS", 30)
        self.jpeg_quality = getattr(config, "JPEG_QUALITY", 80)

        self.cap = cv2.VideoCapture(camera_index)
        self.has_camera = self.cap is not None and self.cap.isOpened()

        if self.has_camera:
            self.cap.set(cv2.CAP_PROP_FRAME_WIDTH, self.camera_width)
            self.cap.set(cv2.CAP_PROP_FRAME_HEIGHT, self.camera_height)
            self.cap.set(cv2.CAP_PROP_FPS, self.camera_fps)
            print("[CAMERA] Physical webcam detected and initialized.")
        else:
            print("[CAMERA] No webcam found -> Running simulated tactical HUD feed.")

    def _generate_simulated_frame(self) -> np.ndarray:
        """Generates a dark tactical grid frame with a scanning line when no camera in attached."""
        w, h = self.camera_width, self.camera_height
        frame = np.zeros((h, w, 3), dtype=np.uint8)
        frame[:] = (18, 15, 12)


        for x in range(0, w, 40):
            cv2.line(frame, (x, 0), (x, h), (35, 30, 25), 1)
        for y in range(0, h, 40):
            cv2.line(frame, (0, y), (w, y), (35, 30, 25), 1)


        scan_y = int((time.time() * 120) % h)
        cv2.line(frame, (0, scan_y), (w, scan_y), (255, 166, 88), 2)


        cx, cy = w // 2, h// 2
        cv2.circle(frame, (cx, cy), 25, (255, 166, 88), 1)
        cv2.line(frame, (cx - 50, cy), (cx + 50, cy), (255, 166, 88), 1)
        cv2.line(frame, (cx, cy - 50), (cx, cy + 50), (255, 166, 88), 1)

        cv2.putText(
            frame,
            "NO WEBCAM DETECTED - SIMULATED FEED",
            (20, 35),
            cv2.FONT_HERSHEY_SIMPLEX,
            0.65,
            (255, 166, 88),
            2,
        )
        return frame

    def generate_frames(self):
        """Yields JPEG frames continuously for Flask's MJPEG stream."""
        encode_params = [int(cv2.IMWRITE_JPEG_QUALITY), self.jpeg_quality]

        while True:
            if self.has_camera:
                success, frame = self.cap.read()
                if not success:
                    frame = self._generate_simulated_frame()
            else:
                frame = self._generate_simulated_frame()


            timestamp = time.strftime("%H:%M:%S")
            cv2.putText(
                frame,
                f"CAM-01 // {timestamp}",
                (15, self.camera_height - 15),
                cv2.FONT_HERSHEY_SIMPLEX,
                0.55,
                (120, 255, 120),
                1,
            )

            ret, buffer = cv2.imencode(".jpg", frame, encode_params)
            if not ret:
                continue

            frame_bytes = buffer.tobytes()
            yield (
                b"--frame\r\n"
                b"Content-Type: image/jpeg\r\n\r\n"
                + frame_bytes
                + b"\r\n"
            )
            time.sleep(1.0 / self.camera_fps)

        def _generate_simulated_frame(self) -> np.ndarray:
            """Generates a clean dark grey background when no physical camera is connected."""
            w, h = config.camera_width, config.camera_height
            frame = np.zeros((h, w, 3), dtype=np.uint8)
            frame[:] = (36, 32, 30)

            cv2.putText(
                frame,
                "No CAMERA FEED // STANDBY",
                (w // 2 - 145, h // 2),
                cv2.FONT_HERSHEY_COMPLEX,
                0.65,
                (110, 115, 120),
                2,
            )
