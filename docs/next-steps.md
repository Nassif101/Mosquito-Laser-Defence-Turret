# Next steps

**Paused in December 2026**, until work continues on a Windows computer with Inventor and MATLAB.

Stage 1, the simulation in Python and MuJoCo, is finished. Stage 2, Inventor and then Simscape, has not started. Nothing is being built physically.

All the work is on the branch `turret-simulation`. It is **not merged into `main`** and has no pull request yet.

## Where things stand

| | Four axes, with fine stage | Two axes, stronger motors |
|---|---|---|
| Worst jitter in slow turns (limit 0.03°) | 0.007° | 0.024° |
| Sudden darts passed | 10 of 14 | 13 of 14 |
| Largest dart error (limit 0.1°) | 0.154° | 0.101° |
| Tilt motor cogging it can take | More than 20 mN·m | About 6.5 mN·m |

These depend on guesses, above all 5 mN·m of cogging and the weights. The [design document](turret-mechanism-design.md) has the full results and what they mean.

## 1. Set up on Windows

Needs Git and Python 3.12 or newer. In PowerShell, inside a clone of this repository:

```powershell
git fetch origin
git switch turret-simulation
py -m venv .venv
.venv\Scripts\python -m pip install -r requirements.txt
.venv\Scripts\python -m pytest
```

All tests should pass. They took about a minute and a half on four cores in the cloud. They have not been run on Windows yet.

To look at the turret in 3D:

```powershell
.venv\Scripts\python -m models.mujoco.build --out turret.xml
.venv\Scripts\python -m mujoco.viewer --mjcf=turret.xml
```

## 2. Make two decisions

Neither is decided yet.

1. **Which version to draw first?** Suggestion: two axes, with room left for the fine stage. It has fewer parts and handles darts better. The catch is that it is less smooth, and it fails if a real motor cogs too much.
2. **Tighten the angle sensor requirement (R11) from ±0.07° to ±0.05°?** Suggestion: yes. In a quick trial the two-axis version then passed all 14 darts, and the four-axis one 12. It means better calibration or a better sensor. The alternative is to judge darts only by the error the dart itself adds, and leave the slow part to camera tracking later.

## 3. Draw the turret in Inventor

Use the axes of the simulation: X out to the garden, Y left, Z up, with the origin where the pan and tilt axes cross. The [layout drawing](images/turret-layout.svg) shows the parts.

Then put Inventor's numbers into [turret.yaml](../models/common/turret.yaml) for four axes, or [two_axis.yaml](../models/common/two_axis.yaml) for two:

| Part | Entries | What to read from Inventor |
|---|---|---|
| Fork, with the tilt motor and the turning part of the pan motor | `fork_mass_kg`, `fork_inertia` | Mass, and inertia about the pan axis |
| Cradle, with the turning part of the tilt motor | `cradle_mass_kg`, `cradle_inertia` | Mass, and inertia about the tilt axis |
| Cradle | `cradle_offset_m` | Its balance point, measured from the origin |
| Ring, four axes only | `ring_mass_kg`, `ring_inertia` | Mass, and inertia about the fine yaw axis |
| Camera, lens and pointer | `payload_mass_kg`, `payload_size_m`, `payload_offset_m` | Mass, outer size and balance point |

Watch out for these:

- **Units.** The files use kg, m and kg·m². Inventor often shows mm and kg·mm², and 1 kg·mm² is 0.000001 kg·m². A wrong `unit` entry is refused, but a wrong number is not.
- **Balance.** Enter the offset as drawn. The tests add the allowed error on top.
- **One inertia per part.** The simulation uses the same inertia about every axis of a part, and treats the payload as a solid box. If Inventor shows a big difference between axes, extend `params.py` and `build.py` first.
- **Update `basis`** to say the number came from Inventor.

Also run the structural check: the first natural frequency of the fork and cradle should be above 100 Hz. The simulation assumes perfectly stiff parts and cannot show this.

## 4. Run the tests again with the real numbers

```powershell
.venv\Scripts\python -m evaluation.report --params models/common/two_axis.yaml --fine locked --tests T1,T2,T3,T6 --out evaluation/results/two-axis-cad
```

For four axes, use `turret.yaml`, leave out `--fine` and `--tests`, and choose another results folder.

## 5. Check against Simscape

Simscape repeats T1 to T3 as a second opinion on MuJoCo. Nothing has been written for it yet.

The direct Inventor link supports versions only up to 2021. With a newer one, export a STEP file and enter the joints by hand. Friction, cogging and sensor noise must be added in Simscape too, with the same values.

## Things to find out along the way

- **The cogging of a real gimbal motor.** This decides whether two axes are enough. No published figure was found, so it may need a supplier's answer.
- **A camera and lens.** The payload is still assumed to be 200 g and 100 × 50 × 50 mm.
- **How fast a real motor controller reacts.** A delay near 1 ms is fine for smooth turning, but 2 ms is too slow for the two-axis version.

## Later, not now

- Motion control, including a small motion sensor to cancel rocking of the wall or post.
- Detecting and tracking mosquitoes with the camera.
- The [small known issues](turret-simulation-plan.md#known-small-issues-not-fixed) in the simulation.

The payload stays a camera and a low-power Class 1 or 2 pointer.
