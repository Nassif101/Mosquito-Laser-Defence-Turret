"""A one-axis turret solved without MuJoCo, to check that MuJoCo agrees."""

import math

import numpy as np
from scipy.integrate import solve_ivp

from models.common.params import TurretParams
from simulation.effects import STICKS_BELOW


def coast(params: TurretParams, torque_nm: float, duration_s: float) -> float:
    """Pan angle in radians after a steady torque pushes the turret from rest.

    The friction and cogging equations are written out again on purpose, so a
    mistake in simulation/effects.py shows up as a disagreement. This one only
    handles an axis that keeps turning forwards.
    """
    friction = params.bearing_friction_nm + params.coarse_cable_drag_nm
    breakaway = math.radians(params.friction_breakaway_deg)

    def change(_, state):
        angle, rate, built_up = state
        cogging = params.cogging_nm * math.sin(params.cogging_cycles * angle)
        acceleration = (torque_nm - friction * built_up - cogging) / params.pan_inertia
        slipping = np.clip((built_up - STICKS_BELOW) / (1 - STICKS_BELOW), 0, 1)
        slip = built_up * (1 - math.cos(math.pi * slipping)) / 2
        return rate, acceleration, rate * (1 - slip) / breakaway

    result = solve_ivp(change, (0, duration_s), (0, 0, 0), method="LSODA", rtol=1e-9, atol=1e-12)
    return result.y[0, -1]
