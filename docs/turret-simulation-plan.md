# Turret Simulation Stage 1 Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** A simulated turret that runs mechanics tests T1 to T7 from the design and reports which requirements it meets.

**Architecture:** One parameter file feeds a MuJoCo model of the moving parts. Python adds friction, cogging, cable drag, sensor error and simple controllers, runs each test and scores the result. The coarse stage is finished and reported first, with the fine stage locked.

**Tech Stack:** Python 3.12 or newer, MuJoCo 4.2.0, NumPy, SciPy, Matplotlib, PyYAML, pytest.

**Spec:** [turret-mechanism-design.md](turret-mechanism-design.md)

## What MuJoCo and Python each do

- **MuJoCo is the virtual turret.** It knows the parts, weights, axes, springs and stops. Given the forces, it works out how everything moves, 10,000 times per simulated second.
- **Python is the test bench.** It adds the imperfections MuJoCo does not model well, drives the motors, runs the tests, measures jitter and draws the plots.

## Global Constraints

- Mechanics only: no motion planning, target prediction, detection or tracking. No laser function of any kind.
- Every physical value lives in `models/common/turret.yaml` with its unit and basis. No physical values in code.
- Frames: X out to the garden, Y left, Z up. `pan` and `fine_yaw` turn about +Z. `tilt` and `fine_pitch` turn about −Y, so positive looks up.
- Physics step 0.0001 s, control step 0.0004 s. Random noise is seeded, so the same inputs give the same results.
- Friction, cogging and drag are applied from Python as joint torques. MuJoCo's own `frictionloss` is not used, because it softens dry friction.
- Limits: jitter 0.03°, starting friction 0.5 mN·m, dart error 0.1°, pan 240°/s, tilt 120°/s, fine travel ±3°.
- T2, T3 and T4 run every case with noise seeds 1 to 5 and judge the worst one, so nothing passes by luck. T5 to T7 use seed 1.
- A failed requirement is a result to report. Never change a parameter or limit to make a test pass.
- The full pytest run stays under two minutes on four cores.

## Review Focus

1. **A typing mistake in the parameter file**, such as a misspelled, missing or negative value: stop with an error naming the entry. (Task 1)
2. **A simulation that blows up:** MuJoCo silently resets to zero and carries on, which would look like perfect smoothness. Stop with an error instead. (Task 5)
3. **A motion beyond the travel limits:** refuse it before running, rather than grinding against a stop. (Task 5)
4. **A run too short to measure jitter:** raise an error, never return zero. (Task 4)
5. **The fine stage resting on its stop** while jitter still looks good: flag it, and fail the test. (Task 7)

## Files

| File | Responsibility |
|---|---|
| `requirements.txt`, `pyproject.toml` | Pinned packages. pytest runs from the repo root |
| `models/common/turret.yaml`, `params.py` | The values, and loading and checking them |
| `models/mujoco/build.py` | Turns parameters into the MuJoCo turret |
| `simulation/effects.py` | Friction and cable drag, cogging, sensors |
| `simulation/one_axis.py` | Independent one-axis model for cross-checking |
| `simulation/run.py` | Closed-loop run of one motion |
| `control/pid.py`, `control/motions.py` | Axis controller, and the commanded motions |
| `evaluation/metrics.py` | Pointing error and jitter |
| `evaluation/mechanics.py` | Tests T1 to T4, judged against limits |
| `evaluation/studies.py` | Tests T5 to T7, recorded only |
| `evaluation/report.py` | Command that runs tests and writes results |
| `evaluation/plots.py`, `wording.py` | Charts, and the names and units used in them |
| `tests/test_*.py` | One test file per module above |

---

### Task 1: Parameter file

**Files:** Create `requirements.txt`, `pyproject.toml`, `models/common/turret.yaml`, `models/common/params.py`. Test: `tests/test_params.py`.

