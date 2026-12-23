import math

import pytest

from control.motions import dart, hold, sweep
from control.pid import Pid


def degrees(command):
    return tuple(math.degrees(x) for x in command)


def test_hold():
    assert degrees(hold(10, -5)(3.0)) == pytest.approx((10, 0, -5, 0))


def test_sweep_moves_one_axis():
    assert degrees(sweep("pan", 10, start_deg=-15, other_deg=55)(2.0)) == pytest.approx((5, 10, 55, 0))
    assert degrees(sweep("tilt", 10, start_deg=-15)(2.0)) == pytest.approx((0, 0, 5, 10))


@pytest.mark.parametrize(
    "time, angle, rate", [(0.0, -20, 0), (0.3, -20, 0), (0.4, -17, 60), (0.5, -8, 120), (0.6, 4, 120)]
)
def test_dart_profile(time, angle, rate):
    """600 deg/s2 up to 120 deg/s: still until 0.3 s, 12 degrees moved by 0.5 s."""
    assert degrees(dart("tilt", 600, 120, start_deg=-20)(time))[2:] == pytest.approx((angle, rate), abs=1e-9)


def test_unknown_axis_is_refused():
    with pytest.raises(ValueError, match="roll"):
        sweep("roll", 10, start_deg=0)


def test_pid_limits_torque():
    pid = Pid(inertia=1.7e-3, bandwidth_hz=20, torque_limit=0.06, filter_hz=200, dt=4e-4)
    assert pid.step(math.radians(90), 0, 0) == 0.06
    assert pid.step(math.radians(-90), 0, 0) == -0.06


def test_pid_follows_a_moving_target():
    """Drives a frictionless axis along a steady ramp with no lasting error."""
    inertia, dt, angle, rate = 1.7e-3, 4e-4, 0.0, 0.0
    pid = Pid(inertia, bandwidth_hz=20, torque_limit=0.06, filter_hz=200, dt=dt)
    for i in range(5000):
        target = 0.5 * i * dt
        rate += pid.step(target, 0.5, angle) / inertia * dt
        angle += rate * dt
    assert angle == pytest.approx(0.5 * 5000 * dt, abs=1e-5)


def test_pid_does_not_wind_up_while_the_motor_is_at_its_limit():
    """A second of being held back must not be paid for with a second of overshoot."""
    pid = Pid(inertia=1e-3, bandwidth_hz=30, torque_limit=0.06, filter_hz=100, dt=4e-4)
    for _ in range(2500):
        assert pid.step(1.0, 0.0, 0.0) == 0.06
    assert pid.step(0.0, 0.0, 0.0) == pytest.approx(0, abs=1e-3)
