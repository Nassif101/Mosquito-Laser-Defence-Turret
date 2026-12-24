# Autonomous Small-Object Tracking Turret

A simulation-first mechatronics research project to design, validate, and integrate a two-axis camera tracking platform capable of autonomously following small, fast-moving objects. Mosquito-scale targets motivate the perception and motion challenges, but the primary outcome is a reproducible, safe, non-weaponized demonstration of closed-loop visual tracking.

> **Project status:** The turret mechanism has been through its first mechanics tests in simulation, using estimated weights and motor data. It turns smoothly enough, but does not yet pass every sudden dart. See the [design and results](docs/turret-mechanism-design.md) and the [next steps](docs/next-steps.md). There is no CAD model, tracking or hardware yet.
>
> **Scope boundary:** Development focuses on mechanical design, sensing, state estimation, and non-hazardous motion control. No autonomous firing, high-power laser aiming, or target-engagement subsystem is part of the development plan. A possible final demonstrator uses a camera-tracked coded cube and a Class 1/2 low-power visible reference spot with controlled conditions, or an entirely virtual marker.

## Objectives

1. Design a compact, rigid, low-friction two-degree-of-freedom pan-tilt mechanism.
2. Characterize motion through reproducible simulation: inertia, damping, breakaway friction, joint limits, acceleration, vibration sensitivity, tracking error, and settling time.
3. Develop independent motion control and visual perception subsystems with documented interfaces and tests.
4. Integrate closed-loop camera tracking in simulation and evaluate on reproducible trajectories and small-object datasets.
5. Keep the design modular enough for optional future hardware-in-the-loop validation.

**Success criterion:** The integrated simulator autonomously maintains a small moving object within a camera region of interest and reports tracking quality, latency, motion smoothness, and failure modes across a benchmark suite. Numerical performance thresholds will be established from requirements and baseline experiments rather than guessed in advance.

## Run the turret tests

Needs Python 3.12 or newer.

```bash
pip install -r requirements.txt
python -m evaluation.report --out evaluation/results/stage1   # all seven tests, under two minutes
python -m pytest                                              # checks the code itself
```

Every physical value is in [models/common/turret.yaml](models/common/turret.yaml). To try another design, copy that file, change it and pass it with `--params`, as in [two_axis.yaml](models/common/two_axis.yaml). To see the turret, write a model file and open it in MuJoCo's viewer:

```bash
python -m models.mujoco.build --out turret.xml
python -m mujoco.viewer --mjcf=turret.xml
```

## Development philosophy

- **Simulation first:** Each subsystem is independently testable before integration.
- **Requirements before components:** Do not select motors, bearings, encoders, or power electronics from an unvalidated bill of materials.
- **One physical definition:** Export consistent mass, inertia, joint axes, limits, and geometry to the simulation environments; document conversions and discrepancies.
- **Model credibility:** Distinguish geometry checks, rigid-body dynamics, structural FEA, and physical validation. Simulation assumptions and parameter uncertainty must be recorded.
- **Reproducibility:** Version configurations, scenarios, test inputs, plots, and benchmark results.
- **Safety by design:** All demonstrations are non-hazardous; hazardous laser emission and autonomous engagement are out of scope.

## Subsystems

### 1. Mechanical design and validation

**Primary tool:** Autodesk Inventor for parametric CAD, assemblies, material assignments, mass properties, and interference checks.

**Engineering simulation:** MATLAB/Simulink with Simscape Multibody for articulated rigid-body dynamics and actuator-model studies; separate FEA/modal analysis (e.g., Inventor Nastran if available) for structural stiffness, stress, and natural frequencies.

**Integrated simulation:** MuJoCo for fast, scripted rigid-body and motion-control experiments. MuJoCo is not a substitute for FEA.

**Deliverables:** parametric pan-tilt assembly; consistent frame definitions; mass/inertia and joint parameter specification; validation scenarios; plots documenting physical assumptions and sensitivity.

**Tests:** joint range and collision checks; angular step/sweep response; gravity loading; breakaway and running friction scenarios; resonance sensitivity; tracking error and settling behavior under parameter variation.

**Important interoperability note:** MathWorks' Simscape Multibody Link documentation currently lists Autodesk Inventor 2018–2021 as supported. Verify compatibility with the installed Inventor version; alternatively use compatible intermediate exports or recreate the simpler multibody model from measured CAD properties. Simscape's XML-based CAD import and MuJoCo's URDF/MJCF models are different formats, so exports must be checked rather than assumed lossless.

### 2. Motion control

**Tools:** Python for reference controller experiments and automated analysis; Simulink for detailed actuator-control studies when useful; MuJoCo for integrated closed-loop simulation.

**Scope:** safe joint-position and velocity tracking, smooth trajectory generation, saturation handling, controller stability, sensitivity to modeled friction and disturbances, simulated encoder noise, and timing effects.

**Deliverables:** independently testable controllers, interface contracts, benchmark scenarios, controller tuning records, test plots.

