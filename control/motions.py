"""The commanded motions used in the mechanics tests."""

import math
from collections.abc import Callable
from typing import NamedTuple


class Command(NamedTuple):
    """Where the camera should point, in radians and radians per second."""

    pan: float
    pan_rate: float
    tilt: float
    tilt_rate: float


Motion = Callable[[float], Command]


def hold(pan_deg: float = 0.0, tilt_deg: float = 0.0) -> Motion:
    command = Command(math.radians(pan_deg), 0.0, math.radians(tilt_deg), 0.0)
    return lambda time_s: command


def sweep(axis: str, speed_dps: float, start_deg: float, other_deg: float = 0.0) -> Motion:
    """Turns one axis at a steady speed from the first instant."""
    return _one_axis(axis, other_deg, lambda t: (start_deg + speed_dps * t, speed_dps))


def dart(
    axis: str,
    accel_dps2: float,
    speed_dps: float,
    start_deg: float = 0.0,
    other_deg: float = 0.0,
    start_s: float = 0.3,
) -> Motion:
    """Stands still, then speeds up suddenly and keeps going."""
    ramp_s = speed_dps / accel_dps2

    def profile(time_s: float) -> tuple[float, float]:
        t = max(0.0, time_s - start_s)
        ramp = min(t, ramp_s)
        angle = start_deg + accel_dps2 * ramp**2 / 2 + speed_dps * (t - ramp)
        return angle, accel_dps2 * ramp

    return _one_axis(axis, other_deg, profile)


def _one_axis(axis: str, other_deg: float, profile) -> Motion:
    if axis not in ("pan", "tilt"):
        raise ValueError(f"axis must be 'pan' or 'tilt', got {axis!r}")
    other = math.radians(other_deg)

    def motion(time_s: float) -> Command:
        angle, rate = (math.radians(x) for x in profile(time_s))
        if axis == "pan":
            return Command(angle, rate, other, 0.0)
        return Command(other, 0.0, angle, rate)

    return motion
