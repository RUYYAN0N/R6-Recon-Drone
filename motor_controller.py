"""
Simulated Analog Motor Controller Layer.
Mixes analog joystick (x, y) values (-1.0 to 1.0) into proportional PWM speeds
and directions for four 12V 100 RPM JGB37-520 motors driven by BTS7960 modules.
"""

import config


class SimulatedMotorController:
    def __init__(self):
        self.motor_names = config.MOTOR_NAMES
        self.max_rpm = config.MAX_MOTOR_RPM
        self.current_command = "STOP"
        self.x = 0.0
        self.y = 0.0
        self.motor_states = {
            key: ("STOP", 0) for key in self.motor_names
        }

    def set_analog(self, x: float, y: float):
        """
        y: +1.0 is full forward, -1.0 is full reverse
        x: +1.0 is full right turn, -1.0 is full left turn
        """
        self.x = round(x, 2)
        self.y = round(y, 2)

        if self.x == 0.0 and self.y == 0.0:
            self.current_command = "STOP"
            self._set_wheels(0.0, 0.0)
        else:
            # Arcade-drive mixing: combine forward/reverse throttle (y) with steering (x)
            left_power = max(-1.0, min(1.0, y + x))
            right_power = max(-1.0, min(1.0, y - x))
            self.current_command = f"ANALOG (X:{self.x:+.2f}, Y:{self.y:+.2f})"
            self._set_wheels(left_power, right_power)

        self._print_simulation_state()

    def _power_to_dir_pwm(self, power: float) -> tuple[str, int]:
        if abs(power) < 0.05:
            return ("STOP", 0)
        direction = "FORWARD" if power > 0 else "REVERSE"
        pwm = round(abs(power) * config.DEFAULT_SPEED)
        return (direction, pwm)

    def _set_wheels(self, left_power: float, right_power: float):
        left_state = self._power_to_dir_pwm(left_power)
        right_state = self._power_to_dir_pwm(right_power)

        self.motor_states["front_left"] = left_state
        self.motor_states["rear_left"] = left_state
        self.motor_states["front_right"] = right_state
        self.motor_states["rear_right"] = right_state

    def _estimate_rpm(self, pwm: int) -> int:
        return round((pwm / 255) * self.max_rpm)

    def _print_simulation_state(self):
        print(f"\n[INPUT] -> {self.current_command}")
        print("-" * 64)
        for key, label in self.motor_names.items():
            direction, pwm = self.motor_states[key]
            est_rpm = self._estimate_rpm(pwm)
            print(
                f"  {label:<26} | {direction:<8} | PWM: {pwm:>3}/255 | ~{est_rpm:>3} RPM"
            )
        print("-" * 64)

    def get_status(self) -> dict:
        return {
            "command": self.current_command,
            "x": self.x,
            "y": self.y,
            "motors": {
                self.motor_names[key]: {
                    "direction": state[0],
                    "pwm": f"{state[1]} (~{self._estimate_rpm(state[1])} RPM)",
                }
                for key, state in self.motor_states.items()
            },
        }