### 3. Camera, detection, and visual tracking

**Tools:** Python, OpenCV, and appropriate detection/tracking libraries. Initial tests use synthetic scenes, recorded video, and a coded cube or other benign moving target.

**Scope:** camera model and calibration, small-object detection, tracking and filtering, timestamp management, occlusion handling, frame rate and end-to-end latency measurement.

**Deliverables:** repeatable datasets and target trajectories, evaluation scripts, camera-to-platform transforms, detection/tracking accuracy and latency reports.

### 4. Integration and system evaluation

**Tools:** MuJoCo + Python as the initial simulation orchestrator, with Simscape retained as a higher-fidelity validation reference. ROS 2 is optional and should be introduced only if distributed modules or later hardware make it useful.

**Scope:** virtual camera -> perception -> target-state estimation -> non-hazardous orientation reference -> motion controller -> virtual pan/tilt plant -> feedback. Run scripted experiments over target speeds, distances, noise, occlusion, latency, and model uncertainty.

**Demonstrator:** autonomously keep a small moving object or QR/AprilTag cube in frame, with logged error and smoothness metrics. If a real optical pointer is ever used, it must be low-power, non-hazardous, separately supervised, and not directed toward people, animals, vehicles, or aircraft.

## Proposed software stack

| Layer | Preferred tools | Purpose |
| --- | --- | --- |
| CAD | Autodesk Inventor | Parts, assemblies, material properties |
| Multibody analysis | Simscape Multibody | Mechanical dynamics; optional integration with detailed motor models |
| Structural analysis | Suitable FEA / modal tool | Stress, stiffness, resonances |
| Integrated physics | MuJoCo | Fast repeatable articulated-body simulation |
| Controllers and evaluation | Python (NumPy, SciPy, Matplotlib, pytest) | Algorithms, parameter sweeps, automated results |
| Vision | OpenCV + appropriate tracking models | Camera calibration, detection, tracking |
| Middleware (later, optional) | ROS 2 | Modular interprocess / hardware communication |

### Model exchange and validation

1. Define the authoritative mechanical assembly in Inventor.
2. Export geometry, coordinate frames, material data, and mass/inertia parameters.
3. Import compatible CAD data into Simscape where supported, checking joints and constraints.
4. Build and validate an equivalent URDF/MJCF model for MuJoCo.
5. Compare joint free response and standardized actuator inputs against an analytical baseline and the Simscape model.
6. Store test parameters and comparison metrics. Record any disagreement and its likely modeling cause.

Do not assume that CAD import preserves friction, actuator physics, collision fidelity, or all assembly constraints.

## Provisional repository layout

```text
.
├── cad/                       # Inventor source assembly and export notes
├── models/
│   ├── common/                # Frames, mass/inertia specifications, parameters
│   ├── simscape/              # Simscape model and import scripts
│   └── mujoco/                # MJCF/URDF and associated meshes
├── control/                   # Joint control and motion profiles
├── perception/                # Camera and object tracking
├── simulation/                # Integrated simulation and scenarios
├── datasets/                  # Manifests; large datasets kept out of Git
├── evaluation/                # Benchmarks, plots, test results
├── tests/                     # Unit and integration tests
└── docs/                      # Requirements, architecture, decisions, validation
```

`cad/`, `models/simscape/`, `perception/` and `datasets/` are planned and do not exist yet.

## Development milestones

- [x] Establish simulation-first, subsystem-based project scope.
- [x] Document requirements, metrics, coordinate frames, and parameter assumptions.
- [ ] Build the first parametric camera-only pan-tilt Inventor assembly.
- [ ] Validate mass properties, assembly limits, and rigid-body model exchange.
- [ ] Establish basic dynamics test scenarios in Simscape and MuJoCo.
- [ ] Implement and benchmark motion-control subsystem.
- [ ] Implement and benchmark virtual camera and visual-tracking subsystem.
- [ ] Integrate tracking with pan/tilt closed-loop simulation.
- [ ] Complete benchmark report with uncertainties and reproducible configurations.
- [ ] Demonstrate benign small-object / coded-cube tracking.

## Earlier concept and deprecated components

The initial proposal included Raspberry Pi 5, an AI HAT+, a global-shutter camera, ESP32, servos, encoders, inertial sensing, and a high-power optical emitter. These are **historical ideas, not validated design decisions or a procurement list**. The high-power emitter and automated firing sequence are removed from the current project scope. Hardware choices will be revisited only if a safe physical prototype is pursued.

## References

- [Simscape Multibody CAD import](https://www.mathworks.com/help/sm/cad-import.html)
- [Simscape Multibody Link supported CAD versions](https://www.mathworks.com/help/sm/ug/installing-and-linking-simmechanics-link-software.html)
- [MuJoCo documentation](https://mujoco.readthedocs.io/)
- [OpenCV documentation](https://docs.opencv.org/)

## License

MIT License. See [LICENSE](LICENSE).
