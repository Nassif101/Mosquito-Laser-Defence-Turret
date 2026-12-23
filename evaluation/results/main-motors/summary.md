# Mechanics test results

Fine stage: **locked**. Values used: [parameters.yaml](parameters.yaml).

## T1: Starting friction

**2 of 2 passed.** Limit for friction: 0.5 mN·m.

![Starting friction](t1.png)

| Axis | Friction (mN·m) | Gravity load (mN·m) | To start with cogging (mN·m) | Result |
|---|---|---|---|---|
| pan | 0.357 | 0.00 | 5.4 | pass |
| tilt | 0.349 | 0.88 | 5.4 | pass |

## T2: Jitter in slow sweeps

**3 of 6 passed.** Limit for jitter: 0.03°.

![Jitter in slow sweeps](t2.png)

| Axis | Speed (°/s) | Jitter (°) | Image rotation (°) | Result |
|---|---|---|---|---|
| pan | 5 | 0.0132 | 0.0000 | pass |
| pan | 10 | 0.0157 | 0.0000 | pass |
| pan | 20 | 0.0126 | 0.0000 | pass |
| tilt | 5 | 0.0330 | 0.0003 | **FAIL** |
| tilt | 10 | 0.0390 | 0.0006 | **FAIL** |
| tilt | 20 | 0.0303 | 0.0012 | **FAIL** |

## T3: Largest error in sudden darts

**10 of 14 passed.** Limit for largest error: 0.1°.

![Largest error in sudden darts](t3.png)

| Axis | Acceleration (°/s²) | Speed (°/s) | Payload (g) | Largest error (°) | Top speed (°/s) | Motor torque (mN·m) | Result |
|---|---|---|---|---|---|---|---|
| pan | 286 | 57 | 200 | 0.035 | 58.2 | 60.0 | pass |
| pan | 286 | 57 | 400 | 0.035 | 58.2 | 60.0 | pass |
| pan | 600 | 120 | 200 | 0.061 | 121.8 | 60.0 | pass |
| pan | 600 | 120 | 400 | 0.061 | 121.8 | 60.0 | pass |
| pan | 2000 | 120 | 200 | 0.517 | 156.9 | 60.0 | **FAIL** |
| pan | 2000 | 120 | 400 | 1.164 | 175.9 | 60.0 | **FAIL** |
| pan | 600 | 240 | 200 | 0.073 | 242.2 | 60.0 | pass |
| pan | 600 | 240 | 400 | 0.072 | 242.1 | 60.0 | pass |
| tilt | 286 | 57 | 200 | 0.077 | 59.6 | 30.2 | pass |
| tilt | 286 | 57 | 400 | 0.067 | 59.1 | 40.0 | pass |
| tilt | 600 | 120 | 200 | 0.064 | 122.1 | 30.8 | pass |
| tilt | 600 | 120 | 400 | 0.054 | 121.9 | 41.1 | pass |
| tilt | 2000 | 120 | 200 | 0.104 | 126.9 | 42.6 | **FAIL** |
| tilt | 2000 | 120 | 400 | 0.102 | 126.8 | 56.6 | **FAIL** |
