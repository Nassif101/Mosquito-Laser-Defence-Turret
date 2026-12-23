# Mechanics test results

Fine stage: **locked**, except where a test compares both states. Values used: [parameters.yaml](parameters.yaml).

## T1: Starting friction

**2 of 2 passed.** Limit for friction: 0.5 mN·m.

![Starting friction](t1.png)

| Axis | Friction (mN·m) | Gravity load (mN·m) | To start with cogging (mN·m) | Result |
|---|---|---|---|---|
| pan | 0.356 | 0.00 | 5.4 | pass |
| tilt | 0.347 | 0.69 | 5.4 | pass |

## T2: Jitter in slow sweeps

**6 of 6 passed.** Limit for jitter: 0.03°.

![Jitter in slow sweeps](t2.png)

| Axis | Speed (°/s) | Jitter (°) | Largest error (°) | Image rotation (°) | Motor torque ripple (mN·m) | Result |
|---|---|---|---|---|---|---|
| pan | 5 | 0.0079 | 0.023 | 0.0000 | 18.5 | pass |
| pan | 10 | 0.0090 | 0.040 | 0.0000 | 18.4 | pass |
| pan | 20 | 0.0089 | 0.066 | 0.0000 | 18.5 | pass |
| tilt | 5 | 0.0180 | 0.032 | 0.0005 | 6.2 | pass |
| tilt | 10 | 0.0238 | 0.053 | 0.0009 | 6.3 | pass |
| tilt | 20 | 0.0226 | 0.079 | 0.0018 | 6.6 | pass |

## T3: Largest error in sudden darts

**13 of 14 passed.** Limit for largest error: 0.1°.

![Largest error in sudden darts](t3.png)

| Axis | Acceleration (°/s²) | Speed (°/s) | Payload (g) | Largest error (°) | Worst start (°) | Top speed (°/s) | Motor torque (mN·m) | Result |
|---|---|---|---|---|---|---|---|---|
| pan | 286 | 57 | 200 | 0.080 | 45 | 58.5 | 98.9 | pass |
| pan | 286 | 57 | 400 | 0.081 | 45 | 58.4 | 112.4 | pass |
| pan | 600 | 120 | 200 | 0.081 | 45 | 121.3 | 98.9 | pass |
| pan | 600 | 120 | 400 | 0.081 | 45 | 121.3 | 112.4 | pass |
| pan | 2000 | 120 | 200 | 0.098 | 45 | 123.8 | 120.0 | pass |
| pan | 2000 | 120 | 400 | 0.098 | 45 | 123.7 | 120.0 | pass |
| pan | 600 | 240 | 200 | 0.081 | 45 | 241.4 | 98.9 | pass |
| pan | 600 | 240 | 400 | 0.081 | 45 | 241.4 | 112.4 | pass |
| tilt | 286 | 57 | 200 | 0.082 | 30 | 60.1 | 27.5 | pass |
| tilt | 286 | 57 | 400 | 0.078 | 30 | 59.2 | 40.9 | pass |
| tilt | 600 | 120 | 200 | 0.084 | 30 | 122.4 | 27.5 | pass |
| tilt | 600 | 120 | 400 | 0.078 | 30 | 121.8 | 40.9 | pass |
| tilt | 2000 | 120 | 200 | 0.101 | 30 | 124.8 | 36.9 | **FAIL** |
| tilt | 2000 | 120 | 400 | 0.095 | 30 | 124.1 | 51.5 | pass |

## T6: Sweeps and darts with one value changed

**Recorded only.** Cogging and cable drag are in mN·m. Each row covers three sweeps, and darts from one start angle.

![Sweeps and darts with one value changed](t6.png)

| Fine stage | Axis | Change | Jitter (°) | Largest error (°) | Cases passed | Cogging that reaches the jitter limit (mN·m) |
|---|---|---|---|---|---|---|
| locked | pan | Cogging 0 | 0.0046 | 0.095 | 11 of 11 |  |
| locked | pan | Cogging 3 | 0.0069 | 0.096 | 11 of 11 |  |
| locked | pan | Cogging 5 | 0.0090 | 0.096 | 11 of 11 |  |
| locked | pan | Cogging 10 | 0.0142 | 0.100 | 10 of 11 |  |
| locked | pan | Cogging 20 | 0.0261 | 0.110 | 9 of 11 |  |
| locked | pan | Fine cable drag 0 | 0.0090 | 0.096 | 11 of 11 |  |
| locked | pan | Fine cable drag 2 | 0.0090 | 0.096 | 11 of 11 |  |
| locked | pan | Friction x0.5 | 0.0090 | 0.096 | 11 of 11 |  |
| locked | pan | Friction x3 | 0.0090 | 0.097 | 11 of 11 |  |
| locked | pan | Payload 400 g | 0.0083 | 0.096 | 11 of 11 |  |
| locked | pan | Harsh mix | 0.0232 | 0.109 | 9 of 11 |  |
| locked | pan | Control delay 1.2 ms | 0.0101 | 0.103 | 9 of 11 |  |
| locked | pan | Control delay 2 ms | 0.0194 | 0.115 | 3 of 11 |  |
| locked | pan | Control delay 3.2 ms | 0.3913 | 0.484 | 0 of 11 |  |
| locked | pan | Encoder error 0 | 0.0089 | 0.026 | 11 of 11 |  |
| locked | pan | Encoder error 16 waves | 0.0380 | 0.081 | 10 of 11 |  |
| locked | pan | Cogging limit |  |  |  | none found |
| locked | tilt | Cogging 0 | 0.0046 | 0.087 | 9 of 9 |  |
| locked | tilt | Cogging 3 | 0.0147 | 0.092 | 9 of 9 |  |
| locked | tilt | Cogging 5 | 0.0233 | 0.099 | 9 of 9 |  |
| locked | tilt | Cogging 10 | 0.0459 | 0.116 | 4 of 9 |  |
| locked | tilt | Cogging 20 | 0.0948 | 0.151 | 0 of 9 |  |
| locked | tilt | Fine cable drag 0 | 0.0233 | 0.099 | 9 of 9 |  |
| locked | tilt | Fine cable drag 2 | 0.0233 | 0.099 | 9 of 9 |  |
| locked | tilt | Friction x0.5 | 0.0233 | 0.098 | 9 of 9 |  |
| locked | tilt | Friction x3 | 0.0233 | 0.102 | 8 of 9 |  |
| locked | tilt | Payload 400 g | 0.0162 | 0.092 | 9 of 9 |  |
| locked | tilt | Harsh mix | 0.0622 | 0.130 | 0 of 9 |  |
| locked | tilt | Control delay 1.2 ms | 0.0252 | 0.100 | 8 of 9 |  |
| locked | tilt | Control delay 2 ms | 0.0317 | 0.118 | 2 of 9 |  |
| locked | tilt | Control delay 3.2 ms | 0.4039 | 0.550 | 0 of 9 |  |
| locked | tilt | Encoder error 0 | 0.0234 | 0.033 | 9 of 9 |  |
| locked | tilt | Encoder error 16 waves | 0.0468 | 0.093 | 8 of 9 |  |
| locked | tilt | Cogging limit |  |  |  | 6.5 |
