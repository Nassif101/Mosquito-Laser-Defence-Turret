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

| Axis | Speed (°/s) | Jitter (°) | Largest error (°) | Image rotation (°) | Motor torque ripple (mN·m) | Result |
|---|---|---|---|---|---|---|
| pan | 5 | 0.0133 | 0.028 | 0.0000 | 13.1 | pass |
| pan | 10 | 0.0153 | 0.045 | 0.0000 | 13.1 | pass |
| pan | 20 | 0.0122 | 0.069 | 0.0000 | 13.4 | pass |
| tilt | 5 | 0.0331 | 0.044 | 0.0003 | 5.7 | **FAIL** |
| tilt | 10 | 0.0381 | 0.065 | 0.0006 | 6.0 | **FAIL** |
| tilt | 20 | 0.0294 | 0.087 | 0.0012 | 6.4 | pass |

## T3: Largest error in sudden darts

**8 of 14 passed.** Limit for largest error: 0.1°.

![Largest error in sudden darts](t3.png)

| Axis | Acceleration (°/s²) | Speed (°/s) | Payload (g) | Largest error (°) | Worst start (°) | Top speed (°/s) | Motor torque (mN·m) | Result |
|---|---|---|---|---|---|---|---|---|
| pan | 286 | 57 | 200 | 0.088 | 45 | 58.2 | 60.0 | pass |
| pan | 286 | 57 | 400 | 0.087 | 45 | 58.1 | 60.0 | pass |
| pan | 600 | 120 | 200 | 0.098 | 45 | 121.7 | 60.0 | pass |
| pan | 600 | 120 | 400 | 0.097 | 45 | 121.6 | 60.0 | pass |
| pan | 2000 | 120 | 200 | 0.488 | 45 | 141.4 | 60.0 | **FAIL** |
| pan | 2000 | 120 | 400 | 0.877 | 45 | 155.0 | 60.0 | **FAIL** |
| pan | 600 | 240 | 200 | 0.098 | 45 | 241.1 | 60.0 | pass |
| pan | 600 | 240 | 400 | 0.097 | 45 | 241.1 | 60.0 | pass |
| tilt | 286 | 57 | 200 | 0.097 | 30 | 59.5 | 21.5 | pass |
| tilt | 286 | 57 | 400 | 0.090 | 30 | 59.0 | 29.1 | pass |
| tilt | 600 | 120 | 200 | 0.108 | 30 | 122.0 | 24.4 | **FAIL** |
| tilt | 600 | 120 | 400 | 0.100 | 30 | 121.7 | 30.9 | **FAIL** |
| tilt | 2000 | 120 | 200 | 0.158 | 30 | 126.7 | 42.7 | **FAIL** |
| tilt | 2000 | 120 | 400 | 0.152 | 30 | 126.5 | 55.3 | **FAIL** |
