# Independent motion evidence on TUM Pioneer

Two RGB-D-only trackers ran on Freiburg 2 pioneer_slam2 and pioneer_slam3. ORB-SLAM3 used [4452a3c](https://github.com/UZ-SLAMLab/ORB_SLAM3/commit/4452a3c4ab75b1cde34e5505a36ec3f9edcdc4c4) System.cc and the fork’s C++17 build adjustments at original resolution. RTAB-Map used 0.23.14 from Jazzy. The additional inputs were recorded robot odometry (/pose, odom to base_link) and our separate point-to-line registration of /scan. They share vehicle motion, timing and environment. No statistical independence or safety guarantee is assumed.

[Protocol](Pioneer.md) and [wheel rule](https://github.com/metalogiclabs/ORB_SLAM3/commit/446a45030589f6d2f9fb04ad3bcb5eb3ed680700) preceded scoring. Laser corroboration was added before opening references. Both used the same tolerances. The first predictor incorrectly sliced one timestamp instead of two, and one retrieval timed out before RTAB finished. Both forecasts were then sealed before either ground truth download. The first recording's joint digest reproduced exactly. This is procedural blinding by one team, with separate scorers. Initial orchestration with obsolete dependencies is superseded by matched.yml.

## Results

The primary test compares net translation over ten associated frames with a 50 mm error threshold. Secondary tests use 30 frames or rotation magnitude with a 5 degree threshold. Counts pool overlapping windows, only where both endpoint estimates and reference matches exist. There is no claim about absolute pose, tracking loss or independence of windows.

| Witness | Engine | Frames | Metric | Scored | Bad | Caught | False alarms | False inside | Abstained | Missing witness | Budget failures |
|---|---|---:|---|---:|---:|---:|---:|---:|---:|---:|---:|
| Odometry | orb | 10 | distance | 3647 | 158 | 3 | 0 | 0 | 3016 | 19 | 0 |
| Odometry | orb | 10 | angle | 3647 | 4 | 4 | 0 | 0 | 41 | 19 | 28 |
| Odometry | orb | 30 | distance | 3560 | 324 | 26 | 0 | 0 | 3276 | 19 | 0 |
| Odometry | orb | 30 | angle | 3560 | 12 | 3 | 3 | 0 | 141 | 19 | 229 |
| Odometry | rtab | 10 | distance | 2909 | 22 | 12 | 0 | 0 | 2289 | 15 | 0 |
| Odometry | rtab | 10 | angle | 2909 | 5 | 4 | 1 | 0 | 40 | 15 | 44 |
| Odometry | rtab | 30 | distance | 2832 | 34 | 6 | 0 | 0 | 2544 | 15 | 0 |
| Odometry | rtab | 30 | angle | 2832 | 4 | 4 | 10 | 0 | 86 | 15 | 114 |
| laser | orb | 10 | distance | 3647 | 158 | 6 | 0 | 0 | 3131 | 535 | 20 |
| laser | orb | 10 | angle | 3647 | 4 | 3 | 12 | 0 | 805 | 535 | 594 |
| laser | orb | 30 | distance | 3560 | 324 | 9 | 2 | 0 | 3369 | 814 | 29 |
| laser | orb | 30 | angle | 3560 | 12 | 3 | 72 | 0 | 1523 | 814 | 1149 |
| laser | rtab | 10 | distance | 2909 | 22 | 13 | 0 | 0 | 2457 | 274 | 19 |
| laser | rtab | 10 | angle | 2909 | 5 | 3 | 1 | 0 | 477 | 274 | 464 |
| laser | rtab | 30 | distance | 2832 | 34 | 9 | 2 | 0 | 2647 | 455 | 28 |
| laser | rtab | 30 | angle | 2832 | 4 | 3 | 27 | 0 | 1012 | 455 | 924 |
| both | orb | 10 | distance | 3647 | 158 | 1 | 0 | 0 | 3261 | 551 | 0 |
| both | orb | 10 | angle | 3647 | 4 | 3 | 0 | 0 | 840 | 551 | 10 |
| both | orb | 30 | distance | 3560 | 324 | 5 | 0 | 0 | 3441 | 830 | 0 |
| both | orb | 30 | angle | 3560 | 12 | 3 | 0 | 0 | 1624 | 830 | 66 |
| both | rtab | 10 | distance | 2909 | 22 | 12 | 0 | 0 | 2556 | 286 | 0 |
| both | rtab | 10 | angle | 2909 | 5 | 3 | 0 | 0 | 502 | 286 | 18 |
| both | rtab | 30 | distance | 2832 | 34 | 6 | 0 | 0 | 2695 | 467 | 0 |
| both | rtab | 30 | angle | 2832 | 4 | 3 | 0 | 0 | 1093 | 467 | 59 |

Budget failures count complete reports where every included interval misses the reference. Missing reports cause abstention. A budget failure need not trigger a wrong verdict. Wheel-only primary alarms showed no false positives here, but its angular budget failed. The two-source test caught 13 of 180 primary failures, with 726 correct inside decisions and 5817 abstentions among 6556 scored windows. A further 180 lacked paired reference. In particular ORB had one primary alarm on slam2 and none on slam3. Reject high coverage and universal assurance.

On slam3 at 2213–2223 the tracked rotation magnitudes were 26.0774 and 25.2602 degrees. Wheel and laser reported 0 and 3.1042. The reference was 0.2298. Laser alone violated its budget. At 2122–2132 RTAB reported 456.127 mm versus 188.400 and 196.471 from the two sensors and 189.840 from the reference.

## Reproduction and limits

- [Native runs](https://github.com/metalogiclabs/ORB_SLAM3/actions/runs/51971318432) and [scan registration](https://github.com/metalogiclabs/ORB_SLAM3/actions/runs/51971751097) used no camera pose reference as input. Bag topics were selected explicitly.
- [Lean](https://github.com/metalogiclabs/ORB_SLAM3/actions/runs/51972067233) proves exact rejection under integer interval premises, with one source if trusted, or both exclusions if either source may fail. It does not verify physical budgets, hardware provenance, trigonometry, or floating point. One-bit flags concern a fixed claim and a distributed Boolean rule.
- [Forecasts and independent scores](https://github.com/metalogiclabs/ORB_SLAM3/actions/runs/51972985159) include sealed artifacts and independent Python/Node counts. Score script keys predictions, laser and both identify the three panels. Numeric suffix 0 is translation and 1 rotation. Data downloads depend on GitHub retention. Machine-readable totals are in pioneer-counts.json.

## Direct audit and interpretation

[Reconstruction from poses](https://github.com/metalogiclabs/ORB_SLAM3/actions/runs/51974097808) replayed all ten-frame two-channel alarms. The first interpolation checker stopped on duplicate reference timestamps. We excluded 9 and 6 repeated timestamp groups respectively and tested reference shifts of −10, 0 and +10 ms with a 40 ms maximum bracket. All 13 scored translation alarms and all 6 scored rotation alarms remained over threshold. One additional RTAB translation alarm (slam3 2132–2142) lacked a reference. The three rotation alarms occurred in exactly the same windows for both engines, so there are three distinct flagged time intervals, not six independent events. At 2213–2223 the three interpolated reference angles were 0.190, 0.226, and 0.325 degrees. This does not identify the cause. The engines share RGB-D data, and common time, mounting or reference errors are possible.

The least evidence depends on tolerated faults. Recorded odometry alone flagged 15/180 bad translation windows with no scored false positives and no observed complete-report budget failures. Laser alone flagged 19/180 but violated its assumed translation interval on 39 engine-windows. Combining both sacrificed recall for the one-fault rule. Both angular intervals missed reference in 28 scored ten-frame engine-windows. Do not infer safe localization from agreement or silence.

Sealed forecast artifact SHA256 values for run 51972985159

- slam2 7107a38c55560473289ffa123268b81fc308c9cb024da72706f8921e2a5d7293
- slam3 09fa1c801948fd2a1e763fa24698aa6a1cab3af0dec50e5460fad5893bb7f1c5
