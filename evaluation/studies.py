"""Tests T5 to T7 from docs/turret-mechanism-design.md, which map behaviour rather than judge it."""

import math
from collections.abc import Callable

import numpy as np

from control.motions import hold
from evaluation.mechanics import (
    AXES,
    Job,
    Result,
    dart_jobs,
    in_groups,
    judge_darts,
    judge_sweeps,
    off_balance,
    run_all,
    sweep_jobs,
)
from models.common.params import TurretParams
from simulation.run import Shake

STAGES = {"locked": True, "active": False}
ONE_SEED = (1,)

SHAKES = {"sideways": 1.0, "yaw": 0.05, "pitch": 0.05}  # m/s2, then degrees
SHAKE_FREQUENCIES_HZ = (1, 2, 4, 10, 20, 40, 100)
SHAKE_SETTLE_S = 1.0
SHAKE_MEASURE_S = 2.0  # a whole number of cycles at every frequency

COGGING_LEVELS_MNM = (0, 3, 5, 10, 20)
FINE_DRAG_LEVELS_MNM = (0, 2)
FRICTION_FACTORS = (0.5, 3)
BANDWIDTHS_HZ = (10, 20, 30)


def t5_vibration(params: TurretParams) -> list[Result]:
    """How much of the mount's shaking reaches the camera while it holds still."""
    params = off_balance(params)
    cases = [(kind, hertz, stage) for kind in SHAKES for hertz in SHAKE_FREQUENCIES_HZ for stage in STAGES]
    traces = run_all(
        Job(
            params,
            hold,
            SHAKE_SETTLE_S + SHAKE_MEASURE_S,
            STAGES[stage],
            shake=Shake(kind, SHAKES[kind], hertz),
        )
        for kind, hertz, stage in cases
    )
    results = []
    for (kind, hertz, stage), trace in zip(cases, traces, strict=True):
        error = trace.up_deg if kind == "pitch" else trace.sideways_deg
        swing = _swing(trace.time_s, error, hertz) / SHAKES[kind]
        name = "deg_per_ms2" if kind == "sideways" else "camera_per_mount"
        case = {"shake": kind, "frequency_hz": hertz, "fine_stage": stage}
        results.append(Result("T5", case, {name: swing}, None))
    return results


def _swing(time_s: np.ndarray, error_deg: np.ndarray, hertz: float) -> float:
    """Size of the back-and-forth motion at one frequency, ignoring drift and noise."""
    keep = time_s > SHAKE_SETTLE_S
    time_s, error_deg = time_s[keep], error_deg[keep]
    phase = 2 * math.pi * hertz * time_s
    columns = np.column_stack([np.sin(phase), np.cos(phase), np.ones_like(time_s), time_s])
    (sine, cosine, *_), *_ = np.linalg.lstsq(columns, error_deg, rcond=None)
    return math.hypot(sine, cosine)


def t6_variation(params: TurretParams) -> list[Result]:
    """Slow sweeps with one value changed at a time, and once with everything bad together."""
    changes = _changes(params)
    combinations = [(changed, stage) for stage in STAGES for changed in changes.values()]
    judged = _judge_each(combinations, sweep_jobs, judge_sweeps)

    results = []
    for stage, tests in zip(STAGES, in_groups(judged, len(changes)), strict=True):
        for axis in AXES:
            jitter = {name: _worst(sweeps, axis, "jitter_deg") for name, sweeps in zip(changes, tests)}
            for name, value in jitter.items():
                case = {"fine_stage": stage, "axis": axis, "change": name}
                results.append(Result("T6", case, {"jitter_deg": value}, None))
            limit = _crossing(
                COGGING_LEVELS_MNM,
                [jitter[f"Cogging {level}"] for level in COGGING_LEVELS_MNM],
                params.jitter_limit_deg,
            )
            case = {"fine_stage": stage, "axis": axis, "change": "Cogging limit"}
            results.append(Result("T6", case, {"cogging_limit_mnm": limit}, None))
    return results


def _changes(params: TurretParams) -> dict[str, TurretParams]:
    def friction(factor: float) -> dict:
        return {
            "bearing_friction_nm": params.bearing_friction_nm * factor,
            "coarse_cable_drag_nm": params.coarse_cable_drag_nm * factor,
        }

    heavy = {"payload_mass_kg": params.heavy_payload_mass_kg}
    changes = {f"Cogging {level}": {"cogging_nm": level / 1000} for level in COGGING_LEVELS_MNM}
    changes |= {f"Fine cable drag {level}": {"fine_cable_drag_nm": level / 1000} for level in FINE_DRAG_LEVELS_MNM}
    changes |= {f"Friction x{factor}": friction(factor) for factor in FRICTION_FACTORS}
    changes[f"Payload {params.heavy_payload_mass_kg * 1000:.0f} g"] = heavy
    changes["Harsh mix"] = {
        "cogging_nm": max(COGGING_LEVELS_MNM) / 1000,
        "fine_cable_drag_nm": max(FINE_DRAG_LEVELS_MNM) / 1000,
        **friction(max(FRICTION_FACTORS)),
        **heavy,
    }
    return {name: params.with_changes(**change) for name, change in changes.items()}


def _crossing(levels, jitters: list[float], limit: float) -> float | None:
    """Level at which jitter first reaches the limit, or None if it never does."""
    for i, jitter in enumerate(jitters):
        if jitter >= limit:
            if i == 0:
                return float(levels[0])
            share = (limit - jitters[i - 1]) / (jitter - jitters[i - 1])
            return levels[i - 1] + share * (levels[i] - levels[i - 1])
    return None


def t7_stage_comparison(params: TurretParams) -> list[Result]:
    """Slow sweeps and darts, with and without the fine stage, cogging and a fast controller."""
    coggings = (0, params.cogging_nm)
    cases = [(cogging, hertz, stage) for cogging in coggings for hertz in BANDWIDTHS_HZ for stage in STAGES]
    combinations = [
        (params.with_changes(cogging_nm=cogging, coarse_bandwidth_hz=hertz), stage)
        for cogging, hertz, stage in cases
    ]
    sweeps = _judge_each(combinations, sweep_jobs, judge_sweeps)
    darts = _judge_each(combinations, dart_jobs, judge_darts)

    results = []
    for (cogging, hertz, stage), swept, darted in zip(cases, sweeps, darts, strict=True):
        case = {"cogging_mnm": round(cogging * 1000, 3), "bandwidth_hz": hertz, "fine_stage": stage}
        measured = {
            "pan_jitter_deg": _worst(swept, "pan", "jitter_deg"),
            "tilt_jitter_deg": _worst(swept, "tilt", "jitter_deg"),
            "pan_error_deg": _worst(darted, "pan", "error_deg"),
            "tilt_error_deg": _worst(darted, "tilt", "error_deg"),
            "cases_passed": f"{sum(r.passed for r in swept + darted)} of {len(swept + darted)}",
        }
        results.append(Result("T7", case, measured, None))
    return results


def _judge_each(combinations: list[tuple], make_jobs: Callable, judge: Callable) -> list[list[Result]]:
    """Runs one test for several sets of parameters, sharing the workers between them."""
    batches = [make_jobs(params, STAGES[stage], ONE_SEED) for params, stage in combinations]
    traces = run_all(job for batch in batches for job in batch)
    return [
        judge(params, STAGES[stage], runs, len(ONE_SEED))
        for (params, stage), runs in zip(combinations, in_groups(traces, len(batches[0])), strict=True)
    ]


def _worst(results: list[Result], axis: str, measure: str) -> float:
    return max(r.measured[measure] for r in results if r.case["axis"] == axis)
