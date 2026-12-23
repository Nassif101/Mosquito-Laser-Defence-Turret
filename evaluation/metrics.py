"""How far off the camera points, and how much it jitters."""

import math

import numpy as np

from control.motions import Command


def pointing_error(actual: np.ndarray, command: Command) -> tuple[float, float, float]:
    """Degrees the camera is off to its left, upwards and in roll."""
    cp, sp = math.cos(command.pan), math.sin(command.pan)
    ct, st = math.cos(command.tilt), math.sin(command.tilt)
    wanted = np.array([[cp * ct, -sp, -cp * st], [sp * ct, cp, -sp * st], [st, 0.0, ct]])
    off = wanted.T @ actual
    return (
        math.degrees(math.atan2(off[1, 0], off[0, 0])),
        math.degrees(math.asin(max(-1.0, min(1.0, off[2, 0])))),
        math.degrees(math.atan2(off[2, 1], off[2, 2])),
    )


def jitter_deg(
    time_s: np.ndarray,
    sideways_deg: np.ndarray,
    up_deg: np.ndarray,
    skip_s: float = 1.0,
    window_s: float = 0.5,
) -> float:
    """Largest departure from a straight line within any half-second window."""
    samples = round(window_s / (time_s[1] - time_s[0]))
    keep = time_s > skip_s
    errors = np.column_stack([sideways_deg, up_deg])[keep]
    if len(errors) < samples:
        raise ValueError(f"run is too short: jitter needs more than {skip_s + window_s} s")
    line = np.column_stack([np.ones(samples), np.linspace(-1, 1, samples)])
    worst = 0.0
    for start in range(0, len(errors) - samples + 1, samples // 2):
        window = errors[start : start + samples]
        fit, *_ = np.linalg.lstsq(line, window, rcond=None)
        worst = max(worst, np.linalg.norm(window - line @ fit, axis=1).max())
    return float(worst)
