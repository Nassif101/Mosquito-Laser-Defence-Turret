"""Runs one commanded motion on the simulated turret and records the result."""

import math
from collections import deque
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


@dataclass(frozen=True)
class Shake:
    """Steady shaking of whatever the turret is mounted on.

    "sideways" slides the mount left and right, with the amplitude in m/s2.
    "yaw" and "pitch" rock it about the pan and tilt axes, with the amplitude in degrees.
    """

    kind: str
    amplitude: float
    frequency_hz: float

    def __post_init__(self):
        if self.kind not in ("sideways", "yaw", "pitch"):
            raise ValueError(f"unknown shake {self.kind!r}; choose sideways, yaw or pitch")

    def wave(self, time_s: float) -> float:
        return self.amplitude * math.sin(2 * math.pi * self.frequency_hz * time_s)

    def mount_rotation(self, time_s: float) -> np.ndarray:
        """Turns directions seen from the mount into directions seen from the garden."""
        if self.kind == "sideways":
            return np.eye(3)
        angle = math.radians(self.wave(time_s))
        c, s = math.cos(angle), math.sin(angle)
        if self.kind == "yaw":
            return np.array([[c, -s, 0], [s, c, 0], [0, 0, 1]])
        return np.array([[c, 0, -s], [0, 1, 0], [s, 0, c]])

    def angular_acceleration(self, time_s: float) -> float:
        """Of the mount, in rad/s2. Only for rocking."""
        return -math.radians(self.wave(time_s)) * (2 * math.pi * self.frequency_hz) ** 2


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

    def max_error_deg(self, after_s: float = 0.0) -> float:
        return float(np.hypot(self.sideways_deg, self.up_deg)[self.time_s > after_s].max())

    def fine_travel_deg(self) -> float:
        """Furthest either fine axis moved from its centre. Zero when locked."""
        return float(np.abs(self.joint_deg[:, 2:]).max(initial=0.0))


def run(
    params: TurretParams,
    motion: Motion,
    duration_s: float,
    fine_locked: bool = True,
    seed: int = 1,
    shake: Shake | None = None,
) -> Trace:
    _check_travel(params, motion, duration_s)
    if shake and shake.kind == "pitch":
        _check_facing_forwards(motion, duration_s)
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

    push = np.zeros(joints)
    rocking_axis = np.zeros(joints)
    if shake:
        rocking_axis[1 if shake.kind == "pitch" else 0] = 1
        mujoco.mj_forward(model, data)

    delay_steps = round(params.control_delay_s / PHYSICS_STEP_S)
    on_the_way = deque()  # (step it arrives, torques), for controllers with a delay
    torque = np.zeros(joints)
    samples = []
    for step in range(round(duration_s / PHYSICS_STEP_S)):
        if step % STEPS_PER_CONTROL == 0:
            command = motion(step * PHYSICS_STEP_S)
            pan, tilt = (encoder.read(angle) for encoder, angle in zip(encoders, data.qpos))
            wanted = np.zeros(joints)
            wanted[0] = controllers[0].step(command.pan, command.pan_rate, pan)
            wanted[1] = controllers[1].step(command.tilt, command.tilt_rate, tilt)
            if not fine_locked:
                yaw, pitch = (s.read(angle) for s, angle in zip(fine_sensors, data.qpos[2:]))
                # What the main motors miss. Pan counts for less as the camera looks up.
                yaw_error = (command.pan - pan) * math.cos(tilt) - yaw
                pitch_error = (command.tilt - tilt) - pitch
                wanted[2] = fine_controllers[0].step(0.0, 0.0, -yaw_error)
                wanted[3] = fine_controllers[1].step(0.0, 0.0, -pitch_error)
            on_the_way.append((step + delay_steps, wanted))
        while on_the_way and on_the_way[0][0] <= step:
            torque = on_the_way.popleft()[1]

        for i in range(joints):
            data.qfrc_applied[i] = torque[i] + drags[i].step(data.qvel[i], PHYSICS_STEP_S)
        for i in range(2):
            data.qfrc_applied[i] += cogging(data.qpos[i], params)
        if shake:
            # The simulation rides along with the mount, so the shaking appears as a push.
            now = step * PHYSICS_STEP_S
            if shake.kind == "sideways":
                model.opt.gravity[1] = -shake.wave(now)
            else:
                mujoco.mj_mulM(model, data, push, rocking_axis)
                data.qfrc_applied -= push * shake.angular_acceleration(now)
        mujoco.mj_step(model, data)

        if (step + 1) % STEPS_PER_SAMPLE == 0:
            time_s = (step + 1) * PHYSICS_STEP_S
            if any(data.warning[w].number for w in _BLOWN_UP):
                raise SimulationUnstable(f"the simulation blew up before {time_s:.3f} s")
            mujoco.mj_kinematics(model, data)  # the camera direction otherwise lags one step
            camera = camera_rotation(model, data)
            if shake:
                camera = shake.mount_rotation(time_s) @ camera
            error = pointing_error(camera, motion(time_s))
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


def _check_facing_forwards(motion: Motion, duration_s: float) -> None:
    """Pitch rocking is only modelled where the tilt axis lines up with the mount's."""
    if any(motion(t).pan != 0 for t in np.linspace(0, duration_s, 100)):
        raise ValueError("pitch rocking needs the pan command to stay at zero")
