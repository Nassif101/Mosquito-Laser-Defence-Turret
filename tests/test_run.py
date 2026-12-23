import numpy as np
import pytest

from control.motions import hold, sweep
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
