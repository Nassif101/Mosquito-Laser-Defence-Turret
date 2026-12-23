# Mechanics test results

Fine stage: **active**, except where a test compares both states. Values used: [parameters.yaml](parameters.yaml).

## T1: Starting friction

**2 of 2 passed.** Limit for friction: 0.5 mN·m.

![Starting friction](t1.png)

| Axis | Friction (mN·m) | Gravity load (mN·m) | To start with cogging (mN·m) | Result |
|---|---|---|---|---|
| pan | 0.357 | 0.00 | 5.4 | pass |
| tilt | 0.349 | 0.88 | 5.4 | pass |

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

## T5: Shaking the mount while holding still

**Recorded only.** Compares both states of the fine stage. The chart shows rocking only.

![Shaking the mount while holding still](t5.png)

| Shaking | Frequency (Hz) | Fine stage | Camera motion (° per m/s²) | Camera ÷ mount motion |
|---|---|---|---|---|
| sideways | 1 | locked | 0.00012 |  |
| sideways | 1 | active | 0.00013 |  |
| sideways | 2 | locked | 0.00013 |  |
| sideways | 2 | active | 0.00007 |  |
| sideways | 4 | locked | 0.00017 |  |
| sideways | 4 | active | 0.00014 |  |
| sideways | 10 | locked | 0.00023 |  |
| sideways | 10 | active | 0.00026 |  |
| sideways | 20 | locked | 0.00003 |  |
| sideways | 20 | active | 0.00009 |  |
| sideways | 40 | locked | 0.00009 |  |
| sideways | 40 | active | 0.00023 |  |
| sideways | 100 | locked | 0.00002 |  |
| sideways | 100 | active | 0.00006 |  |
| yaw | 1 | locked |  | 1.00 |
| yaw | 1 | active |  | 1.00 |
| yaw | 2 | locked |  | 1.00 |
| yaw | 2 | active |  | 1.00 |
| yaw | 4 | locked |  | 1.03 |
| yaw | 4 | active |  | 1.01 |
| yaw | 10 | locked |  | 1.22 |
| yaw | 10 | active |  | 1.12 |
| yaw | 20 | locked |  | 1.38 |
| yaw | 20 | active |  | 1.31 |
| yaw | 40 | locked |  | 0.78 |
| yaw | 40 | active |  | 1.44 |
| yaw | 100 | locked |  | 0.13 |
| yaw | 100 | active |  | 0.27 |
| pitch | 1 | locked |  | 1.00 |
| pitch | 1 | active |  | 1.00 |
| pitch | 2 | locked |  | 1.00 |
| pitch | 2 | active |  | 1.00 |
| pitch | 4 | locked |  | 1.03 |
| pitch | 4 | active |  | 1.01 |
| pitch | 10 | locked |  | 1.21 |
| pitch | 10 | active |  | 1.12 |
| pitch | 20 | locked |  | 1.40 |
| pitch | 20 | active |  | 1.31 |
| pitch | 40 | locked |  | 1.15 |
| pitch | 40 | active |  | 1.44 |
| pitch | 100 | locked |  | 0.31 |
| pitch | 100 | active |  | 0.34 |

## T6: Slow sweeps with one value changed

**Recorded only.** Compares both states of the fine stage. Cogging and cable drag are in mN·m.

![Slow sweeps with one value changed](t6.png)

