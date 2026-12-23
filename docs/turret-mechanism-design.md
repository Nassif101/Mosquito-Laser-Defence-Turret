# Turret mechanism: requirements and design

**Status:** simulation stage 1 is complete, following the [simulation plan](turret-simulation-plan.md). The design meets its limits in simulation, but several inputs are still guesses. Nothing has been built.

This covers only the turret's mechanics. Motion planning, mosquito detection and tracking come later.

## Purpose

Design a two-axis turret that moves a camera and a low-power pointer smoothly enough to follow a mosquito in flight. It should have as little friction as possible, use parts a hobbyist can buy or make, and be a sound basis for an outdoor garden product.

The first goal is not a physical build. It is a simulated mechanism that we can run mechanics tests on and improve.

### In scope

- The pan, tilt and fine-pointing mechanism, its motors, sensors, bearings and flexures.
- A simulation model of it, and the mechanics tests listed below.
- Simple fixed controllers, only good enough to hold or move each axis during a test.

### Out of scope

- Motion planning, target prediction, detection and visual tracking.
- Any laser above Class 2, and any firing or target-engagement function.
- Buying parts or building hardware.
- Detailed housing, window, cooling and electronics design.

### What would make this a failure

- It is smooth only because friction, cogging or cable drag were left out of the model.
- It needs exotic parts or machining that a small product could not afford.

## Requirements

The numbers are starting values. Stage 1 gave no reason to change them.

| # | Requirement | Starting value |
|---|---|---|
| R1 | Payload | Camera, lens and Class 1/2 pointer: 200 g in a 100 × 50 × 50 mm box. Also tested at 400 g |
| R2 | Mounting | Fixed to a wall or post at the edge of a garden, with the pan axis vertical |
| R3 | Working distance | 1 to 5 m |
| R4 | Coarse travel | Pan ±135°, tilt −30° to +60° |
| R5 | Fine travel | ±3° on both fine axes, with hard stops |
| R6 | Top speed | 240°/s on pan, 120°/s on tilt |
| R7 | Smoothness | Line-of-sight jitter below 0.03° while turning at 5 to 20°/s |
| R8 | Starting friction | At most 0.5 mN·m of friction on each coarse axis, cable included. Cogging and gravity are measured separately. No sliding contact in the fine stage |
| R9 | Balance | Payload within 0.2 mm of the fine axes. Tilting assembly within 0.5 mm of the tilt axis |
| R10 | Weather | The whole turret sits in a sealed housing with a clear window, so no axis needs a rubbing seal |
| R11 | Sensing | Coarse encoder noise at most 0.003° rms, and error within ±0.07° after calibration |
| R12 | Buildable | Standard bearings, motors and sensors, spring-steel strip, and ordinary CNC or 3D-printed parts |

**Where 0.03° comes from:** it is one pixel on the original camera (3.45 µm pixels) with its 6 mm lens.

**Why pan is faster than tilt:** looking up at 60°, the pan axis must turn twice as fast to follow the same mosquito, about 115°/s for 1 m/s at 1 m. The 240°/s limit keeps a margin of about two.

**How jitter is measured:** take the direction the camera points, compare it with the commanded motion at steady speed, and remove the best straight line over each 0.5 s. The largest leftover is the jitter. Slower drift is left for camera tracking to correct later. Rotation about the camera's own axis is recorded separately.

## Design

A coarse stage makes the large moves. A small fine stage inside it corrects what the coarse stage gets wrong, using parts that bend instead of slide.

![Turret layout](images/turret-layout.svg)

| # | Part | Role |
|---|---|---|
| 1 | Wall mount | Holds the turret still |
| 2 | Pan motor | Gearless gimbal motor with a hollow shaft, on a preloaded pair of ball bearings. The cable runs through the shaft |
| 3 | Fork | Carries the tilt axis on two arms |
| 4 | Tilt motor | Gearless gimbal motor on one arm, with a ball bearing on the other |
| 5 | Cradle | Frame that tilts and carries the fine stage |
| 6 | Ring | Joins the two fine axes, so the payload can turn slightly both ways |
| 7 | Flexures | Crossed spring-steel strips. The top and bottom pair allows fine yaw, the left and right pair allows fine pitch |
| 8 | Payload | Camera and pointer fixed side by side, with small screws to adjust balance |
| 9 | Housing | Sealed cover with a clear window |
| 10 | Coils | Four coils fixed to the cradle: left and right for yaw, top and bottom for pitch |
| 11 | Magnets | Mounted on the payload and pushed by the coils without contact |
| 12 | Fine angle sensors | Measure the payload's angle relative to the cradle without contact |

All four axes meet at the payload's balance point, so gravity has almost nothing to pull on. The coils stay on the cradle, so only the camera and pointer wires cross the flexures.

### Starting parameters

These are estimates to be replaced by CAD values or datasheets.

