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

| Axis | Speed (°/s) | Jitter (°) | Largest error (°) | Image rotation (°) | Motor torque ripple (mN·m) | Fine travel used (°) | Result |
|---|---|---|---|---|---|---|---|
| pan | 5 | 0.0060 | 0.021 | 0.0000 | 13.1 | 0.013 | pass |
| pan | 10 | 0.0058 | 0.037 | 0.0000 | 13.1 | 0.015 | pass |
| pan | 20 | 0.0060 | 0.064 | 0.0000 | 13.3 | 0.024 | pass |
| tilt | 5 | 0.0067 | 0.021 | 0.0003 | 5.7 | 0.030 | pass |
| tilt | 10 | 0.0072 | 0.038 | 0.0006 | 5.9 | 0.034 | pass |
| tilt | 20 | 0.0067 | 0.064 | 0.0012 | 6.1 | 0.030 | pass |

## T3: Largest error in sudden darts

**10 of 14 passed.** Limit for largest error: 0.1°.

![Largest error in sudden darts](t3.png)

| Axis | Acceleration (°/s²) | Speed (°/s) | Payload (g) | Largest error (°) | Worst start (°) | Top speed (°/s) | Motor torque (mN·m) | Fine travel used (°) | Result |
|---|---|---|---|---|---|---|---|---|---|
| pan | 286 | 57 | 200 | 0.083 | 45 | 58.2 | 60.0 | 0.025 | pass |
| pan | 286 | 57 | 400 | 0.082 | 45 | 58.1 | 60.0 | 0.023 | pass |
| pan | 600 | 120 | 200 | 0.086 | 45 | 121.7 | 60.0 | 0.025 | pass |
| pan | 600 | 120 | 400 | 0.086 | 45 | 121.7 | 60.0 | 0.023 | pass |
| pan | 2000 | 120 | 200 | 0.118 | 45 | 146.1 | 60.0 | 0.549 | **FAIL** |
| pan | 2000 | 120 | 400 | 0.154 | 45 | 167.5 | 60.0 | 1.145 | **FAIL** |
| pan | 600 | 240 | 200 | 0.086 | 45 | 241.2 | 60.0 | 0.025 | pass |
| pan | 600 | 240 | 400 | 0.086 | 45 | 241.3 | 60.0 | 0.023 | pass |
| tilt | 286 | 57 | 200 | 0.074 | 30 | 59.9 | 22.6 | 0.043 | pass |
| tilt | 286 | 57 | 400 | 0.074 | 30 | 59.4 | 29.9 | 0.034 | pass |
| tilt | 600 | 120 | 200 | 0.077 | 30 | 122.9 | 24.4 | 0.049 | pass |
| tilt | 600 | 120 | 400 | 0.077 | 30 | 122.9 | 31.9 | 0.040 | pass |
| tilt | 2000 | 120 | 200 | 0.109 | 30 | 127.4 | 41.8 | 0.067 | **FAIL** |
| tilt | 2000 | 120 | 400 | 0.124 | 30 | 127.0 | 54.4 | 0.046 | **FAIL** |

## T4: Jitter when off balance

**6 of 6 passed.** Limit for jitter: 0.03°.

![Jitter when off balance](t4.png)

| Axis | Tilt (°) | Off balance (mm) | Jitter (°) | Largest error (°) | Fine travel used (°) | Steady coil torque (mN·m) | Result |
|---|---|---|---|---|---|---|---|
| pan | -20 | 0 | 0.0055 | 0.058 | 0.031 | 0.07 | pass |
| pan | -20 | 0.2 | 0.0055 | 0.058 | 0.031 | 0.42 | pass |
| pan | -20 | 0.5 | 0.0055 | 0.058 | 0.030 | 0.98 | recorded |
| pan | -20 | 1.0 | 0.0055 | 0.058 | 0.028 | 1.90 | recorded |
| pan | 0 | 0 | 0.0058 | 0.037 | 0.015 | 0.07 | pass |
| pan | 0 | 0.2 | 0.0058 | 0.037 | 0.015 | 0.45 | pass |
| pan | 0 | 0.5 | 0.0058 | 0.037 | 0.015 | 1.03 | recorded |
| pan | 0 | 1.0 | 0.0058 | 0.037 | 0.015 | 2.02 | recorded |
| pan | 55 | 0 | 0.0048 | 0.072 | 0.024 | 0.07 | pass |
| pan | 55 | 0.2 | 0.0048 | 0.072 | 0.024 | 0.28 | pass |
| pan | 55 | 0.5 | 0.0048 | 0.072 | 0.024 | 0.62 | recorded |
| pan | 55 | 1.0 | 0.0048 | 0.072 | 0.024 | 1.18 | recorded |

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
| yaw | 40 | active |  | 1.42 |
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
| pitch | 40 | active |  | 1.43 |
| pitch | 100 | locked |  | 0.31 |
| pitch | 100 | active |  | 0.34 |

