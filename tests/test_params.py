import pytest
import yaml

from models.common.params import DEFAULT_PATH, ParameterError, load_params


def write_edited_yaml(folder, name, edit):
    """Copy the real parameter file with one entry broken in a typical way."""
    entries = yaml.safe_load(DEFAULT_PATH.read_text())
    if edit == "misspell":
        entries[name + "s"] = entries.pop(name)
    elif edit == "remove":
        del entries[name]
    elif edit == "negative":
        entries[name]["value"] = -1
    elif edit == "text":
        entries[name]["value"] = "heavy"
    path = folder / "turret.yaml"
    path.write_text(yaml.safe_dump(entries))
    return path


def test_defaults_match_design():
    p = load_params()
    assert p.payload_mass_kg == 0.2 and p.pan_speed_dps == 240
    assert p.pan_inertia == pytest.approx(1.708e-3, rel=1e-3)
    assert p.tilt_inertia == pytest.approx(0.608e-3, rel=1e-3)
    assert p.fine_yaw_inertia == pytest.approx(2.683e-4, rel=1e-3)
    assert p.fine_pitch_inertia == pytest.approx(2.083e-4, rel=1e-3)


def test_every_value_has_a_unit_and_a_basis():
    for name, entry in yaml.safe_load(DEFAULT_PATH.read_text()).items():
        assert entry["unit"] and entry["basis"], name


@pytest.mark.parametrize("edit", ["misspell", "remove", "negative", "text"])
def test_bad_file_names_the_entry(tmp_path, edit):
    path = write_edited_yaml(tmp_path, "payload_mass_kg", edit)
    with pytest.raises(ParameterError, match="payload_mass_kg"):
        load_params(path)


def test_with_changes_is_checked():
    assert load_params().with_changes(cogging_nm=0.0).cogging_nm == 0.0
    with pytest.raises(ParameterError, match="payload_mass_kg"):
        load_params().with_changes(payload_mass_kg=-1)


@pytest.mark.parametrize(
    "change",
    [
        {"cogging_nm": -1e-3},
        {"flexure_stiffness": 0.0},
        {"payload_offset_m": [0.0, 0.0]},
        {"tilt_range_deg": [60, -30]},
        {"payload_weight": 1.0},
    ],
)
def test_impossible_values_are_refused(change):
    with pytest.raises(ParameterError, match=next(iter(change))):
        load_params().with_changes(**change)


def test_scientific_notation_without_a_decimal_point_works(tmp_path):
    """YAML itself reads 5e-3 as text, which would surprise anyone editing the file."""
    text = DEFAULT_PATH.read_text()
    assert "value: 5.0e-3" in text
    path = tmp_path / "turret.yaml"
    path.write_text(text.replace("value: 5.0e-3", "value: 5e-3"))
    assert load_params(path).cogging_nm == 5e-3


def test_wrong_unit_is_refused(tmp_path):
    """5 mN m read as 5 N m would be a thousand times too much."""
    path = tmp_path / "turret.yaml"
    path.write_text(DEFAULT_PATH.read_text().replace("{value: 5.0e-3, unit: N m,", "{value: 5, unit: mN m,"))
    with pytest.raises(ParameterError, match="cogging_nm.*N m"):
        load_params(path)


def test_repeated_entry_is_refused(tmp_path):
    path = tmp_path / "turret.yaml"
    path.write_text(DEFAULT_PATH.read_text() + "\ncogging_nm: {value: 1.0e-3, unit: N m, basis: Repeated}\n")
    with pytest.raises(ParameterError, match="cogging_nm.*twice"):
        load_params(path)


def test_empty_file_is_refused(tmp_path):
    path = tmp_path / "turret.yaml"
    path.write_text("")
    with pytest.raises(ParameterError, match="payload_mass_kg"):
        load_params(path)


def test_two_axis_candidate_loads():
    two_axis = load_params(DEFAULT_PATH.with_name("two_axis.yaml"))
    assert two_axis.tilt_inertia < load_params().tilt_inertia
