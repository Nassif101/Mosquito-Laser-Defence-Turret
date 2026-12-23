import math

import numpy as np
import pytest

from control.motions import hold
from models.common.params import load_params
from simulation.run import Shake, run

PARAMS = load_params()


def test_without_friction_or_control_the_camera_stays_put_while_the_mount_rocks():
    """A free axis lets the mount turn underneath it. This checks the sign and size of the rocking."""
    free = PARAMS.with_changes(
        cogging_nm=0, bearing_friction_nm=0, coarse_cable_drag_nm=0, coarse_torque_limit_nm=1e-12
    )
    for kind in ("yaw", "pitch"):
        trace = run(free, hold(), 0.5, shake=Shake(kind, 0.05, 10))
        joint = trace.joint_deg[:, 0 if kind == "yaw" else 1]
        # The mount starts at full speed, so the camera drifts steadily: remove that line.
        error = trace.sideways_deg if kind == "yaw" else trace.up_deg
        drift = np.polyval(np.polyfit(trace.time_s, error, 1), trace.time_s)
        assert np.abs(error - drift).max() < 0.002
        assert np.ptp(joint - np.polyval(np.polyfit(trace.time_s, joint, 1), trace.time_s)) > 0.08


def test_sideways_shaking_turns_an_unbalanced_turret():
    lopsided = PARAMS.with_changes(cradle_offset_m=[0.02, 0, 0], cogging_nm=0)
    shaken = run(lopsided, hold(), 0.5, shake=Shake("sideways", 1.0, 5))
    still = run(lopsided, hold(), 0.5)
    assert np.ptp(shaken.sideways_deg) > 1.5 * np.ptp(still.sideways_deg)


def test_pitch_rocking_needs_the_turret_facing_forwards():
    with pytest.raises(ValueError, match="pan"):
        run(PARAMS, hold(pan_deg=30), 0.1, shake=Shake("pitch", 0.05, 10))


def test_unknown_shake_is_refused():
    with pytest.raises(ValueError, match="roll"):
        Shake("roll", 0.05, 10)