## T6: Sweeps and darts with one value changed

**Recorded only.** Cogging and cable drag are in mN·m. Each row covers three sweeps, and darts from one start angle.

![Sweeps and darts with one value changed](t6.png)

| Fine stage | Axis | Change | Jitter (°) | Largest error (°) | Cases passed | Cogging that reaches the jitter limit (mN·m) |
|---|---|---|---|---|---|---|
| locked | pan | Cogging 0 | 0.0032 | 0.808 | 9 of 11 |  |
| locked | pan | Cogging 3 | 0.0104 | 0.843 | 9 of 11 |  |
| locked | pan | Cogging 5 | 0.0153 | 0.866 | 9 of 11 |  |
| locked | pan | Cogging 10 | 0.0280 | 0.930 | 5 of 11 |  |
| locked | pan | Cogging 20 | 0.0544 | 1.069 | 0 of 11 |  |
| locked | pan | Fine cable drag 0 | 0.0153 | 0.866 | 9 of 11 |  |
| locked | pan | Fine cable drag 2 | 0.0153 | 0.866 | 9 of 11 |  |
| locked | pan | Friction x0.5 | 0.0153 | 0.858 | 9 of 11 |  |
| locked | pan | Friction x3 | 0.0153 | 0.902 | 9 of 11 |  |
| locked | pan | Payload 400 g | 0.0140 | 0.866 | 9 of 11 |  |
| locked | pan | Harsh mix | 0.0485 | 1.107 | 0 of 11 |  |
| locked | pan | Control delay 1.2 ms | 0.0157 | 0.962 | 9 of 11 |  |
| locked | pan | Control delay 2 ms | 0.0158 | 1.055 | 9 of 11 |  |
| locked | pan | Control delay 3.2 ms | 0.0163 | 1.205 | 5 of 11 |  |
| locked | pan | Encoder error 0 | 0.0154 | 0.824 | 9 of 11 |  |
| locked | pan | Encoder error 16 waves | 0.0422 | 0.825 | 8 of 11 |  |
| locked | pan | Cogging limit |  |  |  | 10.7 |
| locked | tilt | Cogging 0 | 0.0032 | 0.134 | 7 of 9 |  |
| locked | tilt | Cogging 3 | 0.0227 | 0.148 | 7 of 9 |  |
| locked | tilt | Cogging 5 | 0.0376 | 0.157 | 4 of 9 |  |
| locked | tilt | Cogging 10 | 0.0761 | 0.180 | 0 of 9 |  |
| locked | tilt | Cogging 20 | 0.1547 | 0.229 | 0 of 9 |  |
| locked | tilt | Fine cable drag 0 | 0.0376 | 0.157 | 4 of 9 |  |
| locked | tilt | Fine cable drag 2 | 0.0376 | 0.157 | 4 of 9 |  |
| locked | tilt | Friction x0.5 | 0.0376 | 0.155 | 4 of 9 |  |
| locked | tilt | Friction x3 | 0.0376 | 0.163 | 2 of 9 |  |
| locked | tilt | Payload 400 g | 0.0281 | 0.150 | 7 of 9 |  |
| locked | tilt | Harsh mix | 0.1146 | 0.209 | 0 of 9 |  |
| locked | tilt | Control delay 1.2 ms | 0.0376 | 0.156 | 3 of 9 |  |
| locked | tilt | Control delay 2 ms | 0.0385 | 0.153 | 2 of 9 |  |
| locked | tilt | Control delay 3.2 ms | 0.0405 | 0.169 | 1 of 9 |  |
| locked | tilt | Encoder error 0 | 0.0379 | 0.089 | 7 of 9 |  |
| locked | tilt | Encoder error 16 waves | 0.0574 | 0.150 | 3 of 9 |  |
| locked | tilt | Cogging limit |  |  |  | 4.0 |
| active | pan | Cogging 0 | 0.0065 | 0.154 | 9 of 11 |  |
| active | pan | Cogging 3 | 0.0062 | 0.154 | 9 of 11 |  |
| active | pan | Cogging 5 | 0.0060 | 0.153 | 9 of 11 |  |
| active | pan | Cogging 10 | 0.0057 | 0.154 | 9 of 11 |  |
| active | pan | Cogging 20 | 0.0071 | 0.153 | 9 of 11 |  |
| active | pan | Fine cable drag 0 | 0.0064 | 0.150 | 9 of 11 |  |
| active | pan | Fine cable drag 2 | 0.0062 | 0.196 | 9 of 11 |  |
| active | pan | Friction x0.5 | 0.0060 | 0.153 | 9 of 11 |  |
| active | pan | Friction x3 | 0.0060 | 0.153 | 9 of 11 |  |
| active | pan | Payload 400 g | 0.0063 | 0.153 | 9 of 11 |  |
| active | pan | Harsh mix | 0.0089 | 0.218 | 9 of 11 |  |
| active | pan | Control delay 1.2 ms | 0.0089 | 0.179 | 9 of 11 |  |
| active | pan | Control delay 2 ms | 0.0171 | 0.221 | 6 of 11 |  |
| active | pan | Control delay 3.2 ms | 0.1536 | 0.311 | 0 of 11 |  |
| active | pan | Encoder error 0 | 0.0060 | 0.084 | 11 of 11 |  |
| active | pan | Encoder error 16 waves | 0.0405 | 0.103 | 9 of 11 |  |
| active | pan | Cogging limit |  |  |  | none found |
| active | tilt | Cogging 0 | 0.0064 | 0.119 | 7 of 9 |  |
| active | tilt | Cogging 3 | 0.0067 | 0.119 | 7 of 9 |  |
| active | tilt | Cogging 5 | 0.0071 | 0.118 | 7 of 9 |  |
| active | tilt | Cogging 10 | 0.0083 | 0.119 | 7 of 9 |  |
| active | tilt | Cogging 20 | 0.0103 | 0.119 | 7 of 9 |  |
| active | tilt | Fine cable drag 0 | 0.0065 | 0.118 | 7 of 9 |  |
| active | tilt | Fine cable drag 2 | 0.0104 | 0.121 | 7 of 9 |  |
| active | tilt | Friction x0.5 | 0.0071 | 0.119 | 7 of 9 |  |
| active | tilt | Friction x3 | 0.0071 | 0.119 | 7 of 9 |  |
| active | tilt | Payload 400 g | 0.0066 | 0.118 | 7 of 9 |  |
| active | tilt | Harsh mix | 0.0138 | 0.128 | 7 of 9 |  |
| active | tilt | Control delay 1.2 ms | 0.0097 | 0.139 | 7 of 9 |  |
| active | tilt | Control delay 2 ms | 0.0196 | 0.147 | 7 of 9 |  |
| active | tilt | Control delay 3.2 ms | 0.1519 | 0.603 | 0 of 9 |  |
| active | tilt | Encoder error 0 | 0.0072 | 0.058 | 9 of 9 |  |
| active | tilt | Encoder error 16 waves | 0.0390 | 0.118 | 6 of 9 |  |
| active | tilt | Cogging limit |  |  |  | none found |

