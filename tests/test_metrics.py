import math

import numpy as np
import pytest

from control.motions import Command
from evaluation.metrics import jitter_deg, pointing_error
from models.common.params import load_params
from models.mujoco.build import build_model, camera_rotation

TIME = np.arange(1, 3001) * 1e-3
STILL = np.zeros_like(TIME)


def turn(axis, angle_deg):
    c, s = math.cos(math.radians(angle_deg)), math.sin(math.radians(angle_deg))
    return {
        "left": np.array([[c, -s, 0], [s, c, 0], [0, 0, 1]]),
        "up": np.array([[c, 0, -s], [0, 1, 0], [s, 0, c]]),
        "roll": np.array([[1, 0, 0], [0, c, -s], [0, s, c]]),
    }[axis]


@pytest.mark.parametrize("pose", [(0, 0), (100, 55), (-40, -30)])
@pytest.mark.parametrize("axis, expected", [("left", (1, 0, 0)), ("up", (0, 1, 0)), ("roll", (0, 0, 1))])
def test_pointing_error_signs(pose, axis, expected):
    pan, tilt = pose
    commanded = turn("left", pan) @ turn("up", tilt)
    command = Command(math.radians(pan), 0, math.radians(tilt), 0)
    assert pointing_error(commanded @ turn(axis, 1), command) == pytest.approx(expected, abs=1e-9)


def test_pointing_error_agrees_with_the_turret():
    """Pan and tilt mean the same thing to the commands and to the MuJoCo turret."""
    import mujoco

    model = build_model(load_params())
    data = mujoco.MjData(model)
    data.joint("pan").qpos[0], data.joint("tilt").qpos[0] = 0.7, 0.4
    mujoco.mj_forward(model, data)
    assert pointing_error(camera_rotation(model, data), Command(0.7, 0, 0.4, 0)) == pytest.approx((0, 0, 0), abs=1e-9)


def test_jitter_ignores_drift():
    assert jitter_deg(TIME, 0.5 + 0.2 * TIME, -0.1 * TIME) < 1e-9


def test_jitter_finds_ripple():
    ripple = 0.02 * np.sin(2 * np.pi * 7 * TIME)
    assert jitter_deg(TIME, ripple, STILL) == pytest.approx(0.02, rel=0.15)
    assert jitter_deg(TIME, STILL, ripple) == pytest.approx(0.02, rel=0.15)


def test_jitter_combines_both_directions():
    ripple = 0.02 * np.sin(2 * np.pi * 7 * TIME)
    assert jitter_deg(TIME, ripple, ripple) == pytest.approx(0.02 * math.sqrt(2), rel=0.15)


def test_jitter_skips_the_start():
    shaky_start = np.where(TIME < 0.9, 5.0, 0.0)
    assert jitter_deg(TIME, shaky_start, STILL) < 1e-9


def test_jitter_needs_enough_data():
    short = TIME < 1.2
    with pytest.raises(ValueError, match="too short"):
        jitter_deg(TIME[short], STILL[short], STILL[short])
