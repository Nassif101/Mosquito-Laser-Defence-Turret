import math

import mujoco
import numpy as np
import pytest

from models.common.params import load_params
from models.mujoco.build import PHYSICS_STEP_S, build_model
from simulation.effects import Drag, Encoder, FineSensor, cogging
from simulation.one_axis import coast

PARAMS = load_params()
BREAKAWAY = math.radians(0.05)


def middle(values):
    return (max(values) + min(values)) / 2


def test_drag_sticks():
    """A sudden push at half the drag torque moves an axis slightly, and it never creeps."""
    drag, dt, angle, rate, angles = Drag(1e-3, BREAKAWAY), 1e-4, 0.0, 0.0, []
    for _ in range(100000):
        rate += (0.5e-3 + drag.step(rate, dt)) / 1.7e-3 * dt
        angle += rate * dt
        angles.append(math.degrees(angle))
    sixth_second, tenth_second = angles[50000:60000], angles[90000:]
    assert max(angles) < 0.1
    assert middle(tenth_second) == pytest.approx(middle(sixth_second), abs=0.001)


@pytest.mark.parametrize("direction", [1, -1])
def test_drag_limit(direction):
    drag = Drag(1e-3, BREAKAWAY)
    for _ in range(20000):
        torque = drag.step(direction * math.radians(10), 1e-4)
    assert torque == pytest.approx(-direction * 1e-3, rel=0.01)


def test_cogging_period():
    period = math.radians(360 / 264)
    quarter = cogging(period / 4, PARAMS)
    assert quarter == pytest.approx(-5e-3)
    assert cogging(period / 4 + 7 * period, PARAMS) == pytest.approx(quarter)


def test_encoder():
    angles = np.radians(np.linspace(-90, 90, 20001))
    encoder = Encoder(PARAMS, np.random.default_rng(1))
    error = np.degrees([encoder.read(a) - a for a in angles])
    slow = np.convolve(error, np.ones(201) / 201, mode="valid")
    assert 0.06 < np.abs(slow).max() < 0.072
    still = Encoder(PARAMS, np.random.default_rng(1))
    assert np.std(np.degrees([still.read(0.0) for _ in range(20000)])) == pytest.approx(0.003, rel=0.1)


def test_encoder_steps():
    params = PARAMS.with_changes(encoder_bits=8, encoder_noise_deg=0, encoder_error_deg=0)
    readings = {Encoder(params, np.random.default_rng(1)).read(a) for a in np.linspace(0, 0.1, 500)}
    assert len(readings) == 5  # 0.1 rad covers about four 1.4 degree steps


def test_fine_sensor_noise():
    sensor = FineSensor(PARAMS, np.random.default_rng(1))
    readings = np.degrees([sensor.read(0.01) for _ in range(20000)])
    assert np.mean(readings) == pytest.approx(math.degrees(0.01), abs=1e-4)
    assert np.std(readings) == pytest.approx(0.002, rel=0.1)


@pytest.mark.parametrize("sensor", [Encoder, FineSensor])
def test_same_seed_same_readings(sensor):
    first, second = (sensor(PARAMS, np.random.default_rng(7)) for _ in range(2))
    assert [first.read(0.1) for _ in range(50)] == [second.read(0.1) for _ in range(50)]


def test_mujoco_matches_one_axis():
    model = build_model(PARAMS, fine_locked=True)
    data = mujoco.MjData(model)
    pan = data.joint("pan")
    drag = Drag(PARAMS.bearing_friction_nm + PARAMS.coarse_cable_drag_nm, BREAKAWAY)
    for _ in range(round(0.5 / PHYSICS_STEP_S)):
        pan.qfrc_applied[0] = 6e-3 + drag.step(pan.qvel[0], PHYSICS_STEP_S) + cogging(pan.qpos[0], PARAMS)
        mujoco.mj_step(model, data)
    expected = math.degrees(coast(PARAMS, 6e-3, 0.5))
    assert 20 < expected < 21
    assert math.degrees(pan.qpos[0]) == pytest.approx(expected, abs=0.02)
