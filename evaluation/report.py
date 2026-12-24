"""Runs the mechanics tests and writes the results.

    python -m evaluation.report --out evaluation/results/stage1
"""

import argparse
import csv
from collections.abc import Callable
from dataclasses import asdict, dataclass
from functools import partial
from pathlib import Path

import yaml

from evaluation import plots
from evaluation.mechanics import Result, t1_starting_friction, t2_slow_sweeps, t3_darts, t4_imbalance
from evaluation.studies import t5_vibration, t6_variation, t7_stage_comparison
from evaluation.wording import COLUMNS, show, unit
from models.common.params import DEFAULT_PATH, TurretParams, load_params, unit_of


@dataclass(frozen=True)
class _Test:
    execute: Callable[[], list[Result]]
    title: str
    plot: Callable[[Path, list[Result]], None]
    note: str


def _tests(params: TurretParams, fine_locked: bool) -> dict[str, _Test]:
    def judged(execute: Callable, title: str, measure: str, limit: float) -> _Test:
        plot = partial(plots.bars, title=title, measure=measure, limit=limit)
        name = COLUMNS[measure].split(" (")[0].lower()
        return _Test(execute, title, plot, f"Limit for {name}: {limit:g}{unit(measure)}.")

    jitter, error = params.jitter_limit_deg, params.dart_error_limit_deg
    vibration, variation = "Shaking the mount while holding still", "Sweeps and darts with one value changed"
    comparison = "Is the fine stage worth it?"
    return {
        "T1": judged(
            partial(t1_starting_friction, params), "Starting friction", "friction_mnm", params.friction_limit_nm * 1000
        ),
        "T2": judged(partial(t2_slow_sweeps, params, fine_locked), "Jitter in slow sweeps", "jitter_deg", jitter),
        "T3": judged(partial(t3_darts, params, fine_locked), "Largest error in sudden darts", "error_deg", error),
        "T4": judged(partial(t4_imbalance, params, fine_locked), "Jitter when off balance", "jitter_deg", jitter),
        "T5": _Test(
            partial(t5_vibration, params),
            vibration,
            partial(plots.response, title=vibration),
            "Compares both states of the fine stage. The chart shows rocking only.",
        ),
        "T6": _Test(
            partial(t6_variation, params, stages=("locked",) if fine_locked else ("locked", "active")),
            variation,
            partial(plots.variation, title=variation, jitter_limit=jitter, error_limit=error),
            "Cogging and cable drag are in mN·m. Each row covers three sweeps, and darts from one start angle.",
        ),
        "T7": _Test(
            partial(t7_stage_comparison, params),
            comparison,
            partial(plots.comparison, title=comparison, jitter_limit=jitter, error_limit=error),
            "Each row is the worst of six sweeps and fourteen darts, from one start angle on each axis.",
        ),
    }


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Run the turret's mechanics tests.")
    parser.add_argument("--tests", default="T1,T2,T3,T4,T5,T6,T7", help="comma-separated, such as T1,T2")
    parser.add_argument("--fine", choices=["locked", "active"], default="active", help="fine stage in T2 to T4, and whether T6 includes it")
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
        results[name] = available[name].execute()
        available[name].plot(options.out / f"{name.lower()}.png", results[name])
        print(f"{name}: {_score(results[name])}", flush=True)

    _write_csv(options.out / "results.csv", [r for group in results.values() for r in group])
    _write_summary(options.out / "summary.md", results, available, options.fine)
    values = {name: list(v) if isinstance(v, tuple) else v for name, v in asdict(params).items()}
    snapshot = {name: {"value": value, "unit": unit_of(name)} for name, value in values.items()}
    (options.out / "parameters.yaml").write_text(yaml.safe_dump(snapshot, sort_keys=False))
    print(f"Results are in {options.out}")
    return 0  # a requirement that is not met is a result, not a crash


def _score(results: list[Result]) -> str:
    judged = [r for r in results if r.passed is not None]
    return f"{sum(r.passed for r in judged)} of {len(judged)} passed" if judged else "Recorded only"


def _write_csv(path: Path, results: list[Result]) -> None:
    rows = [{"test": r.test, **r.case, **r.measured, "passed": r.passed} for r in results]
    columns = list(dict.fromkeys(key for row in rows for key in row if key != "passed"))
    with open(path, "w", newline="") as file:
        writer = csv.DictWriter(file, [*columns, "passed"])
        writer.writeheader()
        writer.writerows(rows)


def _write_summary(path: Path, results: dict[str, list[Result]], tests: dict[str, _Test], fine: str) -> None:
    lines = [
        "# Mechanics test results",
        "",
        f"Fine stage: **{fine}**, except where a test compares both states. "
        "Values used: [parameters.yaml](parameters.yaml).",
        "",
    ]
    for name, group in results.items():
        test = tests[name]
        lines += [
            f"## {name}: {test.title}",
            "",
            f"**{_score(group)}.** {test.note}",
            "",
            f"![{test.title}]({name.lower()}.png)",
            "",
            *_table(group),
            "",
        ]
    path.write_text("\n".join(lines), encoding="utf-8")


def _table(results: list[Result]) -> list[str]:
    keys = list(dict.fromkeys(key for r in results for key in (*r.case, *r.measured)))
    judged = any(r.passed is not None for r in results)
    header = [COLUMNS[key] for key in keys] + ["Result"] * judged
    lines = ["| " + " | ".join(header) + " |", "|" + "---|" * len(header)]
    for r in results:
        row = {**r.case, **r.measured}
        cells = [show(key, row[key]) if key in row else "" for key in keys]
        if judged:
            cells.append({True: "pass", False: "**FAIL**", None: "recorded"}[r.passed])
        lines.append("| " + " | ".join(cells) + " |")
    return lines


if __name__ == "__main__":
    raise SystemExit(main())