**Interfaces — Produces:**
- `TurretParams`: frozen dataclass with one field per entry below.
- `load_params(path: Path = DEFAULT_PATH) -> TurretParams`
- `TurretParams.with_changes(**changes) -> TurretParams`, checked the same way as a loaded file.
- `ParameterError(ValueError)`
- Properties `pan_inertia`, `tilt_inertia`, `fine_yaw_inertia`, `fine_pitch_inertia` in kg·m², payload included.

Each YAML entry has `value`, `unit` and `basis` (copied from the design's parameter table). Entries:

| Entries | Values |
|---|---|
| `payload_mass_kg`, `payload_size_m` | 0.2, [0.10, 0.05, 0.05] |
| `ring_mass_kg`, `ring_inertia` | 0.06, 0.6e-4 |
| `cradle_mass_kg`, `cradle_inertia` | 0.10, 3.4e-4 |
| `fork_mass_kg`, `fork_inertia` (tilt motor included) | 0.19, 1.1e-3 |
| `payload_offset_m`, `cradle_offset_m` | [0, 0, 0], [0, 0, 0] |
| `pan_range_deg`, `tilt_range_deg`, `fine_range_deg` | [-135, 135], [-30, 60], [-3, 3] |
| `flexure_stiffness`, `flexure_damping_ratio` | 0.142 N·m/rad, 0.02 |
| `coarse_torque_limit_nm`, `fine_torque_limit_nm` | 0.060, 0.020 |
| `coarse_bandwidth_hz`, `fine_bandwidth_hz`, `velocity_filter_hz` | 20, 30, 100 |
| `bearing_friction_nm`, `coarse_cable_drag_nm`, `fine_cable_drag_nm` | 0.13e-3, 0.2e-3, 0.5e-3 |
| `friction_breakaway_deg` | 0.05 |
| `cogging_nm`, `cogging_cycles` | 5e-3, 264 |
| `encoder_bits`, `encoder_noise_deg`, `encoder_error_deg`, `encoder_error_cycles` | 21, 0.003, 0.07, 2 |
| `fine_sensor_noise_deg` | 0.002 |
| `pan_speed_dps`, `tilt_speed_dps` | 240, 120 |
| `jitter_limit_deg`, `friction_limit_nm`, `dart_error_limit_deg` | 0.03, 0.5e-3, 0.1 |

- [ ] **Step 1: Write the failing tests**

```python
def test_defaults_match_design():
    p = load_params()
    assert p.payload_mass_kg == 0.2 and p.pan_speed_dps == 240
    assert p.pan_inertia == pytest.approx(1.708e-3, rel=1e-3)
    assert p.tilt_inertia == pytest.approx(0.608e-3, rel=1e-3)
    assert p.fine_yaw_inertia == pytest.approx(2.683e-4, rel=1e-3)

@pytest.mark.parametrize("edit", ["misspell", "remove", "negative"])
def test_bad_file_names_the_entry(tmp_path, edit):
    path = write_edited_yaml(tmp_path, "payload_mass_kg", edit)  # helper in this file
    with pytest.raises(ParameterError, match="payload_mass_kg"):
        load_params(path)

def test_with_changes_is_checked():
    assert load_params().with_changes(cogging_nm=0.0).cogging_nm == 0.0
    with pytest.raises(ParameterError, match="payload_mass_kg"):
        load_params().with_changes(payload_mass_kg=-1)
```

- [ ] **Step 2:** Run `pytest tests/test_params.py -v`. Expected: FAIL, module not found.
- [ ] **Step 3:** Implement the files. Masses, inertias, stiffness, bandwidths and speeds must be above zero. Friction, cogging and noise may be zero but not negative. Payload inertia is a uniform box.
- [ ] **Step 4:** Run the same command. Expected: PASS.
- [ ] **Step 5:** Commit: `feat: add turret parameter file`

### Task 2: The virtual turret

**Files:** Create `models/mujoco/build.py`. Test: `tests/test_build.py`.

**Interfaces — Consumes:** `TurretParams`. **Produces:**
- `build_xml(params: TurretParams, fine_locked: bool = False) -> str`
- `build_model(params: TurretParams, fine_locked: bool = False) -> mujoco.MjModel`
- `camera_rotation(model, data) -> np.ndarray`, 3 × 3, camera to world.
- `python -m models.mujoco.build --out turret.xml` writes a file that opens in MuJoCo's viewer.

Bodies nest as fork, cradle, ring, payload, with all axes through the origin. Joint names are `pan`, `tilt`, `fine_yaw`, `fine_pitch`, in that order. When locked, the two fine joints are left out. Simple boxes shaped like the design diagram are for looks only: no mass and no contact.

- [ ] **Step 1: Write the failing tests**

| Test | Asserts |
|---|---|
| `test_joint_names` | Four names in order, or only `pan`, `tilt` when locked |
| `test_inertia_matches_params` | Locked model's mass matrix diagonal (`mj_mulM`) equals `pan_inertia`, `tilt_inertia` within 0.1% |
| `test_positive_directions` | At `tilt` = +10°, `camera_rotation[2, 0] > 0`. At `pan` = +10°, `camera_rotation[1, 0] > 0` |
| `test_gravity_torque` | Payload offset [0.001, 0, 0] gives a 1.962e-3 N·m load on `tilt`, within 1% |
| `test_fine_stage_frequency` | With pan and tilt held: `fine_pitch` 4.15 Hz, `fine_yaw` 3.66 Hz, `fine_pitch` at 400 g 2.94 Hz, each within 2% |
| `test_stops_hold` | A steady 0.020 N·m on `fine_pitch` never moves it past 3.1° |

- [ ] **Step 2:** Run `pytest tests/test_build.py -v`. Expected: FAIL.
- [ ] **Step 3:** Implement. Use `integrator="implicitfast"` and `solreflimit="0.001 1"`, since MuJoCo's default stops are far too soft here. Flexure damping per joint is `2 * ratio * sqrt(stiffness * fine_pitch_inertia)`. To hold a joint in the frequency test, raise its `dof_armature` to 1000.
- [ ] **Step 4:** Run again. Expected: PASS.
- [ ] **Step 5:** Commit: `feat: add MuJoCo turret model`

### Task 3: Friction, cogging and sensors

**Files:** Create `simulation/effects.py`, `simulation/one_axis.py`. Test: `tests/test_effects.py`.

**Interfaces — Produces:**
- `Drag(torque_nm: float, breakaway_rad: float)` with `.step(rate: float, dt: float) -> float`, the opposing torque.
- `cogging(angle_rad: float, params) -> float`, equal to `-cogging_nm * sin(cogging_cycles * angle)`.
- `Encoder(params, rng)` and `FineSensor(params, rng)`, each with `.read(angle_rad: float) -> float`.
- `coast(params, torque_nm: float, duration_s: float) -> float`, the pan angle in radians from a SciPy `solve_ivp` model that does not use MuJoCo.

`Drag` must stick at rest, not creep, so it uses an elasto-plastic model (Dupont et al., 2002). Below 80% of full friction the axis only flexes, and above that it starts to slide. A plain Dahl model was tried first and drifted whenever a loaded axis vibrated.

- [ ] **Step 1: Write the failing tests**

| Test | Asserts |
|---|---|
| `test_drag_sticks` | A 1.7e-3 kg·m² axis suddenly pushed at half the drag torque for 10 s moves less than 0.1°, and its average position does not drift |
| `test_drag_limit` | At steady speed the opposing torque equals `torque_nm` within 1%, in both directions |
| `test_cogging_period` | Repeats every 360/264° |
| `test_encoder` | Average error stays within 0.07°, noise is 0.003° rms within 10%, and the same seed gives the same readings |
| `test_mujoco_matches_one_axis` | 6 mN·m on pan for 0.5 s with default friction and cogging: both models agree within 0.02° (about 20.5°) |

- [ ] **Step 2:** Run `pytest tests/test_effects.py -v`. Expected: FAIL.
- [ ] **Step 3:** Implement. Encoder order: add `encoder_error_deg * sin(encoder_error_cycles * angle)`, add noise, then round to its step.
- [ ] **Step 4:** Run again. Expected: PASS.
- [ ] **Step 5:** Commit: `feat: add friction, cogging and sensor models`

### Task 4: Motions, controller and jitter measurement

**Files:** Create `control/motions.py`, `control/pid.py`, `evaluation/metrics.py`. Test: `tests/test_control.py`, `tests/test_metrics.py`.

**Interfaces — Produces:**
- `Command(pan, pan_rate, tilt, tilt_rate)`: NamedTuple in radians and rad/s. `Motion = Callable[[float], Command]`.
- `hold(pan_deg=0.0, tilt_deg=0.0)`, `sweep(axis, speed_dps, start_deg, other_deg=0.0)`, `dart(axis, accel_dps2, speed_dps, start_deg=0.0, other_deg=0.0, start_s=0.3)`, each returning a `Motion`. `other_deg` holds the other axis still.
- `Pid(inertia, bandwidth_hz, torque_limit, filter_hz, dt, rate=0.0)` with `.step(target, target_rate, measured) -> float`.
- `pointing_error(actual: np.ndarray, command: Command) -> tuple[float, float, float]`: sideways, up and roll error in degrees, from `R_command.T @ actual`.
- `jitter_deg(time_s, sideways_deg, up_deg, skip_s=1.0, window_s=0.5) -> float`

Controller gains, with w = 2π × bandwidth: `kp = I*w**2`, `kd = 1.6*I*w`, `ki = 0.15*I*w**3`. Rate comes from the filtered change in the measured angle. There is no acceleration feedforward, because a real mosquito's dart is a surprise.

- [ ] **Step 1: Write the failing tests**

| Test | Asserts |
|---|---|
| `test_dart_profile` | 600°/s² to 120°/s: still until 0.3 s, 12° moved at 0.5 s, then a steady 120°/s |
| `test_pid_limits_torque` | Output never exceeds the limit for a 90° error |
| `test_pointing_error_signs` | Looking 1° left, 1° up or rolled 1° gives +1 in only that component |
| `test_jitter_ignores_drift` | A constant offset plus a steady ramp gives less than 1e-9 |
| `test_jitter_finds_ripple` | A 0.02° ripple at 7 Hz gives 0.02 within 15% |
| `test_jitter_needs_enough_data` | A 1.2 s run raises `ValueError` |

- [ ] **Step 2:** Run `pytest tests/test_control.py tests/test_metrics.py -v`. Expected: FAIL.
- [ ] **Step 3:** Implement. Jitter: in each window, overlapping by half, subtract the best straight line from both components, combine them as √(sideways² + up²), and return the largest value.
- [ ] **Step 4:** Run again. Expected: PASS.
- [ ] **Step 5:** Commit: `feat: add test motions, controller and jitter measure`

### Task 5: Running a motion, main motors only

**Files:** Create `simulation/run.py`. Test: `tests/test_run.py`.

**Interfaces — Consumes:** everything above. **Produces:**
- `run(params, motion: Motion, duration_s: float, fine_locked: bool = True, seed: int = 1) -> Trace`
- `Trace`: frozen dataclass sampled every 0.001 s with `time_s`, `sideways_deg`, `up_deg`, `roll_deg`, `joint_deg`, `joint_rate_dps`, `torque_nm` (columns in joint order), `fine_on_stop: bool`, and `.jitter_deg()`, `.max_error_deg()`.
- `SimulationUnstable(RuntimeError)`

- [ ] **Step 1: Write the failing tests**

| Test | Asserts |
|---|---|
| `test_pan_sweep_is_smooth` | 3 s pan sweep at 10°/s: jitter between 0.010° and 0.020° |
| `test_tilt_is_rougher_than_pan` | Same sweep on tilt: more than 1.5 times the pan jitter |
| `test_no_cogging_is_smoother` | `cogging_nm=0`: pan jitter below 0.006° |
| `test_same_seed_same_result` | Two runs give identical arrays |
| `test_refuses_motion_past_travel` | A tilt sweep reaching 70° raises `ValueError` naming `tilt` |
| `test_unstable_run_raises` | `flexure_stiffness=1e6`, `fine_locked=False` and payload offset [0.001, 0, 0] raises `SimulationUnstable` |

- [ ] **Step 2:** Run `pytest tests/test_run.py -v`. Expected: FAIL.
- [ ] **Step 3:** Implement. Start with joints already at the commanded angle and rate. Coarse drag is bearing friction plus coarse cable drag. After stepping, raise `SimulationUnstable` if MuJoCo's `mjWARN_BADQPOS`, `mjWARN_BADQVEL` or `mjWARN_BADQACC` count is above zero. Call `mj_kinematics` before reading the camera direction, which otherwise lags one step.
- [ ] **Step 4:** Run again. Expected: PASS.
- [ ] **Step 5:** Commit: `feat: run turret motions with main motors only`

### Task 6: First results, main motors only (T1 to T3)

**Files:** Create `evaluation/mechanics.py`, `evaluation/report.py`. Test: `tests/test_mechanics.py`, `tests/test_report.py`.

**Interfaces — Produces:**
- `Result(test: str, case: dict, measured: dict, passed: bool | None)`, where `None` means recorded only.
- `t1_starting_friction(params) -> list[Result]`
- `t2_slow_sweeps(params, fine_locked: bool) -> list[Result]`
- `t3_darts(params, fine_locked: bool) -> list[Result]`
- `python -m evaluation.report --tests T1,T2,T3 --fine locked --out evaluation/results/main-motors` writes `results.csv`, `summary.md` and one plot per test.

Test details:
- All tests use R9's allowed imbalance: payload offset [0.0002, 0, 0] and cradle offset [0.0005, 0, 0].
- **T1:** starts from the torque that balances gravity, because the tilt axis would otherwise fall by itself. Torque then ramps at 0.02 mN·m/s until the axis has moved 0.5°, once in each direction. Friction is half the difference and gravity the average. Cogging is off, then measured in a second run at 0.1 mN·m/s.
- **T2:** 5, 10 and 20°/s on each axis for 3 s, crossing zero halfway.
- **T3:** 286°/s² to 57°/s, 600 to 120 and 2000 to 120 on each axis, plus pan at 600 to 240, all at 200 g and 400 g. Each lasts until 0.15 s after top speed. Tilt starts at −20°.

- [ ] **Step 1: Write the failing tests**

| Test | Asserts |
|---|---|
| `test_t1_recovers_friction` | 0.33 mN·m within 10% on both axes, passes, and tilt gravity is not counted as friction |
| `test_t1_fails_when_too_stiff` | `bearing_friction_nm=0.6e-3` gives `passed=False` |
| `test_t2_covers_all_cases` | Six results, each with `jitter_deg` (worst of five seeds) and `passed` consistent with 0.03° |
| `test_t3_reaches_top_speed` | The pan run at 240°/s records a top speed of at least 238°/s |
| `test_report_writes_failures` | With 20 mN·m of cogging, `summary.md` lists failed cases and the command still exits 0 |

- [ ] **Step 2:** Run `pytest tests/test_mechanics.py tests/test_report.py -v`. Expected: FAIL.
- [ ] **Step 3:** Implement. Run cases in parallel with `ProcessPoolExecutor`.
- [ ] **Step 4:** Run again. Expected: PASS.
- [ ] **Step 5:** Run the report command above. Expected from the trial model: pan passes T2 at about 0.015°, and tilt fails at about 0.038°.
- [ ] **Step 6:** Commit code and results: `feat: add friction, sweep and dart tests with first results`
- [ ] **Step 7: Checkpoint.** Show the user the main-motor results before starting Task 7.

### Task 7: Fine stage active (T2 to T4)

**Files:** Modify `simulation/run.py`, `evaluation/mechanics.py`, `evaluation/report.py`. Test: extend `tests/test_run.py`, `tests/test_mechanics.py`.

**Interfaces — Produces:** `run(..., fine_locked=False)` drives all four axes. `t4_imbalance(params, fine_locked: bool) -> list[Result]`. The report accepts `--fine active`.

The fine stage corrects what the coarse stage misses. Its controllers drive these errors to zero:

```python
yaw_error = (command.pan - pan_measured) * cos(tilt_measured) - fine_yaw_measured
pitch_error = (command.tilt - tilt_measured) - fine_pitch_measured
```

- [ ] **Step 1: Write the failing tests**

| Test | Asserts |
|---|---|
| `test_fine_stage_reduces_jitter` | 10°/s sweeps: below 0.010° on both axes, and under a third of the locked value on tilt |
| `test_fine_stage_corrects_when_looking_up` | Pan sweep at 55° tilt: jitter below 0.010° |
| `test_hard_dart` | 2000°/s² to 120°/s on pan at 400 g, seed 1: error under a fifth of the locked value, and fine travel between 1° and 2° |
| `test_stop_contact_is_flagged` | `fine_range_deg=[-0.2, 0.2]` with that dart sets `fine_on_stop`, and T3 reports `passed=False` |
| `test_t4_limits` | Payload offsets of 0, 0.2, 0.5 and 1.0 mm at tilt −20°, 0° and 55°. Offsets up to 0.2 mm get a pass or fail, larger ones `None` |

- [ ] **Step 2:** Run `pytest tests/test_run.py tests/test_mechanics.py -v`. Expected: the new tests FAIL.
- [ ] **Step 3:** Implement. T4 pans at 10°/s and keeps the cradle offset at 0.5 mm.
- [ ] **Step 4:** Run again. Expected: PASS.
- [ ] **Step 5:** Run the report with `--tests T2,T3,T4 --fine active --out evaluation/results/fine-stage`. Expected from the trial model: T2 passes on both axes, at about 0.006° or better. The hardest pan dart at 400 g is borderline, at 0.09° to 0.13°, so it may fail T3. Report that as it is.
- [ ] **Step 6:** Commit code and results: `feat: add fine stage control and imbalance test`

### Task 8: Vibration, variation, comparison and full report (T5 to T7)

**Files:** Modify `simulation/run.py`, `evaluation/mechanics.py`, `evaluation/report.py`, `docs/turret-mechanism-design.md`, `README.md`. Test: extend the matching test files.

**Interfaces — Produces:**
- `Shake(kind: Literal["sideways", "yaw", "pitch"], amplitude: float, frequency_hz: float)` and `run(..., shake: Shake | None = None)`.
- `t5_vibration`, `t6_variation`, `t7_stage_comparison`, each `(params) -> list[Result]`.
- `python -m evaluation.report --out evaluation/results/stage1` runs everything.

Test details:
- **T5:** holds still at 1, 2, 4, 10, 20, 40 and 100 Hz, locked and active. Sideways shaking of 1 m/s² tilts MuJoCo's gravity vector. Rocking of 0.05° about pan or tilt adds the torque `-M[:, axis] * mount_acceleration` from `mj_mulM`, and the mount angle is added back to the pointing error. Records camera motion divided by mount motion.
- **T6:** repeats T2, locked and active, changing one value at a time: cogging 0, 3, 5, 10 and 20 mN·m, fine cable drag 0 and 2 mN·m, coarse friction × 0.5 and × 3, payload 400 g. Adds one harsh mix: 20 mN·m, 2 mN·m, × 3 and 400 g. Records the cogging level where each axis crosses 0.03°.
- **T7:** repeats T2 and T3, locked and active, with cogging at 0 and at its default, and coarse bandwidths of 10, 20 and 30 Hz.

- [ ] **Step 1: Write the failing tests**

| Test | Asserts |
|---|---|
| `test_slow_rocking_passes_through` | 1 Hz yaw rocking: ratio between 0.95 and 1.05, locked and active |
| `test_fast_rocking_is_filtered` | 100 Hz yaw rocking: ratio below 0.5 |
| `test_balanced_turret_ignores_sideways_shaking` | 10 Hz sideways: below 0.002° per m/s² |
| `test_t6_finds_cogging_limit` | Locked limits: pan between 8 and 13 mN·m, tilt between 3 and 5 mN·m |
| `test_t7_covers_all_combinations` | Every stage, cogging and bandwidth combination appears once, holding its worst T2 and T3 results |

- [ ] **Step 2:** Run the new tests. Expected: FAIL.
- [ ] **Step 3:** Implement.
- [ ] **Step 4:** Run `pytest`. Expected: all PASS in under two minutes.
- [ ] **Step 5:** Run the full report. In the design document, replace the "quick check" section, trial included, with these results and update any starting value they disprove. In `README.md`, add how to run the report and tick only milestones that are complete.
- [ ] **Step 6:** Commit: `feat: complete stage 1 mechanics tests and results`

## Changed after the final review

An independent review found that some tests were too easy to pass. These changes replace what the tasks above say:

- **T2 and T4** also fail if the pointing error exceeds 0.2°. A stuck axis had shown almost no jitter.
- **T3** starts from three angles on each axis and runs 0.35 s past top speed where there is room. It had started where the encoder error is zero.
- **T6** also runs the darts, and adds control delay and encoder error. T6 and T7 use one start angle on each axis.
- **Balance limits** are added to the offsets in the parameter file. They had replaced them.
- **The controller** stops adding up error while its motor is at the torque limit.
- **The parameter file** is refused if a unit is wrong or an entry appears twice.

## Decisions made while building

| Decision | Why | If it is wrong |
|---|---|---|
| Elasto-plastic friction instead of the Dahl model | A loaded axis slowly drifted with Dahl | Small effect, because cogging dominates |
| Speed filter at 100 Hz instead of 200 | The motors buzzed about 40% more at 200. Approved by the project owner | One number in `turret.yaml` |
| T3 judged from the worst of three start angles, encoder error included | The design says "in every run" | T6's "Encoder error 0" row shows the dart alone |
| Control delay of 0 as the default | The plan had none, and no controller is chosen | Set `control_delay_s`, and see T6 for the effect |
| T2 and T4 allow at most 0.2° of error | Catches a stuck axis and leaves room for encoder error | One number in `turret.yaml` |
| T5 to T7 live in `studies.py`, and T7 stores only the worst value per combination | Keeps files and tables readable | Rerun with `--params` for details |
| The two-axis turret is its own parameter file | Makes its results repeatable | One extra file |

## Known small issues, not fixed

- Results are written only when every test has finished, so an error in a late test loses the earlier ones.
- T3 does not report coil torque, although the hardest darts reach the coils' limit.
- T5 rocks the mount by 0.05°. At 40 and 100 Hz that saturates the locked pan motor, which makes its result look better than it would for gentler rocking.
- T2's speeds of 5, 10 and 20°/s can miss the worst one. The review measured about 10% more jitter at 11°/s on tilt.
- A dart that starts exactly at the end of an axis's travel is accepted, although encoder error can push the axis into its stop.
- A fractional `encoder_bits` is accepted.
- The AS5048A check and the ±0.05° encoder trial have no stored results. Both can be repeated with `--params`.
- Controllers know the true inertia. With gains 40% too low, the review found clearly larger dart errors.

## Not in this plan

Stage 2 (Inventor and Simscape), the structural check and anything physical.
