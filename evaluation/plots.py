"""Charts of the test results."""

from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.ticker import LogLocator

from evaluation.mechanics import Result
from evaluation.wording import COLUMNS, label, show, unit

INK, SECONDARY, GRID, AXIS = "#191919", "#666666", "#e7e7e7", "#c2c2c2"
WITHIN, OVER = "#257de0", "#dc3c3d"
STAGE_COLORS = {"locked": "#f47230", "active": "#257de0"}
STAGE_NAMES = {"locked": "Main motors only", "active": "With fine stage"}
DASHED = (0, (6, 4))


def bars(path: Path, results: list[Result], title: str, measure: str, limit: float) -> None:
    """One bar per case, against the limit."""
    shown = [r for r in results if r.measured[measure] is not None]
    values = [r.measured[measure] for r in shown]
    fig, ax = plt.subplots(figsize=(8, 1.5 + 0.36 * len(shown)), dpi=160, layout="constrained")
    ax.barh(range(len(shown)), values, height=0.55, color=[WITHIN if v <= limit else OVER for v in values], zorder=2)
    span = max([limit, *values])
    for i, value in enumerate(values):
        ax.text(value + span * 0.012, i, show(measure, value), va="center", fontsize=9, color=INK,
                bbox={"facecolor": "white", "edgecolor": "none", "pad": 1}, zorder=4)  # fmt: skip
    _limit_line(ax, limit, unit(measure))
    ax.set_yticks(range(len(shown)), [label(r.case) for r in shown])
    ax.invert_yaxis()
    ax.set_xlim(0, span * 1.12)
    ax.set_xlabel(f"{COLUMNS[measure]}. Red bars are over the limit", fontsize=9, color=SECONDARY)
    ax.set_title(title, loc="left", fontsize=12, color=INK, pad=20)
    _tidy(ax)
    _save(fig, path)


def response(path: Path, results: list[Result], title: str) -> None:
    """How much of the mount's rocking reaches the camera, at each frequency."""
    fig, axes = plt.subplots(1, 2, figsize=(10, 4.2), dpi=160, layout="constrained", sharey=True)
    for ax, (kind, name) in zip(axes, (("yaw", "Rocking left and right"), ("pitch", "Rocking up and down"))):
        for stage, color in STAGE_COLORS.items():
            points = [r for r in results if r.case["shake"] == kind and r.case["fine_stage"] == stage]
            hertz = [r.case["frequency_hz"] for r in points]
            ratios = [r.measured["camera_per_mount"] for r in points]
            ax.plot(hertz, ratios, color=color, linewidth=2, marker="o", markersize=7,
                    markeredgecolor="white", markeredgewidth=1.5, label=STAGE_NAMES[stage], zorder=3)  # fmt: skip
        ax.axhline(1, color=SECONDARY, linewidth=1.5, linestyle=DASHED, zorder=2)
        ax.annotate("Moves as much as the mount", (0.02, 1), xycoords=("axes fraction", "data"), xytext=(0, -14),
                    textcoords="offset points", fontsize=9, color=SECONDARY)  # fmt: skip
        ax.set_xscale("log")
        ax.set_xticks(hertz, [str(h) for h in hertz])
        ax.minorticks_off()
        ax.set_ylim(bottom=0)
        ax.set_xlabel("Rocking frequency (Hz)", fontsize=9, color=SECONDARY)
        ax.set_title(name, loc="left", fontsize=10, color=INK)
        _tidy(ax, grid="y")
    axes[0].set_ylabel("Camera motion ÷ mount motion", fontsize=9, color=SECONDARY)
    _title_and_legend(fig, axes[0], title)
    _save(fig, path)


def variation(path: Path, results: list[Result], title: str, jitter_limit: float, error_limit: float) -> None:
    """Jitter and dart error after each change, for each stage that was tested."""
    shown = [r for r in results if "jitter_deg" in r.measured]
    rows = list(dict.fromkeys(r.case["change"] for r in shown))
    panels = [
        (f"{axis.capitalize()} {name}", limit, {
            (r.case["change"], r.case["fine_stage"]): r.measured[measure] for r in shown if r.case["axis"] == axis
        })
        for name, measure, limit in (
            ("jitter in slow sweeps (°)", "jitter_deg", jitter_limit),
            ("error in the worst dart (°)", "error_deg", error_limit),
        )
        for axis in ("pan", "tilt")
    ]  # fmt: skip
    _dots(path, title, rows, panels, columns=2)


