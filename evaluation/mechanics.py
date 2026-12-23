"""Tests T1 to T4 from docs/turret-mechanism-design.md, which are judged against limits."""

import math
from collections.abc import Iterable
from concurrent.futures import ProcessPoolExecutor
from dataclasses import dataclass
from functools import partial

import mujoco

from control.motions import dart, sweep
from models.common.params import TurretParams
from models.mujoco.build import build_model
from simulation.effects import Drag, cogging
from simulation.run import Shake, Trace, run

AXES = ("pan", "tilt")
SEEDS = (1, 2, 3, 4, 5)

SWEEP_SPEEDS_DPS = (5, 10, 20)
SWEEPS = [(axis, speed) for axis in AXES for speed in SWEEP_SPEEDS_DPS]
SWEEP_S = 3.0

SETTLED_S = 1.0

DART_START_S = 0.3
DART_AFTER_S = 0.35  # long enough to see an overshoot
DART_STOP_SHORT_DEG = 1.0  # of the end of the axis's travel
# Encoder error is zero at 0 degrees and largest at 45, so a dart from one angle proves little.
DART_STARTS_DEG = {"pan": (-45, 0, 45), "tilt": (-25, 0, 30)}

IMBALANCE_TILTS_DEG = (-20, 0, 55)
IMBALANCE_OFFSETS_MM = (0, 0.2, 0.5, 1.0)
IMBALANCE_PAN_DPS = 10

PUSH_STEP_S = 5e-4
PUSH_RATE_NM_S = 0.02e-3
PUSH_RATE_WITH_COGGING_NM_S = 0.1e-3
MOVED_RAD = math.radians(0.5)


@dataclass(frozen=True)
class Result:
    """One tested case. A `passed` of None means the case is only recorded."""

    test: str
    case: dict
    measured: dict
    passed: bool | None


@dataclass(frozen=True)
class Job:
    """One simulation run, described so it can be sent to another process."""

    params: TurretParams
    motion: partial
    duration_s: float
    fine_locked: bool
    seed: int = 1
    shake: Shake | None = None


def t1_starting_friction(params: TurretParams) -> list[Result]:
    params = off_balance(params)
    smooth = params.with_changes(cogging_nm=0)
    pushes = [(smooth, axis, PUSH_RATE_NM_S) for axis in AXES]
    pushes += [(params, axis, PUSH_RATE_WITH_COGGING_NM_S) for axis in AXES]
    with ProcessPoolExecutor() as pool:
        found = list(pool.map(_starting_torque, *zip(*pushes)))

    results = []
    for axis, (friction, gravity), (with_cogging, _) in zip(AXES, found[:2], found[2:]):
        measured = {
            "friction_mnm": milli(friction),
            "gravity_mnm": milli(gravity),
            "with_cogging_mnm": milli(with_cogging),
        }
        passed = friction is not None and friction <= params.friction_limit_nm
        results.append(Result("T1", {"axis": axis}, measured, passed))
    return results


def t2_slow_sweeps(params: TurretParams, fine_locked: bool, seeds=SEEDS) -> list[Result]:
    return judge_sweeps(params, fine_locked, run_all(sweep_jobs(params, fine_locked, seeds)), len(seeds))


def sweep_jobs(params: TurretParams, fine_locked: bool, seeds) -> list[Job]:
    params = off_balance(params)
    return [
        Job(params, partial(sweep, axis, speed, start_deg=-speed * SWEEP_S / 2), SWEEP_S, fine_locked, seed)
        for axis, speed in SWEEPS
        for seed in seeds
    ]


def judge_sweeps(params: TurretParams, fine_locked: bool, traces: list[Trace], seeds: int) -> list[Result]:
    results = []
    for (axis, speed), runs in zip(SWEEPS, in_groups(traces, seeds), strict=True):
        measured = {
            "jitter_deg": max(t.jitter_deg() for t in runs),
            "error_deg": max(t.max_error_deg(SETTLED_S) for t in runs),
            "roll_deg": max(float(abs(t.roll_deg).max()) for t in runs),
            "motor_ripple_mnm": max(_ripple(t, AXES.index(axis)) for t in runs),
            **_fine_travel(runs, fine_locked),
        }
        passed = _is_smooth(params, measured, runs)
        results.append(Result("T2", {"axis": axis, "speed_dps": speed}, measured, passed))
    return results


