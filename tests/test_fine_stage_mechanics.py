"""Tests T2 to T4 with the fine stage active."""

import pytest

from evaluation.mechanics import t2_slow_sweeps, t3_darts, t4_imbalance
from evaluation.report import _tests, _write_summary
from models.common.params import load_params

PARAMS = load_params()


def test_t2_passes_on_both_axes():
    results = t2_slow_sweeps(PARAMS, fine_locked=False)
    assert [r.passed for r in results] == [True] * 6
    assert all(0 < r.measured["fine_travel_deg"] < 1 for r in results)


def test_t3_fails_when_the_fine_stage_hits_its_stop():
    """The stop must fail the test even where the pointing error alone would pass."""
    tight = PARAMS.with_changes(fine_range_deg=[-0.02, 0.02], dart_error_limit_deg=10)
    hardest = [r for r in t3_darts(tight, fine_locked=False, seeds=(1,)) if r.case["accel_dps2"] == 2000]
    assert [r.passed for r in hardest] == [False] * 4


@pytest.fixture(scope="module")
def imbalance():
    return t4_imbalance(PARAMS, fine_locked=False)


def test_t4_limits(imbalance):
    assert [(r.case["tilt_deg"], r.case["payload_offset_mm"]) for r in imbalance] == [
        (tilt, offset) for tilt in (-20, 0, 55) for offset in (0, 0.2, 0.5, 1.0)
    ]
    for r in imbalance:
        if r.case["payload_offset_mm"] <= 0.2:
            assert r.passed == (r.measured["jitter_deg"] < 0.03)
        else:
            assert r.passed is None


def test_t4_shows_the_coils_working_harder_when_off_balance(imbalance):
    effort = [r.measured["coil_torque_mnm"] for r in imbalance if r.case["tilt_deg"] == 0]
    # 1 mm x 0.2 kg x g is about 2 mN m
    assert effort[3] > effort[0] + 1


def test_t4_can_be_reported(imbalance, tmp_path):
    _write_summary(tmp_path / "summary.md", {"T4": imbalance}, _tests(PARAMS, False), "active")
    summary = (tmp_path / "summary.md").read_text(encoding="utf-8")
    assert "6 of 6 passed" in summary and "recorded" in summary
    _tests(PARAMS, False)["T4"].plot(tmp_path / "t4.png", imbalance)
    assert (tmp_path / "t4.png").stat().st_size > 5000
