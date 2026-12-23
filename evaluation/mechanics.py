"""The mechanics tests from docs/turret-mechanism-design.md."""

import math
from collections.abc import Iterable
from concurrent.futures import ProcessPoolExecutor
from dataclasses import dataclass
from functools import partial

import mujoco

from control.motions import Motion, dart, sweep
from models.common.params import TurretParams
from models.mujoco.build import build_model
from simulation.effects import Drag, cogging
from simulation.run import Trace, run

AXES = ("pan", "tilt")
SEEDS = (1, 2, 3, 4, 5)

SWEEP_SPEEDS_DPS = (5, 10, 20)
SWEEP_S = 3.0

# (acceleration in deg/s2, top speed in deg/s)
DARTS = {
    "pan": ((286, 57), (600, 120), (2000, 120), (600, 240)),
    "tilt": ((286, 57), (600, 120), (2000, 120)),
}
DART_START_S = 0.3
DART_AFTER_S = 0.15
DART_START_DEG = {"pan": 0.0, "tilt": -20.0}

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
class _Job:
    """One simulation run, described so it can be sent to another process."""

    params: TurretParams
    motion: partial
    duration_s: float
    fine_locked: bool
    seed: int


def t1_starting_friction(params: TurretParams) -> list[Result]:
    params = _off_balance(params)
    smooth = params.with_changes(cogging_nm=0)
    pushes = [(smooth, axis, PUSH_RATE_NM_S) for axis in AXES]
    pushes += [(params, axis, PUSH_RATE_WITH_COGGING_NM_S) for axis in AXES]
    with ProcessPoolExecutor() as pool:
        found = list(pool.map(_starting_torque, *zip(*pushes)))

    results = []
    for axis, (friction, gravity), (with_cogging, _) in zip(AXES, found[:2], found[2:]):
        measured = {
            "friction_mnm": _milli(friction),
            "gravity_mnm": _milli(gravity),
            "with_cogging_mnm": _milli(with_cogging),
        }
        passed = friction is not None and friction <= params.friction_limit_nm
        results.append(Result("T1", {"axis": axis}, measured, passed))
    return results


def t2_slow_sweeps(params: TurretParams, fine_locked: bool) -> list[Result]:
    params = _off_balance(params)
    cases = [(axis, speed) for axis in AXES for speed in SWEEP_SPEEDS_DPS]
    runs = _run_all(
        _Job(params, partial(sweep, axis, speed, start_deg=-speed * SWEEP_S / 2), SWEEP_S, fine_locked, seed)
        for axis, speed in cases
        for seed in SEEDS
    )
    results = []
    for (axis, speed), traces in zip(cases, runs):
        jitter = max(t.jitter_deg() for t in traces)
        measured = {
            "jitter_deg": jitter,
            "roll_deg": max(float(abs(t.roll_deg).max()) for t in traces),
        }
        passed = jitter < params.jitter_limit_deg and not any(t.fine_on_stop for t in traces)
        results.append(Result("T2", {"axis": axis, "speed_dps": speed}, measured, passed))
    return results


def t3_darts(params: TurretParams, fine_locked: bool) -> list[Result]:
    params = _off_balance(params)
    masses = (params.payload_mass_kg, params.heavy_payload_mass_kg)
    cases = [(axis, *move, mass) for axis in AXES for move in DARTS[axis] for mass in masses]
    runs = _run_all(
        _Job(
            params.with_changes(payload_mass_kg=mass),
            partial(dart, axis, accel, speed, start_deg=DART_START_DEG[axis], start_s=DART_START_S),
            DART_START_S + speed / accel + DART_AFTER_S,
            fine_locked,
            seed,
        )
        for axis, accel, speed, mass in cases
        for seed in SEEDS
    )
    results = []
    for (axis, accel, speed, mass), traces in zip(cases, runs):
        case = {"axis": axis, "accel_dps2": accel, "speed_dps": speed, "payload_g": round(mass * 1000)}
        error = max(t.max_error_deg() for t in traces)
        top_speed = min(float(t.joint_rate_dps[:, AXES.index(axis)].max()) for t in traces)
        measured = {
            "error_deg": error,
            "top_speed_dps": top_speed,
            "motor_torque_mnm": max(_milli(abs(t.torque_nm[:, AXES.index(axis)]).max()) for t in traces),
        }
        passed = (
            error < params.dart_error_limit_deg
            and top_speed >= 0.99 * speed
            and not any(t.fine_on_stop for t in traces)
        )
        results.append(Result("T3", case, measured, passed))
    return results


def _off_balance(params: TurretParams) -> TurretParams:
    """The worst balance the design allows."""
    return params.with_changes(
        payload_offset_m=(params.payload_balance_m, 0, 0),
        cradle_offset_m=(params.cradle_balance_m, 0, 0),
    )


def _run_all(jobs: Iterable[_Job]) -> list[list[Trace]]:
    """Runs every job in parallel, and groups the results by case, one per seed."""
    with ProcessPoolExecutor() as pool:
        traces = list(pool.map(_run_job, jobs))
    return [traces[i : i + len(SEEDS)] for i in range(0, len(traces), len(SEEDS))]


def _run_job(job: _Job) -> Trace:
    motion: Motion = job.motion()
    return run(job.params, motion, job.duration_s, fine_locked=job.fine_locked, seed=job.seed)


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


def _milli(value: float | None) -> float | None:
    return None if value is None else float(value) * 1000