| Fine stage | Axis | Change | Jitter (°) | Cogging that reaches the jitter limit (mN·m) |
|---|---|---|---|---|
| locked | pan | Cogging 0 | 0.0032 |  |
| locked | pan | Cogging 3 | 0.0104 |  |
| locked | pan | Cogging 5 | 0.0153 |  |
| locked | pan | Cogging 10 | 0.0280 |  |
| locked | pan | Cogging 20 | 0.0544 |  |
| locked | pan | Fine cable drag 0 | 0.0153 |  |
| locked | pan | Fine cable drag 2 | 0.0153 |  |
| locked | pan | Friction x0.5 | 0.0153 |  |
| locked | pan | Friction x3 | 0.0153 |  |
| locked | pan | Payload 400 g | 0.0140 |  |
| locked | pan | Harsh mix | 0.0486 |  |
| locked | pan | Cogging limit |  | 10.7 |
| locked | tilt | Cogging 0 | 0.0032 |  |
| locked | tilt | Cogging 3 | 0.0227 |  |
| locked | tilt | Cogging 5 | 0.0376 |  |
| locked | tilt | Cogging 10 | 0.0761 |  |
| locked | tilt | Cogging 20 | 0.1547 |  |
| locked | tilt | Fine cable drag 0 | 0.0376 |  |
| locked | tilt | Fine cable drag 2 | 0.0376 |  |
| locked | tilt | Friction x0.5 | 0.0376 |  |
| locked | tilt | Friction x3 | 0.0376 |  |
| locked | tilt | Payload 400 g | 0.0281 |  |
| locked | tilt | Harsh mix | 0.1146 |  |
| locked | tilt | Cogging limit |  | 4.0 |
| active | pan | Cogging 0 | 0.0065 |  |
| active | pan | Cogging 3 | 0.0062 |  |
| active | pan | Cogging 5 | 0.0060 |  |
| active | pan | Cogging 10 | 0.0057 |  |
| active | pan | Cogging 20 | 0.0071 |  |
| active | pan | Fine cable drag 0 | 0.0064 |  |
| active | pan | Fine cable drag 2 | 0.0062 |  |
| active | pan | Friction x0.5 | 0.0060 |  |
| active | pan | Friction x3 | 0.0060 |  |
| active | pan | Payload 400 g | 0.0062 |  |
| active | pan | Harsh mix | 0.0090 |  |
| active | pan | Cogging limit |  | none found |
| active | tilt | Cogging 0 | 0.0064 |  |
| active | tilt | Cogging 3 | 0.0067 |  |
| active | tilt | Cogging 5 | 0.0071 |  |
| active | tilt | Cogging 10 | 0.0083 |  |
| active | tilt | Cogging 20 | 0.0103 |  |
| active | tilt | Fine cable drag 0 | 0.0065 |  |
| active | tilt | Fine cable drag 2 | 0.0104 |  |
| active | tilt | Friction x0.5 | 0.0071 |  |
| active | tilt | Friction x3 | 0.0071 |  |
| active | tilt | Payload 400 g | 0.0066 |  |
| active | tilt | Harsh mix | 0.0138 |  |
| active | tilt | Cogging limit |  | none found |

## T7: Is the fine stage worth it?

**Recorded only.** Each row is the worst of six sweeps and fourteen darts.

![Is the fine stage worth it?](t7.png)

| Cogging (mN·m) | Main controller (Hz) | Fine stage | Pan jitter (°) | Tilt jitter (°) | Pan dart error (°) | Tilt dart error (°) | Cases passed |
|---|---|---|---|---|---|---|---|
| 0 | 10 | locked | 0.0020 | 0.0020 | 1.062 | 0.319 | 10 of 20 |
| 0 | 10 | active | 0.0064 | 0.0064 | 0.085 | 0.082 | 20 of 20 |
| 0 | 20 | locked | 0.0032 | 0.0032 | 0.811 | 0.082 | 18 of 20 |
| 0 | 20 | active | 0.0065 | 0.0064 | 0.080 | 0.079 | 20 of 20 |
| 0 | 30 | locked | 0.0046 | 0.0046 | 1.829 | 0.057 | 18 of 20 |
| 0 | 30 | active | 0.0065 | 0.0064 | 0.075 | 0.077 | 20 of 20 |
| 5.0 | 10 | locked | 0.0567 | 0.1623 | 1.148 | 0.258 | 4 of 20 |
| 5.0 | 10 | active | 0.0067 | 0.0092 | 0.086 | 0.082 | 20 of 20 |
| 5.0 | 20 | locked | 0.0153 | 0.0376 | 0.978 | 0.090 | 16 of 20 |
| 5.0 | 20 | active | 0.0060 | 0.0071 | 0.080 | 0.079 | 20 of 20 |
| 5.0 | 30 | locked | 0.0085 | 0.0169 | 2.162 | 0.060 | 18 of 20 |
| 5.0 | 30 | active | 0.0064 | 0.0066 | 0.076 | 0.077 | 20 of 20 |
