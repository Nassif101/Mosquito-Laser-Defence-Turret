# Mechanics test results

Fine stage: **active**. Values used: [parameters.yaml](parameters.yaml).

## T2: Jitter in slow sweeps

**6 of 6 passed.** Limit for jitter: 0.03°.

![Jitter in slow sweeps](t2.png)

| Axis | Speed (°/s) | Jitter (°) | Image rotation (°) | Fine travel used (°) | Result |
|---|---|---|---|---|---|
| pan | 5 | 0.0060 | 0.0000 | 0.013 | pass |
| pan | 10 | 0.0058 | 0.0000 | 0.015 | pass |
| pan | 20 | 0.0060 | 0.0000 | 0.024 | pass |
| tilt | 5 | 0.0067 | 0.0003 | 0.030 | pass |
| tilt | 10 | 0.0072 | 0.0006 | 0.034 | pass |
| tilt | 20 | 0.0067 | 0.0012 | 0.030 | pass |

## T3: Largest error in sudden darts

**14 of 14 passed.** Limit for largest error: 0.1°.

![Largest error in sudden darts](t3.png)

| Axis | Acceleration (°/s²) | Speed (°/s) | Payload (g) | Largest error (°) | Top speed (°/s) | Motor torque (mN·m) | Fine travel used (°) | Result |
|---|---|---|---|---|---|---|---|---|
| pan | 286 | 57 | 200 | 0.036 | 58.1 | 48.9 | 0.014 | pass |
| pan | 286 | 57 | 400 | 0.036 | 58.1 | 54.8 | 0.013 | pass |
| pan | 600 | 120 | 200 | 0.063 | 121.7 | 59.1 | 0.020 | pass |
| pan | 600 | 120 | 400 | 0.063 | 121.7 | 60.0 | 0.020 | pass |
| pan | 2000 | 120 | 200 | 0.050 | 160.1 | 60.0 | 0.519 | pass |
| pan | 2000 | 120 | 400 | 0.080 | 193.8 | 60.0 | 1.368 | pass |
| pan | 600 | 240 | 200 | 0.073 | 241.9 | 59.1 | 0.020 | pass |
| pan | 600 | 240 | 400 | 0.073 | 241.9 | 60.0 | 0.020 | pass |
| tilt | 286 | 57 | 200 | 0.052 | 60.1 | 22.5 | 0.034 | pass |
| tilt | 286 | 57 | 400 | 0.052 | 59.5 | 29.3 | 0.026 | pass |
| tilt | 600 | 120 | 200 | 0.052 | 123.1 | 24.6 | 0.031 | pass |
| tilt | 600 | 120 | 400 | 0.052 | 123.7 | 33.9 | 0.026 | pass |
| tilt | 2000 | 120 | 200 | 0.077 | 127.0 | 39.4 | 0.031 | pass |
| tilt | 2000 | 120 | 400 | 0.080 | 128.2 | 50.6 | 0.026 | pass |

## T4: Jitter when off balance

**6 of 6 passed.** Limit for jitter: 0.03°.

![Jitter when off balance](t4.png)

| Axis | Tilt (°) | Off balance (mm) | Jitter (°) | Fine travel used (°) | Steady coil torque (mN·m) | Result |
|---|---|---|---|---|---|---|
| pan | -20 | 0 | 0.0055 | 0.031 | 0.07 | pass |
| pan | -20 | 0.2 | 0.0055 | 0.031 | 0.42 | pass |
| pan | -20 | 0.5 | 0.0055 | 0.030 | 0.98 | recorded |
| pan | -20 | 1.0 | 0.0055 | 0.028 | 1.90 | recorded |
| pan | 0 | 0 | 0.0058 | 0.015 | 0.07 | pass |
| pan | 0 | 0.2 | 0.0058 | 0.015 | 0.45 | pass |
| pan | 0 | 0.5 | 0.0058 | 0.015 | 1.03 | recorded |
| pan | 0 | 1.0 | 0.0058 | 0.015 | 2.02 | recorded |
| pan | 55 | 0 | 0.0048 | 0.024 | 0.07 | pass |
| pan | 55 | 0.2 | 0.0048 | 0.024 | 0.28 | pass |
| pan | 55 | 0.5 | 0.0048 | 0.024 | 0.62 | recorded |
| pan | 55 | 1.0 | 0.0048 | 0.024 | 1.18 | recorded |
