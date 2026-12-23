"""A simple controller, only good enough to move an axis during a test."""

import math


class Pid:
    """Follows a target angle and rate, working from a measured angle only.

    It gets no warning of acceleration, because a real mosquito gives none.
    """

    def __init__(
        self,
        inertia: float,
        bandwidth_hz: float,
        torque_limit: float,
        filter_hz: float,
        dt: float,
        rate: float = 0.0,
    ):
        w = 2 * math.pi * bandwidth_hz
        self.kp = inertia * w**2
        self.kd = 1.6 * inertia * w
        self.ki = 0.15 * inertia * w**3
        self.torque_limit = torque_limit
        self.dt = dt
        self.smoothing = 1 - math.exp(-2 * math.pi * filter_hz * dt)
        self.rate = rate
        self.previous = None
        self.total_error = 0.0

    def step(self, target: float, target_rate: float, measured: float) -> float:
        if self.previous is not None:
            change = (measured - self.previous) / self.dt
            self.rate += self.smoothing * (change - self.rate)
        self.previous = measured
        error = target - measured
        total_error = self.total_error + error * self.dt
        torque = self.kp * error + self.kd * (target_rate - self.rate) + self.ki * total_error
        limited = max(-self.torque_limit, min(self.torque_limit, torque))
        # At the limit, do not pile up error: it would be paid back later as overshoot.
        if limited == torque or error * torque < 0:
            self.total_error = total_error
        return limited