def _is_smooth(params: TurretParams, measured: dict, runs: list[Trace]) -> bool:
    """Low jitter alone is not enough: a stuck axis falls behind in a perfectly straight line."""
    return (
        measured["jitter_deg"] < params.jitter_limit_deg
        and measured["error_deg"] < params.sweep_error_limit_deg
        and not any(t.fine_on_stop for t in runs)
    )


def _ripple(trace: Trace, axis: int) -> float:
    """How busy the motor is around its average torque. Felt and heard as buzzing."""
    return milli(trace.torque_nm[trace.time_s > SETTLED_S, axis].std())


def t3_darts(params: TurretParams, fine_locked: bool, seeds=SEEDS) -> list[Result]:
    return judge_darts(params, fine_locked, run_all(dart_jobs(params, fine_locked, seeds)))


def dart_jobs(params: TurretParams, fine_locked: bool, seeds, starts_deg=DART_STARTS_DEG) -> list[Job]:
    """Every dart from every start angle. The lists of start angles must be equally long."""
    params = off_balance(params)
    return [
        Job(
            params.with_changes(payload_mass_kg=mass),
            partial(dart, axis, accel, speed, start_deg=start, start_s=DART_START_S),
            DART_START_S + speed / accel + _time_at_speed(params, axis, accel, speed, start),
            fine_locked,
            seed,
        )
        for axis, accel, speed, mass in _dart_cases(params)
        for start in starts_deg[axis]
        for seed in seeds
    ]


def _time_at_speed(params: TurretParams, axis: str, accel: float, speed: float, start: float) -> float:
    end = params.pan_range_deg[1] if axis == "pan" else params.tilt_range_deg[1]
    room = end - DART_STOP_SHORT_DEG - start - speed**2 / (2 * accel)
    return min(DART_AFTER_S, max(0.0, room / speed))


