import csv
import os
import subprocess
import sys
from pathlib import Path

import pytest
import yaml

from evaluation.mechanics import Result
from evaluation.report import _tests, _write_summary, main
from models.common.params import DEFAULT_PATH, load_params

ROOT = Path(__file__).parents[1]


def test_report_writes_failures(tmp_path):
    """Requirements that are not met are listed, and still count as a finished report."""
    entries = yaml.safe_load(DEFAULT_PATH.read_text())
    entries["cogging_nm"]["value"] = 20e-3
    params = tmp_path / "rough.yaml"
    params.write_text(yaml.safe_dump(entries))
    out = tmp_path / "results"

    assert main(["--tests", "T2", "--fine", "locked", "--params", str(params), "--out", str(out)]) == 0

    summary = (out / "summary.md").read_text(encoding="utf-8")
    assert "0 of 6 passed" in summary
    assert "T2" in summary and "tilt" in summary and "FAIL" in summary
    with open(out / "results.csv") as file:
        rows = list(csv.DictReader(file))
    assert len(rows) == 6 and {row["passed"] for row in rows} == {"False"}
    assert (out / "t2.png").stat().st_size > 5000
    assert load_params(out / "parameters.yaml").cogging_nm == 20e-3


def test_unknown_test_name_is_refused(tmp_path, capsys):
    with pytest.raises(SystemExit):
        main(["--tests", "T9", "--out", str(tmp_path)])
    assert "T9" in capsys.readouterr().err


def test_a_near_miss_does_not_look_like_the_limit(tmp_path):
    """0.0303 rounded to 0.030 would look like a pass against a limit of 0.03."""
    case, measured = {"axis": "tilt", "speed_dps": 20}, {"jitter_deg": 0.0303, "roll_deg": 0.001}
    path = tmp_path / "summary.md"
    _write_summary(path, {"T2": [Result("T2", case, measured, False)]}, _tests(load_params(), True), "locked")
    assert "| 0.0303 |" in path.read_text(encoding="utf-8")
    assert "jitter: 0.03°." in path.read_text(encoding="utf-8")


def test_report_covers_the_fine_stage(tmp_path):
    assert main(["--tests", "T2", "--fine", "active", "--out", str(tmp_path)]) == 0
    summary = (tmp_path / "summary.md").read_text(encoding="utf-8")
    assert "Fine stage: **active**" in summary and "Fine travel used" in summary
    assert (tmp_path / "t2.png").exists()


STAGES = ("locked", "active")


def made_up(test: str) -> list[Result]:
    """Results shaped like the real ones, without running the simulation."""
    if test == "T5":
        return [
            Result("T5", {"shake": kind, "frequency_hz": hertz, "fine_stage": stage}, {name: 0.5}, None)
            for kind, name in (("sideways", "deg_per_ms2"), ("yaw", "camera_per_mount"), ("pitch", "camera_per_mount"))
            for hertz in (1, 10, 100)
            for stage in STAGES
        ]
    if test == "T6":
        return [
            Result("T6", {"fine_stage": stage, "axis": axis, "change": change}, measured, None)
            for stage in STAGES
            for axis in ("pan", "tilt")
            for change, measured in (
                ("Cogging 0", {"jitter_deg": 0.01, "error_deg": 0.05, "cases_passed": "9 of 9"}),
                ("Harsh mix", {"jitter_deg": 0.05, "error_deg": 4.0, "cases_passed": "2 of 9"}),
                ("Cogging limit", {"cogging_limit_mnm": 9.5 if stage == "locked" else None}),
            )
        ]
    names = ("pan_jitter_deg", "tilt_jitter_deg", "pan_error_deg", "tilt_error_deg")
    return [
        Result(
            "T7",
            {"cogging_mnm": cogging, "bandwidth_hz": hertz, "fine_stage": stage},
            {**dict.fromkeys(names, 0.02), "cases_passed": "19 of 20"},
            None,
        )
        for cogging in (0, 5.0)
        for hertz in (10, 20)
        for stage in STAGES
    ]


@pytest.mark.parametrize("test", ["T5", "T6", "T7"])
def test_recorded_tests_get_a_table_and_a_chart(test, tmp_path):
    results, tests = made_up(test), _tests(load_params(), False)
    _write_summary(tmp_path / "summary.md", {test: results}, tests, "active")
    summary = (tmp_path / "summary.md").read_text(encoding="utf-8")
    assert "Recorded only" in summary and "0 of 0" not in summary and "None" not in summary
    tests[test].plot(tmp_path / "chart.png", results)
    assert (tmp_path / "chart.png").stat().st_size > 5000


def test_a_cogging_limit_that_was_never_reached_says_so(tmp_path):
    _write_summary(tmp_path / "summary.md", {"T6": made_up("T6")}, _tests(load_params(), False), "active")
    assert "none found" in (tmp_path / "summary.md").read_text(encoding="utf-8")


def test_everything_can_be_run():
    assert list(_tests(load_params(), False)) == ["T1", "T2", "T3", "T4", "T5", "T6", "T7"]


def test_variation_chart_works_without_the_fine_stage(tmp_path):
    locked = [r for r in made_up("T6") if r.case["fine_stage"] == "locked"]
    _tests(load_params(), True)["T6"].plot(tmp_path / "chart.png", locked)
    assert (tmp_path / "chart.png").stat().st_size > 5000


def test_summary_is_utf8_on_any_system(tmp_path):
    """Windows has its own default encoding, which would garble the degree signs on GitHub."""
    code = (
        "import sys; from pathlib import Path; from evaluation.mechanics import Result;"
        "from evaluation.report import _tests, _write_summary; from models.common.params import load_params;"
        "r = Result('T2', {'axis': 'pan', 'speed_dps': 5}, {'jitter_deg': 0.01}, True);"
        "_write_summary(Path(sys.argv[1]), {'T2': [r]}, _tests(load_params(), True), 'locked')"
    )
    system = {**os.environ, "PYTHONUTF8": "0", "PYTHONCOERCECLOCALE": "0", "LC_ALL": "C"}
    path = tmp_path / "summary.md"
    subprocess.run([sys.executable, "-c", code, str(path)], env=system, cwd=ROOT, check=True)
    assert "Jitter (°)" in path.read_text(encoding="utf-8")
