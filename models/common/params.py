"""Loads and checks the turret's physical values."""

from dataclasses import asdict, dataclass, fields
from pathlib import Path

import yaml

DEFAULT_PATH = Path(__file__).with_name("turret.yaml")

_VECTORS = {"payload_size_m", "payload_offset_m", "cradle_offset_m"}
_RANGES = {"pan_range_deg", "tilt_range_deg", "fine_range_deg"}
_ZERO_ALLOWED = {
    "control_delay_s",
    "flexure_damping_ratio",
    "cogging_nm",
    "bearing_friction_nm",
    "coarse_cable_drag_nm",
    "fine_cable_drag_nm",
    "encoder_noise_deg",
    "encoder_error_deg",
    "fine_sensor_noise_deg",
}


_UNITS_BY_ENDING = {
    "_noise_deg": "deg rms",
    "_deg": "deg",
    "_dps": "deg/s",
    "_hz": "Hz",
    "_kg": "kg",
    "_nm": "N m",
    "_m": "m",
    "_s": "s",
    "_inertia": "kg m^2",
    "_stiffness": "N m/rad",
    "_ratio": "fraction of critical",
    "_cycles": "cycles per turn",
    "_bits": "bits per turn",
}


class ParameterError(ValueError):
    """A turret parameter is missing, unknown or physically impossible."""


@dataclass(frozen=True)
class TurretParams:
    """Units are in the names. Inertias are in kg m^2, stiffness in N m/rad."""

    payload_mass_kg: float
    payload_size_m: tuple[float, float, float]
    payload_offset_m: tuple[float, float, float]
    ring_mass_kg: float
    ring_inertia: float
    cradle_mass_kg: float
    cradle_inertia: float
    cradle_offset_m: tuple[float, float, float]
    fork_mass_kg: float
    fork_inertia: float
    pan_range_deg: tuple[float, float]
    tilt_range_deg: tuple[float, float]
    fine_range_deg: tuple[float, float]
    pan_speed_dps: float
    tilt_speed_dps: float
    flexure_stiffness: float
    flexure_damping_ratio: float
    coarse_torque_limit_nm: float
    fine_torque_limit_nm: float
    coarse_bandwidth_hz: float
    fine_bandwidth_hz: float
    velocity_filter_hz: float
    control_delay_s: float
    cogging_nm: float
    cogging_cycles: float
    bearing_friction_nm: float
    coarse_cable_drag_nm: float
    fine_cable_drag_nm: float
    friction_breakaway_deg: float
    encoder_bits: int
    encoder_noise_deg: float
    encoder_error_deg: float
    encoder_error_cycles: float
    fine_sensor_noise_deg: float
    jitter_limit_deg: float
    friction_limit_nm: float
    dart_error_limit_deg: float
    sweep_error_limit_deg: float
    heavy_payload_mass_kg: float
    payload_balance_m: float
    cradle_balance_m: float

    @property
    def payload_inertia(self) -> tuple[float, float, float]:
        """Uniform box, about its roll, pitch and yaw axes."""
        x, y, z = self.payload_size_m
        k = self.payload_mass_kg / 12
        return k * (y * y + z * z), k * (x * x + z * z), k * (x * x + y * y)

    @property
    def fine_pitch_inertia(self) -> float:
        return self.payload_inertia[1]

    @property
    def fine_yaw_inertia(self) -> float:
        return self.payload_inertia[2] + self.ring_inertia

    @property
    def tilt_inertia(self) -> float:
        return self.payload_inertia[1] + self.ring_inertia + self.cradle_inertia

    @property
    def pan_inertia(self) -> float:
        """At zero tilt."""
        return (
            self.payload_inertia[2]
            + self.ring_inertia
            + self.cradle_inertia
            + self.fork_inertia
        )

    def with_changes(self, **changes) -> "TurretParams":
        return _checked({**asdict(self), **changes})


def load_params(path: Path = DEFAULT_PATH) -> TurretParams:
    values = {}
    for name, entry in (yaml.load(Path(path).read_text(), _NoRepeats) or {}).items():
        if not isinstance(entry, dict) or "value" not in entry:
            raise ParameterError(f"{name}: needs a value, a unit and a basis")
        values[name] = _to_number(entry["value"])
        expected = unit_of(name)
        if expected and entry.get("unit") != expected:
            raise ParameterError(f"{name}: must be in {expected}, got the unit {entry.get('unit')!r}")
    return _checked(values)


def unit_of(name: str) -> str | None:
    """The unit a parameter must be given in, or None if the name is unknown."""
    return next((unit for ending, unit in _UNITS_BY_ENDING.items() if name.endswith(ending)), None)


class _NoRepeats(yaml.SafeLoader):
    """YAML keeps the last of two entries with the same name, without a word."""

    def construct_mapping(self, node, deep=False):
        names = [self.construct_object(key) for key, _ in node.value]
        if repeated := [name for name in names if names.count(name) > 1]:
            raise ParameterError(f"{repeated[0]}: given twice")
        return super().construct_mapping(node, deep)


def _checked(values: dict) -> TurretParams:
    known = [f.name for f in fields(TurretParams)]
    # Missing entries first: a misspelled one then reports the name that was meant.
    problems = [f"{n}: missing" for n in known if n not in values]
    problems += [f"{n}: not a known parameter" for n in values if n not in known]
    problems += [
        f"{n}: {reason}"
        for n in known
        if n in values and (reason := _problem(n, values[n]))
    ]
    if problems:
        raise ParameterError("; ".join(problems))
    return TurretParams(
        **{n: tuple(v) if n in _VECTORS | _RANGES else v for n, v in values.items()}
    )


def _problem(name: str, value) -> str | None:
    length = 3 if name in _VECTORS else 2 if name in _RANGES else None
    if length:
        if not isinstance(value, (list, tuple)) or len(value) != length:
            return f"needs {length} numbers, got {value!r}"
    numbers = value if length else [value]
    if not all(_is_number(x) for x in numbers):
        return f"needs a number, got {value!r}"
    if name in _RANGES:
        return None if value[0] < value[1] else f"must run from low to high, got {value!r}"
    if name.endswith("_offset_m"):
        return None
    if name in _ZERO_ALLOWED:
        return None if min(numbers) >= 0 else f"cannot be negative, got {value!r}"
    return None if min(numbers) > 0 else f"must be above zero, got {value!r}"


def _to_number(value):
    """YAML reads 5e-3 as text, so convert text that is really a number."""
    if isinstance(value, list):
        return [_to_number(x) for x in value]
    if isinstance(value, str):
        try:
            return float(value)
        except ValueError:
            return value
    return value


def _is_number(x) -> bool:
    return isinstance(x, (int, float)) and not isinstance(x, bool) and abs(x) < float("inf")
