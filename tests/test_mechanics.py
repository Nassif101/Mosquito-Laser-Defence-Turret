import math

import pytest

from evaluation.mechanics import dart_jobs, off_balance, t1_starting_friction, t2_slow_sweeps, t3_darts
from models.common.params import load_params

PARAMS = load_params()


def test_t1_recovers_friction():
    """Finds the 0.33 mN m put into the model, without mistaking gravity for friction."""
    pan, tilt = t1_starting_friction(PARAMS)
    assert (pan.case["axis"], tilt.case["axis"]) == ("pan", "tilt")
    for result in (pan, tilt):
        assert result.measured["friction_mnm"] == pytest.approx(0.33, rel=0.1)
        assert result.passed is True
    assert pan.measured["gravity_mnm"] == pytest.approx(0, abs=0.01)
    # 0.2 kg x 0.2 mm + 0.1 kg x 0.5 mm, times g
    assert tilt.measured["gravity_mnm"] == pytest.approx(0.883, rel=0.02)
    assert pan.measured["with_cogging_mnm"] == pytest.approx(5.33, rel=0.05)


def test_t1_fails_when_too_stiff():
    stiff = PARAMS.with_changes(bearing_friction_nm=0.6e-3, cogging_nm=0)
    assert [r.passed for r in t1_starting_friction(stiff)] == [False, False]


def test_t1_gives_up_when_the_motor_cannot_move_the_axis():
    jammed = PARAMS.with_changes(bearing_friction_nm=5e-3, cogging_nm=0, coarse_torque_limit_nm=2e-3)
    for result in t1_starting_friction(jammed):
        assert result.passed is False
        assert result.measured["friction_mnm"] is None


def test_t2_covers_all_cases():
    results = t2_slow_sweeps(PARAMS, fine_locked=True)
    assert [(r.case["axis"], r.case["speed_dps"]) for r in results] == [
        (axis, speed) for axis in ("pan", "tilt") for speed in (5, 10, 20)
    ]
    for r in results:
        assert r.test == "T2" and 0 < r.measured["jitter_deg"] < 0.1
        assert r.passed == (r.measured["jitter_deg"] < 0.03)


def test_t2_reports_the_worst_seed():
    from control.motions import sweep
    from simulation.run import run

    params = PARAMS.with_changes(payload_offset_m=[0.0002, 0, 0], cradle_offset_m=[0.0005, 0, 0])
    by_hand = [run(params, sweep("pan", 5, start_deg=-7.5), 3.0, seed=s).jitter_deg() for s in range(1, 6)]
    first = t2_slow_sweeps(PARAMS, fine_locked=True)[0]
    assert first.measured["jitter_deg"] == max(by_hand) > min(by_hand)


def test_t3_reaches_top_speed():
    results = t3_darts(PARAMS, fine_locked=True, seeds=(1,))
    assert len(results) == 14
    fastest = [r for r in results if r.case["speed_dps"] == 240]
    assert [r.case["payload_g"] for r in fastest] == [200, 400]
    for r in fastest:
        assert r.case["axis"] == "pan" and r.measured["top_speed_dps"] >= 238
    for r in results:
        assert r.passed == (r.measured["error_deg"] < 0.1 and r.measured["top_speed_dps"] >= 0.99 * r.case["speed_dps"])


def test_t3_fails_when_the_motor_is_too_weak_to_reach_speed():
    weak = PARAMS.with_changes(coarse_torque_limit_nm=0.008)
    fast_pan = [r for r in t3_darts(weak, fine_locked=True, seeds=(1,)) if r.case["speed_dps"] == 240][1]
    assert fast_pan.passed is False


def test_offsets_in_the_parameter_file_count():
    """CAD offsets must reach the tests, with the allowed error added on top."""
    as_drawn = off_balance(PARAMS.with_changes(payload_offset_m=[0.02, 0, 0.01], cradle_offset_m=[-0.03, 0, 0]))
    assert as_drawn.payload_offset_m == pytest.approx((0.0202, 0, 0.01))
    assert as_drawn.cradle_offset_m == pytest.approx((-0.0305, 0, 0))
    one_mm = PARAMS.with_changes(cradle_offset_m=[1e-3, 0, 0])
    _, tilt = t1_starting_friction(one_mm)
    assert tilt.measured["gravity_mnm"] == pytest.approx(0.883 + 0.1 * 9.81 * 1, rel=0.05)


def test_t2_fails_a_turret_that_is_stuck():
    """A stuck axis falls behind in a perfectly straight line, so its jitter looks superb."""
    stuck = PARAMS.with_changes(bearing_friction_nm=0.13)
    results = t2_slow_sweeps(stuck, fine_locked=True, seeds=(1,))
    assert [r.passed for r in results] == [False] * 6
    assert all(r.measured["error_deg"] > 5 for r in results)


def test_t3_covers_the_angles_where_the_encoder_is_worst():
    starts = {round(math.degrees(job.motion()(0).pan)) for job in dart_jobs(PARAMS, True, (1,))[:12]}
    assert {-45, 45} <= starts
    perfect = PARAMS.with_changes(encoder_error_deg=0)
    real, ideal = (t3_darts(p, fine_locked=False, seeds=(1,))[4].measured for p in (PARAMS, perfect))
    assert real["error_deg"] > ideal["error_deg"] + 0.03
    assert abs(real["worst_start_deg"]) == 45


def test_top_speeds_come_from_the_parameter_file():
    slower = PARAMS.with_changes(pan_speed_dps=200, tilt_speed_dps=100)
    cases = [r.case for r in t3_darts(slower, fine_locked=True, seeds=(1,))]
    assert max(c["speed_dps"] for c in cases if c["axis"] == "pan") == 200
    assert max(c["speed_dps"] for c in cases if c["axis"] == "tilt") == 100
