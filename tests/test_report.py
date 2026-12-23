import csv

import pytest
import yaml

from evaluation.mechanics import Result
from evaluation.report import _tests, _write_summary, main
from models.common.params import DEFAULT_PATH, load_params


def test_report_writes_failures(tmp_path):
    """Requirements that are not met are listed, and still count as a finished report."""
    entries = yaml.safe_load(DEFAULT_PATH.read_text())
    entries["cogging_nm"]["value"] = 20e-3
    params = tmp_path / "rough.yaml"
    params.write_text(yaml.safe_dump(entries))
    out = tmp_path / "results"

    assert main(["--tests", "T2", "--fine", "locked", "--params", str(params), "--out", str(out)]) == 0

    summary = (out / "summary.md").read_text()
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
    assert "| 0.0303 |" in path.read_text()
    assert "jitter: 0.03°." in path.read_text()


def test_report_covers_the_fine_stage(tmp_path):
    assert main(["--tests", "T3", "--fine", "active", "--out", str(tmp_path)]) == 0
    summary = (tmp_path / "summary.md").read_text()
    assert "Fine stage: **active**" in summary and "Fine travel used" in summary
    assert (tmp_path / "t3.png").exists()
