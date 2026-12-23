"""Runs the mechanics tests and writes the results.

    python -m evaluation.report --tests T1,T2,T3 --fine locked --out evaluation/results/main-motors
"""

import argparse
import csv
from dataclasses import asdict
from functools import partial
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import yaml

from evaluation.mechanics import (
    Result,
    t1_starting_friction,
    t2_slow_sweeps,
    t3_darts,
    t4_imbalance,
)
from models.common.params import DEFAULT_PATH, TurretParams, load_params

INK, SECONDARY, GRID, AXIS = "#191919", "#666666", "#e7e7e7", "#c2c2c2"
WITHIN, OVER = "#257de0", "#dc3c3d"

COLUMNS = {
    "axis": "Axis",
    "speed_dps": "Speed (°/s)",
    "accel_dps2": "Acceleration (°/s²)",
    "payload_g": "Payload (g)",
    "tilt_deg": "Tilt (°)",
    "payload_offset_mm": "Off balance (mm)",
    "friction_mnm": "Friction (mN·m)",
    "gravity_mnm": "Gravity load (mN·m)",
    "with_cogging_mnm": "To start with cogging (mN·m)",
    "jitter_deg": "Jitter (°)",
    "roll_deg": "Image rotation (°)",
    "error_deg": "Largest error (°)",
    "top_speed_dps": "Top speed (°/s)",
    "motor_torque_mnm": "Motor torque (mN·m)",
    "fine_travel_deg": "Fine travel used (°)",
    "coil_torque_mnm": "Steady coil torque (mN·m)",
}


# Enough digits that a near miss never looks equal to its limit.
DECIMALS = {
    "jitter_deg": 4,
    "roll_deg": 4,
    "error_deg": 3,
    "friction_mnm": 3,
    "gravity_mnm": 2,
    "fine_travel_deg": 3,
    "coil_torque_mnm": 2,
}


def _tests(params: TurretParams, fine_locked: bool) -> dict:
    """Test name: how to run it, its title, the plotted value and that value's limit."""
    return {
        "T1": (partial(t1_starting_friction, params), "Starting friction", "friction_mnm", params.friction_limit_nm * 1000),
        "T2": (partial(t2_slow_sweeps, params, fine_locked), "Jitter in slow sweeps", "jitter_deg", params.jitter_limit_deg),
        "T3": (partial(t3_darts, params, fine_locked), "Largest error in sudden darts", "error_deg", params.dart_error_limit_deg),
        "T4": (partial(t4_imbalance, params, fine_locked), "Jitter when off balance", "jitter_deg", params.jitter_limit_deg),
    }


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Run the turret's mechanics tests.")
    parser.add_argument("--tests", default="T1,T2,T3,T4", help="comma-separated, such as T1,T2")
    parser.add_argument("--fine", choices=["locked", "active"], default="active", help="state of the fine stage")
    parser.add_argument("--params", type=Path, default=DEFAULT_PATH, help="parameter file to test")
    parser.add_argument("--out", type=Path, required=True, help="folder for the results")
    options = parser.parse_args(argv)

    params = load_params(options.params)
    available = _tests(params, fine_locked=options.fine == "locked")
    names = [name.strip().upper() for name in options.tests.split(",")]
    if unknown := [name for name in names if name not in available]:
        parser.error(f"unknown test {', '.join(unknown)}; choose from {', '.join(available)}")

    options.out.mkdir(parents=True, exist_ok=True)
    results = {}
    for name in names:
        execute, title, measure, limit = available[name]
        results[name] = execute()
        _plot(options.out / f"{name.lower()}.png", results[name], title, measure, limit)
        print(f"{name}: {_score(results[name])}")

    _write_csv(options.out / "results.csv", [r for group in results.values() for r in group])
    _write_summary(options.out / "summary.md", results, available, options.fine)
    values = {name: list(v) if isinstance(v, tuple) else v for name, v in asdict(params).items()}
    snapshot = {name: {"value": value} for name, value in values.items()}
    (options.out / "parameters.yaml").write_text(yaml.safe_dump(snapshot, sort_keys=False))
    print(f"Results are in {options.out}")
    return 0  # a requirement that is not met is a result, not a crash


def _score(results: list[Result]) -> str:
    judged = [r for r in results if r.passed is not None]
    return f"{sum(r.passed for r in judged)} of {len(judged)} passed"


