"""Runs one commanded motion on the simulated turret and records the result."""

import math
from dataclasses import dataclass

import mujoco
import numpy as np

from control.motions import Motion
from control.pid import Pid
from evaluation.metrics import jitter_deg, pointing_error
from models.common.params import TurretParams
from models.mujoco.build import PHYSICS_STEP_S, build_model, camera_rotation
from simulation.effects import Drag, Encoder, FineSensor, cogging

STEPS_PER_CONTROL = 4
STEPS_PER_SAMPLE = 10
CONTROL_STEP_S = STEPS_PER_CONTROL * PHYSICS_STEP_S
ON_STOP_WITHIN_DEG = 1e-3

_BLOWN_UP = (
    mujoco.mjtWarning.mjWARN_BADQPOS,
    mujoco.mjtWarning.mjWARN_BADQVEL,
    mujoco.mjtWarning.mjWARN_BADQACC,
)


class SimulationUnstable(RuntimeError):
    """The physics blew up, so the results would be meaningless."""


@dataclass(frozen=True)
class Trace:
    """One sample per millisecond. Joint columns are pan, tilt, fine yaw, fine pitch."""

    time_s: np.ndarray
    sideways_deg: np.ndarray
    up_deg: np.ndarray
    roll_deg: np.ndarray
    joint_deg: np.ndarray
    joint_rate_dps: np.ndarray
    torque_nm: np.ndarray
    fine_on_stop: bool = False

    def jitter_deg(self) -> float:
        return jitter_deg(self.time_s, self.sideways_deg, self.up_deg)

    def max_error_deg(self) -> float:
        return float(np.hypot(self.sideways_deg, self.up_deg).max())

    def fine_travel_deg(self) -> float:
        """Furthest either fine axis moved from its centre. Zero when locked."""
        return float(np.abs(self.joint_deg[:, 2:]).max(initial=0.0))


def run(
    params: TurretParams,
    motion: Motion,
    duration_s: float,
    fine_locked: bool = True,
    seed: int = 1,
) -> Trace:
    _check_travel(params, motion, duration_s)
    model = build_model(params, fine_locked)
    data = mujoco.MjData(model)
    joints = model.nv

    start = motion(0.0)
    data.qpos[:2] = start.pan, start.tilt
    data.qvel[:2] = start.pan_rate, start.tilt_rate

    # Each sensor has its own noise, so locked and active runs share the main sensors' noise.
    noise = np.random.default_rng(seed).spawn(4)
    encoders = [Encoder(params, rng) for rng in noise[:2]]
    fine_sensors = [FineSensor(params, rng) for rng in noise[2:]]
    controllers = [
        _coarse_controller(params, params.pan_inertia, start.pan_rate),
        _coarse_controller(params, params.tilt_inertia, start.tilt_rate),
    ]
    fine_controllers = [
        _fine_controller(params, params.fine_yaw_inertia),
        _fine_controller(params, params.fine_pitch_inertia),
    ]
    breakaway = math.radians(params.friction_breakaway_deg)
    coarse_drag = params.bearing_friction_nm + params.coarse_cable_drag_nm
    drags = [Drag(coarse_drag, breakaway) for _ in range(2)]
    drags += [Drag(params.fine_cable_drag_nm, breakaway) for _ in range(joints - 2)]

    torque = np.zeros(joints)
    samples = []
    for step in range(round(duration_s / PHYSICS_STEP_S)):
        if step % STEPS_PER_CONTROL == 0:
            command = motion(step * PHYSICS_STEP_S)
            pan, tilt = (encoder.read(angle) for encoder, angle in zip(encoders, data.qpos))
            torque[0] = controllers[0].step(command.pan, command.pan_rate, pan)
            torque[1] = controllers[1].step(command.tilt, command.tilt_rate, tilt)
            if not fine_locked:
                yaw, pitch = (s.read(angle) for s, angle in zip(fine_sensors, data.qpos[2:]))
                # What the main motors miss. Pan counts for less as the camera looks up.
                yaw_error = (command.pan - pan) * math.cos(tilt) - yaw
                pitch_error = (command.tilt - tilt) - pitch
                torque[2] = fine_controllers[0].step(0.0, 0.0, -yaw_error)
                torque[3] = fine_controllers[1].step(0.0, 0.0, -pitch_error)

        for i in range(joints):
            data.qfrc_applied[i] = torque[i] + drags[i].step(data.qvel[i], PHYSICS_STEP_S)
        for i in range(2):
            data.qfrc_applied[i] += cogging(data.qpos[i], params)
        mujoco.mj_step(model, data)

        if (step + 1) % STEPS_PER_SAMPLE == 0:
            time_s = (step + 1) * PHYSICS_STEP_S
            if any(data.warning[w].number for w in _BLOWN_UP):
                raise SimulationUnstable(f"the simulation blew up before {time_s:.3f} s")
            mujoco.mj_kinematics(model, data)  # the camera direction otherwise lags one step
            error = pointing_error(camera_rotation(model, data), motion(time_s))
            samples.append([time_s, *error, *np.degrees(data.qpos), *np.degrees(data.qvel), *torque])

    table = np.array(samples)
    time_s, sideways, up, roll = table[:, :4].T
    angles, rates, torques = np.split(table[:, 4:], 3, axis=1)
    low, high = params.fine_range_deg
    fine = angles[:, 2:]
    on_stop = (fine <= low + ON_STOP_WITHIN_DEG) | (fine >= high - ON_STOP_WITHIN_DEG)
    return Trace(time_s, sideways, up, roll, angles, rates, torques, bool(on_stop.any()))


def _coarse_controller(params: TurretParams, inertia: float, rate: float) -> Pid:
    return Pid(
        inertia,
        params.coarse_bandwidth_hz,
        params.coarse_torque_limit_nm,
        params.velocity_filter_hz,
        CONTROL_STEP_S,
        rate,
    )


def _fine_controller(params: TurretParams, inertia: float) -> Pid:
    return Pid(
        inertia,
        params.fine_bandwidth_hz,
        params.fine_torque_limit_nm,
        params.velocity_filter_hz,
        CONTROL_STEP_S,
    )


def _check_travel(params: TurretParams, motion: Motion, duration_s: float) -> None:
    commands = [motion(t) for t in np.linspace(0, duration_s, round(duration_s * 1000) + 1)]
    for axis, (low, high) in (("pan", params.pan_range_deg), ("tilt", params.tilt_range_deg)):
        angles = [math.degrees(getattr(c, axis)) for c in commands]
        if min(angles) < low or max(angles) > high:
            raise ValueError(
                f"{axis} motion runs from {min(angles):.1f} to {max(angles):.1f} degrees, "
                f"but its travel is {low} to {high}"
            )
