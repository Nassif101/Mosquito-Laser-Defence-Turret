# Mechanics test results

Fine stage: **locked**, except where a test compares both states. Values used: [parameters.yaml](parameters.yaml).

## T1: Starting friction

**2 of 2 passed.** Limit for friction: 0.5 mN·m.

![Starting friction](t1.png)

| Axis | Friction (mN·m) | Gravity load (mN·m) | To start with cogging (mN·m) | Result |
|---|---|---|---|---|
| pan | 0.357 | 0.00 | 5.4 | pass |
| tilt | 0.349 | 0.88 | 5.4 | pass |

## T2: Jitter in slow sweeps

**4 of 6 passed.** Limit for jitter: 0.03°.

![Jitter in slow sweeps](t2.png)

| Axis | Speed (°/s) | Jitter (°) | Image rotation (°) | Result |
|---|---|---|---|---|
| pan | 5 | 0.0133 | 0.0000 | pass |
| pan | 10 | 0.0153 | 0.0000 | pass |
| pan | 20 | 0.0122 | 0.0000 | pass |
| tilt | 5 | 0.0331 | 0.0003 | **FAIL** |
| tilt | 10 | 0.0381 | 0.0006 | **FAIL** |
| tilt | 20 | 0.0294 | 0.0012 | pass |

## T3: Largest error in sudden darts

**12 of 14 passed.** Limit for largest error: 0.1°.

![Largest error in sudden darts](t3.png)

| Axis | Acceleration (°/s²) | Speed (°/s) | Payload (g) | Largest error (°) | Top speed (°/s) | Motor torque (mN·m) | Result |
|---|---|---|---|---|---|---|---|
| pan | 286 | 57 | 200 | 0.035 | 58.2 | 49.3 | pass |
| pan | 286 | 57 | 400 | 0.035 | 58.1 | 54.7 | pass |
| pan | 600 | 120 | 200 | 0.061 | 121.7 | 58.9 | pass |
| pan | 600 | 120 | 400 | 0.061 | 121.6 | 60.0 | pass |
| pan | 2000 | 120 | 200 | 0.442 | 153.2 | 60.0 | **FAIL** |
| pan | 2000 | 120 | 400 | 0.993 | 174.7 | 60.0 | **FAIL** |
| pan | 600 | 240 | 200 | 0.073 | 241.9 | 58.9 | pass |
| pan | 600 | 240 | 400 | 0.073 | 241.9 | 60.0 | pass |
| tilt | 286 | 57 | 200 | 0.077 | 59.7 | 20.6 | pass |
| tilt | 286 | 57 | 400 | 0.068 | 59.1 | 27.5 | pass |
| tilt | 600 | 120 | 200 | 0.067 | 121.9 | 22.5 | pass |
| tilt | 600 | 120 | 400 | 0.058 | 121.7 | 29.1 | pass |
| tilt | 2000 | 120 | 200 | 0.091 | 125.8 | 37.9 | pass |
| tilt | 2000 | 120 | 400 | 0.089 | 125.6 | 49.3 | pass |