def _write_csv(path: Path, results: list[Result]) -> None:
    rows = [{"test": r.test, **r.case, **r.measured, "passed": r.passed} for r in results]
    columns = list(dict.fromkeys(key for row in rows for key in row if key != "passed"))
    with open(path, "w", newline="") as file:
        writer = csv.DictWriter(file, [*columns, "passed"])
        writer.writeheader()
        writer.writerows(rows)


def _write_summary(path: Path, results: dict, available: dict, fine: str) -> None:
    lines = ["# Mechanics test results", "", f"Fine stage: **{fine}**. Values used: [parameters.yaml](parameters.yaml).", ""]
    for name, group in results.items():
        _, title, measure, limit = available[name]
        lines += [
            f"## {name}: {title}",
            "",
            f"**{_score(group)}.** Limit for {COLUMNS[measure].split(' (')[0].lower()}: {limit:g}{_unit(measure)}.",
            "",
            f"![{title}]({name.lower()}.png)",
            "",
        ]
        keys = [*group[0].case, *group[0].measured]
        lines.append("| " + " | ".join([*(COLUMNS[k] for k in keys), "Result"]) + " |")
        lines.append("|" + "---|" * (len(keys) + 1))
        for r in group:
            cells = [_show(k, v) for k, v in {**r.case, **r.measured}.items()]
            verdict = {True: "pass", False: "**FAIL**", None: "recorded"}[r.passed]
            lines.append("| " + " | ".join([*cells, verdict]) + " |")
        lines.append("")
    path.write_text("\n".join(lines))


def _show(key: str, value) -> str:
    if value is None:
        return "did not move"
    if isinstance(value, float):
        return f"{value:.{DECIMALS.get(key, 1)}f}"
    return str(value)


def _unit(key: str) -> str:
    return " mN·m" if key.endswith("_mnm") else "°"


def _label(case: dict) -> str:
    """Such as 'Tilt, 10°/s' or 'Pan, 600°/s² to 240°/s, 400 g'."""
    if "payload_offset_mm" in case:
        return f"Tilted {case['tilt_deg']}°, {case['payload_offset_mm']:g} mm off".replace("-", "−")
    speed = f"{case['speed_dps']}°/s" if "speed_dps" in case else ""
    if "accel_dps2" in case:
        speed = f"{case['accel_dps2']}°/s² to {speed}"
    payload = f"{case['payload_g']} g" if "payload_g" in case else ""
    return ", ".join(part for part in (case["axis"].capitalize(), speed, payload) if part)


def _plot(path: Path, results: list[Result], title: str, measure: str, limit: float) -> None:
    shown = [r for r in results if r.measured[measure] is not None]
    values = [r.measured[measure] for r in shown]
    fig, ax = plt.subplots(figsize=(8, 1.5 + 0.36 * len(shown)), dpi=160, layout="constrained")
    ax.barh(range(len(shown)), values, height=0.55, color=[WITHIN if v <= limit else OVER for v in values], zorder=2)
    span = max([limit, *values])
    for i, value in enumerate(values):
        ax.text(value + span * 0.012, i, _show(measure, value), va="center", fontsize=9, color=INK,
                bbox={"facecolor": "white", "edgecolor": "none", "pad": 1}, zorder=4)
    ax.axvline(limit, color=SECONDARY, linewidth=1.5, linestyle=(0, (6, 4)), zorder=3)
    ax.annotate(f"Limit {limit:g}{_unit(measure)}", (limit, 1), xycoords=("data", "axes fraction"),
                xytext=(0, 4), textcoords="offset points", ha="center", fontsize=9, color=SECONDARY)
    ax.set_yticks(range(len(shown)), [_label(r.case) for r in shown], fontsize=9, color=INK)
    ax.invert_yaxis()
    ax.set_xlim(0, span * 1.12)
    ax.set_xlabel(f"{COLUMNS[measure]}. Red bars are over the limit", fontsize=9, color=SECONDARY)
    ax.set_title(title, loc="left", fontsize=12, color=INK, pad=20)
    ax.tick_params(length=0, colors=SECONDARY, labelsize=9)
    ax.tick_params(axis="y", labelcolor=INK)
    ax.grid(axis="x", color=GRID, linewidth=0.8, zorder=0)
    ax.spines[["top", "right", "bottom"]].set_visible(False)
    ax.spines["left"].set_color(AXIS)
    fig.savefig(path)
    plt.close(fig)


if __name__ == "__main__":
    raise SystemExit(main())
