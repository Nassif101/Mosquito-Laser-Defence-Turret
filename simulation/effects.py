"""The imperfections: friction, cable drag, motor cogging and sensor errors."""

import math

import numpy as np

from models.common.params import TurretParams


# Below this share of full friction an axis only flexes and springs back.
STICKS_BELOW = 0.8


class Drag:
    """Dry friction that truly sticks at rest instead of creeping.

    This is the elasto-plastic model of Dupont et al. (2002). The simpler Dahl
    model drifts whenever a loaded axis vibrates.
    """

    def __init__(self, torque_nm: float, breakaway_rad: float):
        self.torque_nm = torque_nm
        self.breakaway_rad = breakaway_rad
        self.z = 0.0  # share of full friction built up so far, from -1 to 1

    def step(self, rate: float, dt: float) -> float:
        """Torque opposing the motion, after moving at this rate for dt seconds."""
        z = self.z + rate * (1 - self._slip(rate)) / self.breakaway_rad * dt
        self.z = max(-1.0, min(1.0, z))
        return -self.torque_nm * self.z

    def _slip(self, rate: float) -> float:
        """Share of the movement that slides (1) rather than flexes (0)."""
        level = abs(self.z)
        if level <= STICKS_BELOW or rate * self.z < 0:
            return 0.0
        middle, width = (1 + STICKS_BELOW) / 2, 1 - STICKS_BELOW
        return level * (0.5 + 0.5 * math.sin(math.pi * (level - middle) / width))


def cogging(angle_rad: float, params: TurretParams) -> float:
    return -params.cogging_nm * math.sin(params.cogging_cycles * angle_rad)


class Encoder:
    """Coarse axis sensor: a slowly varying error, random noise and fixed steps."""

    def __init__(self, params: TurretParams, rng: np.random.Generator):
        self.error = math.radians(params.encoder_error_deg)
        self.cycles = params.encoder_error_cycles
        self.noise = math.radians(params.encoder_noise_deg)
        self.step_rad = 2 * math.pi / 2**params.encoder_bits
        self.rng = rng

    def read(self, angle_rad: float) -> float:
        reading = angle_rad + self.error * math.sin(self.cycles * angle_rad)
        reading += self.noise * self.rng.standard_normal()
        return round(reading / self.step_rad) * self.step_rad


class FineSensor:
    """Fine axis sensor: random noise only."""

    def __init__(self, params: TurretParams, rng: np.random.Generator):
        self.noise = math.radians(params.fine_sensor_noise_deg)
        self.rng = rng

    def read(self, angle_rad: float) -> float:
        return angle_rad + self.noise * self.rng.standard_normal()