def judge_darts(params: TurretParams, fine_locked: bool, traces: list[Trace]) -> list[Result]:
    cases = _dart_cases(params)
    results = []
    for (axis, accel, speed, mass), runs in zip(cases, in_groups(traces, len(traces) // len(cases)), strict=True):
        column = AXES.index(axis)
        worst = max(runs, key=lambda t: t.max_error_deg())
        error = worst.max_error_deg()
        top_speed = min(float(t.joint_rate_dps[:, column].max()) for t in runs)
        measured = {
            "error_deg": error,
            "worst_start_deg": round(float(worst.joint_deg[0, column])),
            "top_speed_dps": top_speed,
            "motor_torque_mnm": max(milli(abs(t.torque_nm[:, column]).max()) for t in runs),
            **_fine_travel(runs, fine_locked),
        }
        passed = (
            error < params.dart_error_limit_deg
            and top_speed >= 0.99 * speed
            and not any(t.fine_on_stop for t in runs)
        )
        case = {"axis": axis, "accel_dps2": accel, "speed_dps": speed, "payload_g": round(mass * 1000)}
        results.append(Result("T3", case, measured, passed))
    return results


def _dart_cases(params: TurretParams) -> list[tuple]:
    """Axis, acceleration in deg/s2, top speed in deg/s, and payload in kg."""
    pan, tilt = params.pan_speed_dps, params.tilt_speed_dps
    darts = {
        "pan": ((286, 57), (600, 120), (2000, 120), (600, pan)),
        "tilt": ((286, 57), (600, tilt), (2000, tilt)),
    }
    masses = (params.payload_mass_kg, params.heavy_payload_mass_kg)
    return [(axis, *move, mass) for axis in AXES for move in darts[axis] for mass in masses]


def t4_imbalance(params: TurretParams, fine_locked: bool) -> list[Result]:
    """Offsets beyond the balance limit are only recorded, to show what they cost."""
    drawn_offset = params.payload_offset_m
    params = off_balance(params)
    cases = [(tilt, offset) for tilt in IMBALANCE_TILTS_DEG for offset in IMBALANCE_OFFSETS_MM]
    start = -IMBALANCE_PAN_DPS * SWEEP_S / 2
    traces = run_all(
        Job(
            params.with_changes(payload_offset_m=_moved(drawn_offset, offset / 1000)),
            partial(sweep, "pan", IMBALANCE_PAN_DPS, start_deg=start, other_deg=tilt),
            SWEEP_S,
            fine_locked,
            seed,
        )
        for tilt, offset in cases
        for seed in SEEDS
    )
    results = []
    for (tilt, offset), runs in zip(cases, in_groups(traces, len(SEEDS)), strict=True):
        measured = {
            "jitter_deg": max(t.jitter_deg() for t in runs),
            "error_deg": max(t.max_error_deg(SETTLED_S) for t in runs),
            **_fine_travel(runs, fine_locked),
        }
        if not fine_locked:
            # The average over the run, so sensor noise does not hide the steady effort.
            measured["coil_torque_mnm"] = max(milli(abs(t.torque_nm[1000:, 3].mean())) for t in runs)
        passed = _is_smooth(params, measured, runs)
        within_limit = offset / 1000 <= params.payload_balance_m
        case = {"axis": "pan", "tilt_deg": tilt, "payload_offset_mm": offset}
        results.append(Result("T4", case, measured, passed if within_limit else None))
    return results


def _fine_travel(traces: list[Trace], fine_locked: bool) -> dict:
    return {} if fine_locked else {"fine_travel_deg": max(t.fine_travel_deg() for t in traces)}


def off_balance(params: TurretParams) -> TurretParams:
    """The turret as drawn, plus the worst balance error the design allows."""
    return params.with_changes(
        payload_offset_m=_moved(params.payload_offset_m, params.payload_balance_m),
        cradle_offset_m=_moved(params.cradle_offset_m, params.cradle_balance_m),
    )


def _moved(offset: tuple[float, float, float], by: float) -> tuple[float, float, float]:
    """Moves a balance point further from the axes, along the view."""
    x, y, z = offset
    return (x - by if x < 0 else x + by), y, z


def run_all(jobs: Iterable[Job]) -> list[Trace]:
    """Runs every job, several at a time, and returns the results in the same order."""
    with ProcessPoolExecutor() as pool:
        return list(pool.map(_run_job, jobs))


def in_groups(items: list, size: int) -> list[list]:
    return [items[i : i + size] for i in range(0, len(items), size)]


def _run_job(job: Job) -> Trace:
    return run(job.params, job.motion(), job.duration_s, job.fine_locked, job.seed, job.shake)


def _starting_torque(params: TurretParams, axis: str, push_rate: float) -> tuple[float | None, float | None]:
    """Friction and gravity torque, from pushing gently both ways until the axis moves.

    Both are None if the motor is too weak to move it.
    """
    forwards, backwards = (_push(params, axis, sign * push_rate) for sign in (1, -1))
    if forwards is None or backwards is None:
        return None, None
    return (forwards - backwards) / 2, (forwards + backwards) / 2


def _push(params: TurretParams, axis: str, push_rate: float) -> float | None:
    model = build_model(params, fine_locked=True)
    model.opt.timestep = PUSH_STEP_S
    data = mujoco.MjData(model)
    mujoco.mj_forward(model, data)
    joint = data.joint(axis)
    drag = Drag(
        params.bearing_friction_nm + params.coarse_cable_drag_nm,
        math.radians(params.friction_breakaway_deg),
    )
    torque = float(joint.qfrc_bias[0])  # start by balancing gravity, or tilt would fall by itself
    while abs(joint.qpos[0]) < MOVED_RAD:
        torque += push_rate * PUSH_STEP_S
        if abs(torque) > params.coarse_torque_limit_nm:
            return None
        joint.qfrc_applied[0] = (
            torque + drag.step(joint.qvel[0], PUSH_STEP_S) + cogging(joint.qpos[0], params)
        )
        mujoco.mj_step(model, data)
    return torque


def milli(value: float | None) -> float | None:
    return None if value is None else float(value) * 1000