| Item | Value | Basis |
|---|---|---|
| Payload inertia, each fine axis | 2.1 × 10⁻⁴ kg·m² (4.2 × 10⁻⁴ at 400 g) | Uniform box |
| Moving masses besides the payload | Ring and magnets 60 g, cradle and coils 100 g, tilt motor 70 g, fork 120 g | Rough estimate |
| Coarse inertia without payload | Pan 1.5 × 10⁻³, tilt 0.4 × 10⁻³ kg·m² | From those masses |
| Added fine yaw inertia from the ring | 0.6 × 10⁻⁴ kg·m² | From those masses |
| Flexure strips | 0.15 × 10 × 15 mm, two crossed strips at each pivot | Standard strip thickness |
| Fine stage stiffness | 0.14 N·m/rad per axis | Strip bending formula |
| Fine stage natural frequency | About 4 Hz (3 Hz at 400 g) | From the two values above |
| Strip stress at ±3° | About 50 MPa | Low for spring steel |
| Fine drive torque | 20 mN·m peak per axis | Covers the fastest dart tested below |
| Coarse motor torque | 60 mN·m peak | Low end of listed ratings for a typical gimbal motor |
| Coarse controller speed | 20 Hz bandwidth, no cogging compensation | **Assumed.** Also tested at 10 and 30 Hz |
| Fine controller speed | 30 Hz bandwidth | **Assumed** |
| Smoothing of measured speed | 100 Hz filter | **Assumed.** At 200 Hz, sensor noise made the motors buzz |
| Bearing starting torque | 0.13 mN·m per pair | Upper limit for quarter-inch instrument bearings at a 400 g load |
| Cogging | 5 mN·m, 264 cycles per turn, tested from 0 to 20 | **Assumed.** No published figure found |
| Cable drag on each coarse axis | 0.2 mN·m | **Assumed** |
| Cable drag across the fine stage | 0.5 mN·m, tested from 0 to 2 | **Assumed** |
| Coarse encoder | 21-bit, 0.003° rms noise, ±0.07° error | MT6835 class: datasheet noise is 0.0015° rms, doubled here |
| Fine sensor noise | 0.002° | **Assumed** |

### Coordinate frames

- Right-handed, with the origin where the axes meet: X points out into the garden, Y left and Z up.
- `pan` is positive turning left. `tilt` is positive looking up, which makes it a rotation about −Y.
- `fine_yaw` and `fine_pitch` use the same directions, measured from the cradle.
- All axes are zero when the camera looks level along X.

## Results of simulation stage 1

With the fine stage active, every judged test passes. The full tables are in [evaluation/results/stage1](../evaluation/results/stage1/summary.md), and the main motors alone are in [main-motors](../evaluation/results/main-motors/summary.md).

| Worst result | Limit | Main motors only | With fine stage |
|---|---|---|---|
| T1 starting friction | 0.5 mN·m | 0.36 mN·m | Same motors |
| T2 jitter, pan | 0.03° | 0.015° | 0.006° |
| T2 jitter, tilt | 0.03° | **0.038°, fails** | 0.007° |
| T3 dart error, pan | 0.1° | **0.99°, fails** | 0.080° |
| T3 dart error, tilt | 0.1° | 0.091° | 0.080° |
| T4 jitter when off balance | 0.03° | Not run | 0.006° |

T1 mostly confirms that the simulation gives back the friction put into it.

What this means for the design:

1. **Cogging matters far more than friction.** Halving or tripling the friction hardly changed any jitter result. A separate check that wove 3° back and forth agreed. The planned bearings are good enough, so effort belongs in low-cogging motors.
2. **The fine stage works, and it forgives bad guesses.** Jitter stays below 0.015° even with 20 mN·m of cogging, stiff cables, triple friction and a 400 g payload together. Alone, the main motors reach the limit at about 11 mN·m of cogging on pan and 4 on tilt.
3. **The fine stage may not be necessary.** See the next section.
4. **Nothing in the turret stops the mount's own rocking.** Below 4 Hz the camera moves as much as the wall or post does. Between 10 and 40 Hz it can move up to 1.4 times as much, with or without the fine stage. The sensors only measure relative to the mount, so they cannot see this.
5. **Balance is easier than expected.** At 1 mm off balance, the coils work steadily at 2 of their 20 mN·m and jitter does not change. R9 still saves power and heat.
6. **The encoder matters.** An earlier one-axis check found that the AS5048A often fitted to gimbal motors is too noisy to meet R7 at any controller setting tried.

### A simpler turret could be enough

A trial gave the main motors twice the torque (120 mN·m) and a 30 Hz controller, with the fine stage locked. It [passed all 20 sweeps and darts](../evaluation/results/stronger-motors/summary.md).

| | Two axes, stronger motors | Four axes, with fine stage |
|---|---|---|
| Worst jitter | 0.017°, or about 0.024° once the fine stage's weight is removed | 0.007° |
| Cogging it tolerates on tilt | Between 5 and 8 mN·m | More than 20 mN·m |
| Parts | Two motors | Two motors, flexures, coils, magnets and two more sensors |