## T7: Is the fine stage worth it?

**Recorded only.** Each row is the worst of six sweeps and fourteen darts, from one start angle on each axis.

![Is the fine stage worth it?](t7.png)

| Cogging (mN·m) | Main controller (Hz) | Fine stage | Pan jitter (°) | Tilt jitter (°) | Pan dart error (°) | Tilt dart error (°) | Cases passed |
|---|---|---|---|---|---|---|---|
| 0 | 10 | locked | 0.0020 | 0.0020 | 1.131 | 0.433 | 6 of 20 |
| 0 | 10 | active | 0.0064 | 0.0064 | 0.161 | 0.124 | 16 of 20 |
| 0 | 20 | locked | 0.0032 | 0.0032 | 0.808 | 0.134 | 16 of 20 |
| 0 | 20 | active | 0.0065 | 0.0064 | 0.154 | 0.119 | 16 of 20 |
| 0 | 30 | locked | 0.0047 | 0.0046 | 0.680 | 0.087 | 18 of 20 |
| 0 | 30 | active | 0.0065 | 0.0064 | 0.149 | 0.116 | 16 of 20 |
| 5.0 | 10 | locked | 0.0567 | 0.1623 | 1.203 | 0.477 | 1 of 20 |
| 5.0 | 10 | active | 0.0067 | 0.0092 | 0.161 | 0.124 | 16 of 20 |
| 5.0 | 20 | locked | 0.0153 | 0.0376 | 0.866 | 0.157 | 13 of 20 |
| 5.0 | 20 | active | 0.0060 | 0.0071 | 0.153 | 0.118 | 16 of 20 |
| 5.0 | 30 | locked | 0.0085 | 0.0169 | 0.735 | 0.093 | 18 of 20 |
| 5.0 | 30 | active | 0.0063 | 0.0066 | 0.149 | 0.116 | 16 of 20 |
