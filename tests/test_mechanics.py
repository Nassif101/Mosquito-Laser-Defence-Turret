import pytest

from evaluation.mechanics import t1_starting_friction, t2_slow_sweeps, t3_darts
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
    results = t3_darts(PARAMS, fine_locked=True)
    assert len(results) == 14
    fastest = [r for r in results if r.case["speed_dps"] == 240]
    assert [r.case["payload_g"] for r in fastest] == [200, 400]
    for r in fastest:
        assert r.case["axis"] == "pan" and r.measured["top_speed_dps"] >= 238
    for r in results:
        assert r.passed == (r.measured["error_deg"] < 0.1 and r.measured["top_speed_dps"] >= 0.99 * r.case["speed_dps"])


def test_t3_fails_when_the_motor_is_too_weak_to_reach_speed():
    weak = PARAMS.with_changes(coarse_torque_limit_nm=0.008)
    fast_pan = [r for r in t3_darts(weak, fine_locked=True) if r.case["speed_dps"] == 240][1]
    assert fast_pan.passed is False