The assumed cogging is 5 mN·m, so the simpler turret passes only if that guess is about right. A stronger motor may also cog more. Tilt peaked at 62 mN·m, so only pan really needs the extra torque.

### What the simulation leaves out

- Parts are perfectly rigid. Real ones bend, and that may limit how fast the controllers can be.
- Controllers react after at most 0.4 ms. Real electronics may add more delay.
- Bearings do not wobble.
- Cogging, cable drag, controller speeds and most weights are estimates.

## Mechanics tests

| Test | What it does | Passes when |
|---|---|---|
| T1 Starting friction | Balances gravity, then slowly raises torque on each coarse axis until it moves, once in each direction | R8 is met |
| T2 Slow sweeps | Turns each coarse axis at 5, 10 and 20°/s | R7 is met |
| T3 Darts | Darts from rest at 286°/s² to 57°/s (5 m/s² at 1 m), 600°/s² to 120°/s and 2000°/s² to 120°/s, at 200 g and 400 g. Adds a pan run at 600°/s² to 240°/s | R6 is reached, the fine stage stays off its stops, and the error stays below 0.1° in every run |
| T4 Imbalance | Shifts the payload by 0 to 1 mm at several tilt angles | R7 is met within the limits in R9 |
| T5 Vibration | Shakes the mount from 1 to 100 Hz while holding still | Recorded only |
| T6 Variation | Repeats T2 with changed cogging, cable drag, payload and 0.5 to 3 times the friction | The limits of R7 are mapped |
| T7 Stage comparison | Repeats T2 and T3 with the fine stage locked, with cogging set to zero, and with 10, 20 and 30 Hz coarse controllers | Recorded. Shows whether the fine stage is worth its complexity |

Three times normal friction stands in for cold, stiff grease outdoors.

The rigid-body model cannot show parts bending. A separate structural check in Inventor should confirm that the fork and cradle's first natural frequency is above 100 Hz.

## Simulation approach

One parameter file feeds every model, so results stay comparable.

**Stage 1, open tools.** Python and MuJoCo with simple shapes, covering T1 to T7. The coarse stage is tested first with the fine stage locked, and then the fine stage is released. MuJoCo softens dry friction, so Python applies friction, cogging and cable drag as explicit torques instead. A separate one-axis model without MuJoCo checks the result.

**Stage 2, on a computer with Inventor and MATLAB.** Inventor supplies real masses and inertias and runs the structural check. Simscape repeats T1 to T3 as a cross-check. The Simscape link supports Inventor only up to 2021. A newer version needs a STEP export with the joints entered by hand.

## Approaches considered

| Approach | Trade-off | Outcome |
|---|---|---|
| A. Gimbal motors on ball bearings | Cheapest and simplest, but limited by cogging | Kept as the coarse stage |
| B. Slotless motors on ball bearings | No cogging, but likely more expensive and needs precise housings | Kept as a comparison in T7 |
| **C. Two-stage, coarse plus flexure** | Smoothest, but has four axes and tight balance needs | **Chosen** |

Within C, the fine stage could instead move a small steering mirror. That would be lighter and faster, but the camera would have to look through the mirror, and the optics would need careful alignment. Moving the whole payload is simpler and keeps the camera and pointer locked together.

Air bearings were ruled out because they need a constant clean air supply. Gears and belts add friction and play.

## Open questions

1. **Flexure style.** Crossed steel strips are cheap and easy to change. A one-piece machined flexure has no clamps to slip or misalign, but every change means a new part. Both are modelled the same way, as a hinge with stiffness and damping, so this does not hold up the simulation. Proposal: strips first.
2. **Mount movement.** T5 shows that the turret cannot cancel rocking of the wall or post by itself. Proposal: require a stiff mount, and add a small motion sensor (gyro) to the payload when motion control is designed.
3. **Payload.** No camera or lens has been chosen, so 200 g and 100 × 50 × 50 mm stay as assumptions. The 400 g tests cover a heavier choice.

4. **Two axes or four.** The simpler turret passes only if cogging is about 5 mN·m or less on tilt. Proposal: draw the two-axis version first, with room for the fine stage, and decide once a real motor's cogging is known.

## Left to the builder

File formats, code structure, controller tuning within the bandwidths above, exact part shapes and the order of the tests.

## Sources

- [NHBB: starting torque of instrument bearings](https://www.nhbb.com/knowledge-center/engineering-reference/miniature-instrument-bearings/starting-and-running-torque)
- [iFlight GM3506 gimbal motor with encoder](https://iflight-rc.eu/en-de/products/ipower-gm3506-gimbal-motor-w-encoder), an example for typical values and not a parts choice
- [AS5048A datasheet](https://cdn.sparkfun.com/assets/e/d/e/1/d/AS5048_DS000298_4-00.pdf) and [MT6835 datasheet](https://uploadcdn.oneyac.com/attachments/files/brand_pdf/magntek/79/27/MagnTek-MT6835.pdf): encoder noise and error
- [MathWorks: supported Inventor versions](https://www.mathworks.com/help/smlink/ug/installing-and-linking-simmechanics-link-software.html)