def comparison(path: Path, results: list[Result], title: str, jitter_limit: float, error_limit: float) -> None:
    """Worst jitter and dart error for each cogging and controller speed."""

    def row(case: dict) -> str:
        cogging = f"{case['cogging_mnm']:g} mN·m cogging" if case["cogging_mnm"] else "No cogging"
        return f"{cogging}, {case['bandwidth_hz']} Hz"

    panels = [
        (name, limit, {(row(r.case), r.case["fine_stage"]): r.measured[measure] for r in results})
        for name, measure, limit in (
            ("Pan jitter in slow sweeps (°)", "pan_jitter_deg", jitter_limit),
            ("Tilt jitter in slow sweeps (°)", "tilt_jitter_deg", jitter_limit),
            ("Pan error in the worst dart (°)", "pan_error_deg", error_limit),
            ("Tilt error in the worst dart (°)", "tilt_error_deg", error_limit),
        )
    ]
    _dots(path, title, list(dict.fromkeys(row(r.case) for r in results)), panels, columns=2)


def _dots(path: Path, title: str, rows: list[str], panels: list[tuple], columns: int) -> None:
    """One line per row, with a dot for each stage and a bar joining them.

    The scale is logarithmic, because a turret out of control is off by degrees.
    """
    stages = [stage for stage in STAGE_COLORS if any(found == stage for _, found in panels[0][2])]
    lines = len(panels) // columns
    size = (10, 0.7 + lines * (1.1 + 0.32 * len(rows)))
    fig, axes = plt.subplots(lines, columns, figsize=size, dpi=160, layout="constrained", sharey=True, squeeze=False)
    for ax, (name, limit, values) in zip(axes.flat, panels, strict=True):
        for i, row in enumerate(rows):
            pair = [values[row, stage] for stage in stages]
            ax.plot(pair, [i] * len(pair), color=AXIS, linewidth=2, zorder=2)
        for stage in stages:
            ax.plot([values[row, stage] for row in rows], range(len(rows)), "o", color=STAGE_COLORS[stage], markersize=8,
                    markeredgecolor="white", markeredgewidth=1.5, label=STAGE_NAMES[stage], zorder=4)  # fmt: skip
        _limit_line(ax, limit, "°")
        ax.set_xscale("log")
        ax.xaxis.set_major_locator(LogLocator(subs=(1, 3), numticks=12))
        ax.xaxis.set_major_formatter(lambda value, _: f"{value:g}")
        ax.minorticks_off()
        ax.set_xlim(min([limit, *values.values()]) / 1.3, max([limit, *values.values()]) * 1.3)
        ax.set_yticks(range(len(rows)), rows)
        ax.set_title(name, loc="left", fontsize=10, color=INK, pad=20)
        _tidy(ax)
    for ax in axes[-1]:
        ax.set_xlabel("Logarithmic scale", fontsize=9, color=SECONDARY)
    axes[0, 0].invert_yaxis()
    _title_and_legend(fig, axes[0, 0], title)
    _save(fig, path)


def _limit_line(ax, limit: float, limit_unit: str) -> None:
    ax.axvline(limit, color=SECONDARY, linewidth=1.5, linestyle=DASHED, zorder=3)
    ax.annotate(f"Limit {limit:g}{limit_unit}", (limit, 1), xycoords=("data", "axes fraction"), xytext=(0, 4),
                textcoords="offset points", ha="center", fontsize=9, color=SECONDARY)  # fmt: skip


def _title_and_legend(fig, ax, title: str) -> None:
    fig.suptitle(title, x=0.01, ha="left", fontsize=12, color=INK)
    handles, names = ax.get_legend_handles_labels()
    fig.legend(handles, names, loc="outside lower center", ncols=2, frameon=False, fontsize=9, labelcolor=INK)


def _tidy(ax, grid: str = "x") -> None:
    ax.tick_params(length=0, colors=SECONDARY, labelsize=9)
    if grid == "x":
        ax.tick_params(axis="y", labelcolor=INK)
    ax.grid(axis=grid, color=GRID, linewidth=0.8, zorder=0)
    ax.set_axisbelow(True)
    ax.spines[["top", "right", "bottom" if grid == "x" else "left"]].set_visible(False)
    ax.spines["left" if grid == "x" else "bottom"].set_color(AXIS)


def _save(fig, path: Path) -> None:
    fig.savefig(path)
    plt.close(fig)
