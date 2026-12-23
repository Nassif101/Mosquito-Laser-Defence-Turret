import math

import mujoco
import numpy as np
import pytest

from models.common.params import load_params
from models.mujoco.build import build_model, camera_rotation

PARAMS = load_params()


def posed(model, **joints_deg):
    data = mujoco.MjData(model)
    for name, angle in joints_deg.items():
        data.joint(name).qpos[0] = math.radians(angle)
    mujoco.mj_forward(model, data)
    return data


def swing_frequency(params, joint):
    """Lets one fine joint swing freely while pan and tilt are held still."""
    model = build_model(params)
    model.dof_armature[:2] = 1000
    data = posed(model, **{joint: 1.0})
    angles = []
    for _ in range(20000):
        mujoco.mj_step(model, data)
        angles.append(data.joint(joint).qpos[0])
    angles = np.array(angles)
    falls = np.flatnonzero((angles[:-1] > 0) & (angles[1:] <= 0))
    return (len(falls) - 1) / ((falls[-1] - falls[0]) * model.opt.timestep)


@pytest.mark.parametrize(
    "locked, names",
    [(False, ["pan", "tilt", "fine_yaw", "fine_pitch"]), (True, ["pan", "tilt"])],
)
def test_joint_names(locked, names):
    model = build_model(PARAMS, fine_locked=locked)
    assert [model.joint(i).name for i in range(model.njnt)] == names


def test_inertia_matches_params():
    model = build_model(PARAMS, fine_locked=True)
    data = posed(model)
    for axis, expected in enumerate([PARAMS.pan_inertia, PARAMS.tilt_inertia]):
        unit, column = np.zeros(2), np.zeros(2)
        unit[axis] = 1
        mujoco.mj_mulM(model, data, column, unit)
        assert column[axis] == pytest.approx(expected, rel=1e-3)


@pytest.mark.parametrize("joint, world_axis", [("tilt", 2), ("fine_pitch", 2), ("pan", 1), ("fine_yaw", 1)])
def test_positive_directions(joint, world_axis):
    """Positive tilt looks up (+Z). Positive pan looks left (+Y)."""
    model = build_model(PARAMS)
    view = camera_rotation(model, posed(model, **{joint: 2.0}))[:, 0]
    assert view[world_axis] == pytest.approx(math.sin(math.radians(2)), rel=1e-6)


def test_gravity_torque():
    params = PARAMS.with_changes(payload_offset_m=[0.001, 0, 0])
    data = posed(build_model(params, fine_locked=True))
    assert data.joint("tilt").qfrc_bias[0] == pytest.approx(1.962e-3, rel=0.01)


@pytest.mark.parametrize(
    "joint, mass, hertz", [("fine_pitch", 0.2, 4.15), ("fine_yaw", 0.2, 3.66), ("fine_pitch", 0.4, 2.94)]
)
def test_fine_stage_frequency(joint, mass, hertz):
    params = PARAMS.with_changes(payload_mass_kg=mass)
    assert swing_frequency(params, joint) == pytest.approx(hertz, rel=0.02)


def test_stops_hold():
    model = build_model(PARAMS)
    data = mujoco.MjData(model)
    furthest = 0.0
    for _ in range(5000):
        data.joint("fine_pitch").qfrc_applied[0] = 0.020
        mujoco.mj_step(model, data)
        furthest = max(furthest, math.degrees(data.joint("fine_pitch").qpos[0]))
    assert 2.9 < furthest < 3.1


def test_looks_do_not_change_the_physics():
    model = build_model(PARAMS)
    assert not model.geom_contype.any() and not model.geom_conaffinity.any()
    assert model.body_mass.sum() == pytest.approx(0.2 + 0.06 + 0.10 + 0.19)
