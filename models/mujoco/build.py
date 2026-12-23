"""Turns the parameters into the MuJoCo turret.

Bodies nest as fork > cradle > ring > payload, and every axis passes through
the origin. X points out to the garden, Y left and Z up.
"""

import argparse
import math
from pathlib import Path

import mujoco
import numpy as np

from models.common.params import TurretParams, load_params

PHYSICS_STEP_S = 1e-4

UP = "0 0 1"
LOOK_UP = "0 -1 0"  # so that a positive angle raises the camera

# Colours follow docs/images/turret-layout.svg.
GREY = "0.80 0.84 0.88 1"
SLATE = "0.39 0.45 0.55 1"
BLUE = "0.11 0.31 0.85 1"
PALE_BLUE = "0.75 0.86 1 1"
YELLOW = "0.99 0.90 0.54 1"
DARK = "0.12 0.16 0.23 1"
RED = "0.86 0.15 0.15 1"


def build_xml(params: TurretParams, fine_locked: bool = False) -> str:
    damping = 2 * params.flexure_damping_ratio * math.sqrt(
        params.flexure_stiffness * params.fine_pitch_inertia
    )

    def fine_joint(name: str, axis: str) -> str:
        if fine_locked:
            return ""
        return (
            f'<joint name="{name}" axis="{axis}" range="{_join(params.fine_range_deg)}" '
            f'stiffness="{params.flexure_stiffness:.9g}" damping="{damping:.9g}"/>'
        )

    ring = _join([params.ring_inertia] * 3)
    cradle = _join([params.cradle_inertia] * 3)
    fork = _join([params.fork_inertia] * 3)
    half = [size / 2 for size in params.payload_size_m]

    return f"""<mujoco model="turret">
  <compiler angle="degree"/>
  <option timestep="{PHYSICS_STEP_S}" integrator="implicitfast"/>
  <default>
    <!-- MuJoCo's default stops are far too soft for parts this light. -->
    <joint type="hinge" limited="true" solreflimit="0.001 1"/>
    <!-- Shapes are for looks only: no contact and no mass. -->
    <geom type="box" contype="0" conaffinity="0" mass="0"/>
  </default>
  <worldbody>
    <light pos="0.4 0.3 0.6" dir="-0.6 -0.4 -0.8"/>
    <geom name="wall_mount" pos="0 0 -0.125" size="0.05 0.05 0.005" rgba="{GREY}"/>
    <geom name="pan_motor" type="cylinder" pos="0 0 -0.100" size="0.022 0.020" rgba="{YELLOW}"/>
    <body name="fork">
      <joint name="pan" axis="{UP}" range="{_join(params.pan_range_deg)}"/>
      <inertial pos="0 0 -0.05" mass="{params.fork_mass_kg:.9g}" diaginertia="{fork}"/>
      <geom pos="0 0 -0.0765" size="0.012 0.068 0.0035" rgba="{GREY}"/>
      <geom pos="0 0.0645 -0.032" size="0.012 0.0035 0.044" rgba="{GREY}"/>
      <geom pos="0 -0.0645 -0.032" size="0.012 0.0035 0.044" rgba="{GREY}"/>
      <geom name="tilt_motor" type="cylinder" pos="0 0.078 0" euler="90 0 0" size="0.018 0.010" rgba="{YELLOW}"/>
      <body name="cradle">
        <joint name="tilt" axis="{LOOK_UP}" range="{_join(params.tilt_range_deg)}"/>
        <inertial pos="{_join(params.cradle_offset_m)}" mass="{params.cradle_mass_kg:.9g}" diaginertia="{cradle}"/>
        {_frame(0.048, 0.003, BLUE)}
        <geom type="cylinder" pos="0 0.055 0" euler="90 0 0" size="0.004 0.006" rgba="{GREY}"/>
        <geom type="cylinder" pos="0 -0.055 0" euler="90 0 0" size="0.004 0.006" rgba="{GREY}"/>
        <body name="ring">
          {fine_joint("fine_yaw", UP)}
          <inertial pos="0 0 0" mass="{params.ring_mass_kg:.9g}" diaginertia="{ring}"/>
          {_frame(0.036, 0.002, SLATE)}
          <body name="payload">
            {fine_joint("fine_pitch", LOOK_UP)}
            <inertial pos="{_join(params.payload_offset_m)}" mass="{params.payload_mass_kg:.9g}" diaginertia="{_join(params.payload_inertia)}"/>
            <geom name="payload" size="{_join(half)}" rgba="{PALE_BLUE}"/>
            <geom name="lens" type="cylinder" pos="{half[0] + 0.008:.9g} 0.006 0" euler="0 90 0" size="0.013 0.008" rgba="{DARK}"/>
            <geom name="pointer" type="cylinder" pos="{half[0] + 0.004:.9g} -0.016 0" euler="0 90 0" size="0.004 0.004" rgba="{RED}"/>
          </body>
        </body>
      </body>
    </body>
  </worldbody>
</mujoco>
"""


def build_model(params: TurretParams, fine_locked: bool = False) -> mujoco.MjModel:
    return mujoco.MjModel.from_xml_string(build_xml(params, fine_locked))


def camera_rotation(model: mujoco.MjModel, data: mujoco.MjData) -> np.ndarray:
    """Camera to world. The first column is the direction the camera looks."""
    return data.body("payload").xmat.reshape(3, 3).copy()


def _join(numbers) -> str:
    return " ".join(f"{x:.9g}" for x in numbers)


def _frame(half: float, bar: float, colour: str) -> str:
    """A square frame of four bars around the X axis."""
    side = half - bar
    bars = [(0, side, bar, half), (0, -side, bar, half), (side, 0, half, bar), (-side, 0, half, bar)]
    return "\n".join(
        f'<geom pos="0 {y:.9g} {z:.9g}" size="0.004 {hy:.9g} {hz:.9g}" rgba="{colour}"/>'
        for z, y, hy, hz in bars
    )


def main() -> None:
    parser = argparse.ArgumentParser(description="Write the turret as a file for MuJoCo's viewer.")
    parser.add_argument("--out", type=Path, default=Path("turret.xml"))
    out = parser.parse_args().out
    out.write_text(build_xml(load_params()))
    print(f"Wrote {out}. View it with: python -m mujoco.viewer --mjcf={out}")


if __name__ == "__main__":
    main()
