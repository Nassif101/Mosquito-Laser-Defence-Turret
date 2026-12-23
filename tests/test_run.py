import math

import numpy as np
import pytest

from control.motions import Command, dart, hold, sweep
from models.common.params import load_params
from simulation.run import SimulationUnstable, run

PARAMS = load_params()


def sweep_jitter(axis, params=PARAMS, **options):
    return run(params, sweep(axis, 10, start_deg=-15), 3.0, **options).jitter_deg()


def test_pan_sweep_is_smooth():
    assert 0.010 < sweep_jitter("pan") < 0.020


def test_tilt_is_rougher_than_pan():
    assert sweep_jitter("tilt") > 1.5 * sweep_jitter("pan")


def test_no_cogging_is_smoother():
    assert sweep_jitter("pan", PARAMS.with_changes(cogging_nm=0)) < 0.006


def test_trace_records_the_motion():
    trace = run(PARAMS, sweep("tilt", 10, start_deg=-15), 2.0)
    assert len(trace.time_s) == 2000
    assert trace.time_s[-1] == pytest.approx(2.0)
    assert trace.joint_deg.shape == trace.joint_rate_dps.shape == trace.torque_nm.shape == (2000, 2)
    assert trace.joint_deg[-1] == pytest.approx([0, 5], abs=0.15)
    assert trace.joint_rate_dps[:, 1].mean() == pytest.approx(10, abs=0.2)
    assert trace.max_error_deg() == np.hypot(trace.sideways_deg, trace.up_deg).max() < 0.2


def test_same_seed_same_result():
    first, second, other = (run(PARAMS, hold(), 0.2, seed=s) for s in (3, 3, 4))
    assert np.array_equal(first.sideways_deg, second.sideways_deg)
    assert np.array_equal(first.torque_nm, second.torque_nm)
    assert not np.array_equal(first.sideways_deg, other.sideways_deg)


def test_refuses_motion_past_travel():
    with pytest.raises(ValueError, match="tilt"):
        run(PARAMS, sweep("tilt", 20, start_deg=10), 3.0)


def test_unstable_run_raises():
    """MuJoCo resets itself to zero when it blows up, which would look perfectly smooth."""
    params = PARAMS.with_changes(flexure_stiffness=1e6, payload_offset_m=[0.001, 0, 0])
    with pytest.raises(SimulationUnstable):
        run(params, hold(), 0.2, fine_locked=False)


@pytest.mark.parametrize("axis", ["pan", "tilt"])
def test_fine_stage_reduces_jitter(axis):
    assert sweep_jitter(axis, fine_locked=False) < 0.010


def test_fine_stage_fixes_tilt():
    assert sweep_jitter("tilt", fine_locked=False) < sweep_jitter("tilt") / 3


def test_fine_stage_corrects_when_looking_up():
    motion = sweep("pan", 10, start_deg=-15, other_deg=55)
    assert run(PARAMS, motion, 3.0, fine_locked=False).jitter_deg() < 0.010


HEAVY = PARAMS.with_changes(payload_mass_kg=0.4)
HARD_DART = dart("pan", 2000, 120)
HARD_DART_S = 0.3 + 120 / 2000 + 0.15


def test_hard_dart():
    locked = run(HEAVY, HARD_DART, HARD_DART_S)
    active = run(HEAVY, HARD_DART, HARD_DART_S, fine_locked=False)
    assert active.max_error_deg() < locked.max_error_deg() / 5
    assert 1 < active.fine_travel_deg() < 2
    assert not active.fine_on_stop
    assert locked.fine_travel_deg() == 0


def test_stop_contact_is_flagged():
    tight = HEAVY.with_changes(fine_range_deg=[-0.2, 0.2])
    assert run(tight, HARD_DART, HARD_DART_S, fine_locked=False).fine_on_stop


def test_fine_stage_does_not_change_the_main_sensors():
    """Locked and active runs see the same encoder noise, so comparing them is fair."""
    params = PARAMS.with_changes(cogging_nm=0, fine_cable_drag_nm=0)
    locked, active = (run(params, hold(), 0.001, fine_locked=x) for x in (True, False))
    assert locked.torque_nm[0, :2] == pytest.approx(active.torque_nm[0, :2], rel=0.05)


def test_a_hard_dart_stays_under_control_after_the_motor_was_at_its_limit():
    fast = HEAVY.with_changes(coarse_bandwidth_hz=30)
    trace = run(fast, HARD_DART, 0.3 + 120 / 2000 + 0.6, fine_locked=False)
    assert trace.max_error_deg() < 0.2 and not trace.fine_on_stop


def test_control_delay_makes_a_dart_worse():
    motion = dart("pan", 600, 120)
    prompt, late = (run(PARAMS.with_changes(control_delay_s=s), motion, 0.8) for s in (0, 5e-3))
    assert late.max_error_deg() > 1.2 * prompt.max_error_deg()


def test_control_delay_holds_back_the_first_torque():
    trace = run(PARAMS.with_changes(control_delay_s=5e-3), sweep("pan", 10, start_deg=0), 0.02)
    assert (trace.torque_nm[:4] == 0).all() and (trace.torque_nm[6:, 0] != 0).any()


@pytest.mark.parametrize("axis", ["pan", "tilt"])
def test_friction_hardly_matters_even_when_reversing(axis):
    """Weaves 3 degrees each way. Supports the design's claim that cogging matters more."""

    def weave(time_s):
        w = math.pi
        angle, rate = math.radians(3) * math.sin(w * time_s), math.radians(3) * w * math.cos(w * time_s)
        still = Command(0.0, 0.0, 0.0, 0.0)
        return still._replace(**{axis: angle, f"{axis}_rate": rate})

    sticky = PARAMS.with_changes(
        bearing_friction_nm=3 * PARAMS.bearing_friction_nm, coarse_cable_drag_nm=3 * PARAMS.coarse_cable_drag_nm
    )
    normal, rough = (run(p, weave, 3.0).jitter_deg() for p in (PARAMS, sticky))
    assert abs(rough - normal) < 0.001
