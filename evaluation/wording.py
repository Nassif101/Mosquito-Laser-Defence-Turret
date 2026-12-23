"""Names, units and rounding shared by the result tables and charts."""

COLUMNS = {
    "axis": "Axis",
    "speed_dps": "Speed (°/s)",
    "accel_dps2": "Acceleration (°/s²)",
    "payload_g": "Payload (g)",
    "tilt_deg": "Tilt (°)",
    "payload_offset_mm": "Off balance (mm)",
    "shake": "Shaking",
    "frequency_hz": "Frequency (Hz)",
    "fine_stage": "Fine stage",
    "change": "Change",
    "cogging_mnm": "Cogging (mN·m)",
    "bandwidth_hz": "Main controller (Hz)",
    "friction_mnm": "Friction (mN·m)",
    "gravity_mnm": "Gravity load (mN·m)",
    "with_cogging_mnm": "To start with cogging (mN·m)",
    "jitter_deg": "Jitter (°)",
    "roll_deg": "Image rotation (°)",
    "error_deg": "Largest error (°)",
    "worst_start_deg": "Worst start (°)",
    "top_speed_dps": "Top speed (°/s)",
    "motor_torque_mnm": "Motor torque (mN·m)",
    "motor_ripple_mnm": "Motor torque ripple (mN·m)",
    "fine_travel_deg": "Fine travel used (°)",
    "coil_torque_mnm": "Steady coil torque (mN·m)",
    "deg_per_ms2": "Camera motion (° per m/s²)",
    "camera_per_mount": "Camera ÷ mount motion",
    "cogging_limit_mnm": "Cogging that reaches the jitter limit (mN·m)",
    "pan_jitter_deg": "Pan jitter (°)",
    "tilt_jitter_deg": "Tilt jitter (°)",
    "pan_error_deg": "Pan dart error (°)",
    "tilt_error_deg": "Tilt dart error (°)",
    "cases_passed": "Cases passed",
}

# Enough digits that a near miss never looks equal to its limit.
DECIMALS = {
    "jitter_deg": 4,
    "pan_jitter_deg": 4,
    "tilt_jitter_deg": 4,
    "roll_deg": 4,
    "error_deg": 3,
    "pan_error_deg": 3,
    "tilt_error_deg": 3,
    "friction_mnm": 3,
    "gravity_mnm": 2,
    "fine_travel_deg": 3,
    "coil_torque_mnm": 2,
    "deg_per_ms2": 5,
    "camera_per_mount": 2,
}


def show(key: str, value) -> str:
    if value is None:
        return "none found" if key == "cogging_limit_mnm" else "did not move"
    if isinstance(value, float):
        return f"{value:.{DECIMALS.get(key, 1)}f}"
    return str(value)


def unit(key: str) -> str:
    return " mN·m" if key.endswith("_mnm") else "°"


def label(case: dict) -> str:
    """Such as 'Tilt, 10°/s' or 'Pan, 600°/s² to 240°/s, 400 g'."""
    if "payload_offset_mm" in case:
        return f"Tilted {case['tilt_deg']}°, {case['payload_offset_mm']:g} mm off".replace("-", "−")
    speed = f"{case['speed_dps']}°/s" if "speed_dps" in case else ""
    if "accel_dps2" in case:
        speed = f"{case['accel_dps2']}°/s² to {speed}"
    payload = f"{case['payload_g']} g" if "payload_g" in case else ""
    return ", ".join(part for part in (case["axis"].capitalize(), speed, payload) if part)
