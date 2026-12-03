"""
Main Flask Web Server & Safety Watchdog.
Receives analog joystick (x, y) coordinates from a phone browser and triggers
an automatic STOP if no command is received within SAFETY_TIMEOUT_SECONDS.
"""

import threading
import time
from typing import Any
from flask import Flask, jsonify, render_template, request
import config
from motor_controller import SimulatedMotorController

app = Flask(__name__)
controller: Any = SimulatedMotorController()

SAFETY_TIMEOUT_SECONDS = getattr(config, "SAFETY_TIMEOUT_SECONDS", 1.0)

state_lock = threading.Lock()
last_command_time = time.time()
is_moving = False


def safety_watchdog():
    """Background loop that stops the rover if commands stop arriving."""
    global is_moving
    while True:
        time.sleep(0.1)
        with state_lock:
            elapsed = time.time() - last_command_time
            if is_moving and elapsed >= SAFETY_TIMEOUT_SECONDS:
                print(
                    f"\n[SAFETY TIMEOUT] No input for {SAFETY_TIMEOUT_SECONDS}s! Issuing automatic STOP."
                )
                controller.set_analog(0.0, 0.0)
                is_moving = False


@app.route("/")
def index():
    return render_template("index.html", timeout=SAFETY_TIMEOUT_SECONDS)


@app.route("/command", methods=["POST"])
def handle_command():
    global last_command_time, is_moving

    data = request.get_json(silent=True) or {}

    # Support explicit STOP button or analog (x, y) values
    if str(data.get("command", "")).upper() == "STOP":
        x, y = 0.0, 0.0
    else:
        try:
            x = max(-1.0, min(1.0, float(data.get("x", 0.0))))
            y = max(-1.0, min(1.0, float(data.get("y", 0.0))))
        except (TypeError, ValueError):
            return jsonify({"error": "Invalid analog values"}), 400

    # Apply a 10% center deadzone so tiny finger drift stays stopped
    if abs(x) < 0.10:
        x = 0.0
    if abs(y) < 0.10:
        y = 0.0

    with state_lock:
        last_command_time = time.time()
        is_moving = (x != 0.0 or y != 0.0)
        controller.set_analog(x, y)
        status = controller.get_status()

    return jsonify(status)


@app.route("/status", methods=["GET"])
def get_status():
    with state_lock:
        return jsonify(controller.get_status())


if __name__ == "__main__":
    watchdog_thread = threading.Thread(target=safety_watchdog, daemon=True)
    watchdog_thread.start()

    print("====================================================")
    print(" Rover Analog Simulator Server Starting...")
    print(f" Safety Timeout: {SAFETY_TIMEOUT_SECONDS} second(s)")
    print(f" Local PC URL:   http://127.0.0.1:{config.PORT}")
    print(" Phone Wi-Fi URL: http://<YOUR-PC-IP>:5000")
    print("====================================================")

    app.run(host=config.HOST, port=config.PORT, debug=False, use_reloader=False)
