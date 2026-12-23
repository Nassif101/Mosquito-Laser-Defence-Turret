# Mechanics test results

Fine stage: **locked**, except where a test compares both states. Values used: [parameters.yaml](parameters.yaml).

## T2: Jitter in slow sweeps

**6 of 6 passed.** Limit for jitter: 0.03°.

![Jitter in slow sweeps](t2.png)

| Axis | Speed (°/s) | Jitter (°) | Image rotation (°) | Result |
|---|---|---|---|---|
| pan | 5 | 0.0075 | 0.0000 | pass |
| pan | 10 | 0.0085 | 0.0000 | pass |
| pan | 20 | 0.0084 | 0.0000 | pass |
| tilt | 5 | 0.0137 | 0.0005 | pass |
| tilt | 10 | 0.0174 | 0.0009 | pass |
| tilt | 20 | 0.0167 | 0.0018 | pass |

## T3: Largest error in sudden darts

**14 of 14 passed.** Limit for largest error: 0.1°.

![Largest error in sudden darts](t3.png)

| Axis | Acceleration (°/s²) | Speed (°/s) | Payload (g) | Largest error (°) | Top speed (°/s) | Motor torque (mN·m) | Result |
|---|---|---|---|---|---|---|---|
| pan | 286 | 57 | 200 | 0.038 | 58.3 | 78.9 | pass |
| pan | 286 | 57 | 400 | 0.038 | 58.2 | 88.6 | pass |
| pan | 600 | 120 | 200 | 0.063 | 121.3 | 86.9 | pass |
| pan | 600 | 120 | 400 | 0.063 | 121.3 | 97.5 | pass |
| pan | 2000 | 120 | 200 | 0.050 | 123.7 | 120.0 | pass |
| pan | 2000 | 120 | 400 | 0.050 | 123.7 | 120.0 | pass |
| pan | 600 | 240 | 200 | 0.074 | 241.4 | 86.9 | pass |
| pan | 600 | 240 | 400 | 0.074 | 241.4 | 97.5 | pass |
| tilt | 286 | 57 | 200 | 0.059 | 59.6 | 36.4 | pass |
| tilt | 286 | 57 | 400 | 0.056 | 59.1 | 48.8 | pass |
| tilt | 600 | 120 | 200 | 0.058 | 121.5 | 36.4 | pass |
| tilt | 600 | 120 | 400 | 0.054 | 121.2 | 48.8 | pass |
| tilt | 2000 | 120 | 200 | 0.060 | 122.6 | 47.6 | pass |
| tilt | 2000 | 120 | 400 | 0.060 | 122.7 | 61.9 | pass |
