import pytest

from evaluation.studies import _crossing, t5_vibration, t6_variation, t7_stage_comparison
from models.common.params import load_params

PARAMS = load_params()


@pytest.fixture(scope="module")
def vibration():
    return t5_vibration(PARAMS)


@pytest.fixture(scope="module")
def variation():
    return t6_variation(PARAMS)


@pytest.fixture(scope="module")
def comparison():
    return t7_stage_comparison(PARAMS)


def pick(results, **case):
    return [r for r in results if case.items() <= r.case.items()]


def test_t5_covers_every_shake(vibration):
    assert len(vibration) == 2 * 3 * 7
    assert all(r.passed is None for r in vibration)


@pytest.mark.parametrize("kind", ["yaw", "pitch"])
@pytest.mark.parametrize("stage", ["locked", "active"])
def test_slow_rocking_passes_through(vibration, kind, stage):
    (slow,) = pick(vibration, shake=kind, frequency_hz=1, fine_stage=stage)
    assert 0.95 < slow.measured["camera_per_mount"] < 1.05


@pytest.mark.parametrize("stage", ["locked", "active"])
def test_fast_rocking_is_filtered(vibration, stage):
    (fast,) = pick(vibration, shake="yaw", frequency_hz=100, fine_stage=stage)
    assert fast.measured["camera_per_mount"] < 0.5


def test_balanced_turret_ignores_sideways_shaking(vibration):
    for r in pick(vibration, shake="sideways", frequency_hz=10):
        assert r.measured["deg_per_ms2"] < 0.002


def test_t6_finds_cogging_limit(variation):
    limits = {
        (r.case["axis"], r.case["fine_stage"]): r.measured["cogging_limit_mnm"]
        for r in variation
        if "cogging_limit_mnm" in r.measured
    }
    assert 8 < limits["pan", "locked"] < 13
    assert 3 < limits["tilt", "locked"] < 5
    # The fine stage copes with everything tried, so there is no limit to report.
    assert limits["pan", "active"] is None and limits["tilt", "active"] is None


def test_t6_covers_every_change(variation):
    tried = [r.case["change"] for r in pick(variation, axis="pan", fine_stage="locked")]
    assert tried == [
        "Cogging 0", "Cogging 3", "Cogging 5", "Cogging 10", "Cogging 20",
        "Fine cable drag 0", "Fine cable drag 2", "Friction x0.5", "Friction x3",
        "Payload 400 g", "Harsh mix", "Cogging limit",
    ]  # fmt: skip


def test_t7_covers_all_combinations(comparison):
    found = [(r.case["fine_stage"], r.case["cogging_mnm"], r.case["bandwidth_hz"]) for r in comparison]
    assert sorted(found) == sorted(
        (stage, cogging, hertz) for stage in ("locked", "active") for cogging in (0, 5) for hertz in (10, 20, 30)
    )


def test_t7_agrees_with_t2(comparison):
    from evaluation.mechanics import t2_slow_sweeps

    (default,) = pick(comparison, fine_stage="locked", cogging_mnm=5, bandwidth_hz=20)
    alone = t2_slow_sweeps(PARAMS, fine_locked=True, seeds=(1,))
    assert default.measured["pan_jitter_deg"] == max(r.measured["jitter_deg"] for r in alone[:3])
    assert default.measured["tilt_jitter_deg"] == max(r.measured["jitter_deg"] for r in alone[3:])


def test_crossing_between_and_outside_the_levels():
    assert _crossing((0, 3, 5), [0.01, 0.02, 0.04], 0.03) == pytest.approx(4)
    assert _crossing((0, 3, 5), [0.03, 0.04, 0.05], 0.03) == 0
    assert _crossing((0, 3, 5), [0.01, 0.01, 0.02], 0.03) is None
