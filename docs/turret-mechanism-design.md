# Turret mechanism: requirements and design

**Status:** approved for simulation stage 1, following the [simulation plan](turret-simulation-plan.md). Nothing here has been built or fully simulated yet.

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

The numbers are starting values for simulation. They will be revised once there are test results.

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

## What a quick check showed

A throwaway one-axis model was run with the parameters above and 0.5 mN·m of friction. It ignores parts bending, bearing wobble, controller delay and interaction between axes. Read it as "worth pursuing", not as proof.

**Largest jitter in slow sweeps (5, 10 and 20°/s)**

| Coarse controller | Cogging | Fine stage locked | Fine stage active |
|---|---|---|---|
| 10 Hz | 5 mN·m | 0.057° | 0.006° |
| 20 Hz | 5 mN·m | 0.014° | 0.005° |
| 20 Hz | 20 mN·m | 0.057° | 0.007° |

**Largest error in sudden darts from rest, 20 Hz coarse controller**

| Dart | Locked | Active | Fine travel used |
|---|---|---|---|
| 286°/s² up to 57°/s (5 m/s² at 1 m) | 0.02° | 0.01° | 0.02° |
| 600°/s² up to 120°/s | 0.03° | 0.02° | 0.03° |
| 2000°/s² up to 120°/s | 0.52° | 0.04° | 0.58° |
| Same, 400 g payload | 1.22° | 0.06° | 1.50° |

What this means for the design:

1. **On pan, a good coarse stage may be enough for slow sweeps.** With a 20 Hz controller it meets R7 alone until cogging passes about 10 mN·m. With a 10 Hz controller, the limit is about 3 mN·m. Tilt is different, as the trial below shows.
2. **The fine stage helps most in hard darts,** where the coarse motor runs out of torque. It also gives margin against cogging and a slower controller.
3. **The encoder matters as much as the bearings.** The AS5048A often fitted to gimbal motors is rated at 0.06° rms noise and ±0.8° error. No controller settings tried with it met R7, even with the fine stage active.
4. **Balance is critical.** Without correction from the coils, 1 mm of imbalance makes the fine stage sag by about 0.8°.
5. **Slow turning can excite the flexures.** At about 5°/s, cogging repeats about 4 times a second, close to the fine stage's natural frequency. The controller or added damping must suppress this.
6. **Looking up reduces what fine yaw can fix.** At 60° of tilt, part of any pan error becomes rotation of the image, which this fine stage cannot correct. It does not move the centre of the view.

### What a four-axis trial added

A throwaway MuJoCo model with all four axes was run while writing the simulation plan. The planned tests will replace these numbers.

| Largest jitter in slow sweeps, 5 mN·m of cogging | Fine stage locked | Fine stage active |
|---|---|---|
| Pan | 0.015° | 0.005° |
| Tilt | **0.038°, over the limit** | 0.006° |

- **Tilt needs the fine stage more than pan does.** It has about a third of pan's inertia, so the same cogging disturbs it more. Alone, it meets R7 only below about 4 mN·m of cogging.
- **The hardest dart is borderline with a 400 g payload.** The error ranged from 0.09° to 0.13° over six runs with different sensor noise, against T3's limit of 0.1°.
- **The turret cannot feel its own mount move.** Every sensor measures relative to the mount, so slow rocking of the wall or post reaches the camera in full, with or without the fine stage. Rocking at about 20 Hz is amplified by 1.3. This makes a stiff mount, a motion sensor on the payload, or correction from the camera image necessary later.

## Mechanics tests

| Test | What it does | Passes when |
|---|---|---|
| T1 Starting friction | Balances gravity, then slowly raises torque on each coarse axis until it moves, once in each direction | R8 is met |
| T2 Slow sweeps | Turns each coarse axis at 5, 10 and 20°/s | R7 is met |
| T3 Darts | Repeats the three darts above at 200 g and 400 g, plus a pan run at 600°/s² up to 240°/s | R6 is reached, the fine stage stays off its stops, and the error stays below 0.1° in every run |
| T4 Imbalance | Shifts the payload by 0 to 1 mm at several tilt angles | R7 is met within the limits in R9 |
| T5 Vibration | Shakes the mount from 1 to 100 Hz | Recorded only. The limit is set from the results |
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
2. **Mount movement.** Should the payload carry a small motion sensor (gyro) so the turret can cancel rocking of the wall or post? Proposal: decide after T5.
3. **Payload.** No camera or lens has been chosen, so 200 g and 100 × 50 × 50 mm stay as assumptions. The 400 g tests cover a heavier choice.

## Left to the builder

File formats, code structure, controller tuning within the bandwidths above, exact part shapes and the order of the tests.

## Sources

- [NHBB: starting torque of instrument bearings](https://www.nhbb.com/knowledge-center/engineering-reference/miniature-instrument-bearings/starting-and-running-torque)
- [iFlight GM3506 gimbal motor with encoder](https://iflight-rc.eu/en-de/products/ipower-gm3506-gimbal-motor-w-encoder), an example for typical values and not a parts choice
- [AS5048A datasheet](https://cdn.sparkfun.com/assets/e/d/e/1/d/AS5048_DS000298_4-00.pdf) and [MT6835 datasheet](https://uploadcdn.oneyac.com/attachments/files/brand_pdf/magntek/79/27/MagnTek-MT6835.pdf): encoder noise and error
- [MathWorks: supported Inventor versions](https://www.mathworks.com/help/smlink/ug/installing-and-linking-simmechanics-link-software.html)
