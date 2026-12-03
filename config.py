"""
Configuration settings for the 4-wheel drone controller.
Tuned for 12V 100 RPM JGB37-520 gearmotors + BTS7960.
"""

HOST = "0.0.0.0" 
PORT = 5000

SAFTEY_TIMEOUT_SECONDS = 1.0


MAX_MOTOR_RPM = 100


DEFAULT_SPEED = 220
TURN_SPEED = 170


MOTOR_NAMES = {
    "front_left": "Front-Left (BTS7960 #1)",
    "front_right": "Front-Right (BTS7960 #2)",
    "rear_left": "Rear-Left (BTS7960 #3)",
    "rear_right": "Rear-Right (BTS7960 #4)",
}



camera_index = 0
camera_width = 640
camera_height = 480
camera_fps = 24
jpeg_quality = 75