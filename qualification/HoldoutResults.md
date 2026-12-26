# Independent motion checks on two unseen Pioneer recordings

[Precommit](https://github.com/metalogiclabs/ORB_SLAM3/commit/304b94dd44003855ba1a119a2853a8db03dd5bbc) · [Native runs, seals and scores](https://github.com/metalogiclabs/ORB_SLAM3/actions/runs/51974683769) · [Lean certificates](https://github.com/metalogiclabs/ORB_SLAM3/actions/runs/51974813153) · [Independent reconstruction](https://github.com/metalogiclabs/ORB_SLAM3/actions/runs/51975548823) · [Continuity](https://github.com/metalogiclabs/ORB_SLAM3/actions/runs/51977445384)

The original [Pioneer experiment](PioneerResults.md) used slam2 and slam3. We preserved the entire tracker, registration, sensor alignment, prediction and scoring source at 36d5bc5. The holdout commit added only a workflow and test plan. On TUM Freiburg 2 Pioneer slam and 360, camera-only ORB-SLAM3 and RTAB-Map ran separately from recorded odometry and laser-only scan matching. Predictions for both were sealed before either reference download for scoring. The forecasting process consumed no reference poses. This was one team's procedural blind test. Both sequences share a platform and dataset. No external custody or physical sensor independence guarantee.

## Primary result

The fixed two-source rule caught 35/224 errors above 50 mm over ten associated frames. No false alarm among 5,296 within-tolerance windows, no false inside, 172 true inside, 5,313 abstentions. Missing witness windows are included in abstentions. 55 additional endpoint pairs lacked reference matches. Failures outside reported endpoint pairs are not included. Motion in the coordinate system supplied by each tracker is evaluated, including possible changes of map frame. These are overlapping windows, not independent incidents.

| Source | Tracker | Lag | Quantity | Scored | Bad | Caught | False alarm | False inside | Abstain | Missing | Budget violations |
|---|---|---:|---|---:|---:|---:|---:|---:|---:|---:|---:|
| odometry | orb | 10 | distance | 2600 | 182 | 31 | 0 | 0 | 2322 | 45 | 0 |
| odometry | orb | 10 | angle | 2600 | 43 | 27 | 0 | 0 | 96 | 45 | 43 |
| odometry | orb | 30 | distance | 2411 | 362 | 94 | 0 | 0 | 2256 | 41 | 3 |
| odometry | orb | 30 | angle | 2411 | 89 | 72 | 0 | 0 | 178 | 41 | 315 |
| odometry | rtab | 10 | distance | 2920 | 42 | 10 | 0 | 0 | 2609 | 46 | 0 |
| odometry | rtab | 10 | angle | 2920 | 3 | 2 | 0 | 0 | 100 | 46 | 45 |
| odometry | rtab | 30 | distance | 2865 | 97 | 6 | 0 | 0 | 2794 | 46 | 3 |
| odometry | rtab | 30 | angle | 2865 | 4 | 2 | 0 | 0 | 188 | 46 | 398 |
| laser | orb | 10 | distance | 2600 | 182 | 31 | 0 | 0 | 2411 | 859 | 43 |
| laser | orb | 10 | angle | 2600 | 43 | 28 | 4 | 0 | 1107 | 859 | 540 |
| laser | orb | 30 | distance | 2411 | 362 | 62 | 1 | 0 | 2334 | 1120 | 52 |
| laser | orb | 30 | angle | 2411 | 89 | 60 | 54 | 0 | 1477 | 1120 | 625 |
| laser | rtab | 10 | distance | 2920 | 42 | 6 | 0 | 0 | 2760 | 985 | 42 |
| laser | rtab | 10 | angle | 2920 | 3 | 2 | 7 | 0 | 1263 | 985 | 598 |
| laser | rtab | 30 | distance | 2865 | 97 | 4 | 0 | 1 | 2835 | 1353 | 50 |
| laser | rtab | 30 | angle | 2865 | 4 | 2 | 80 | 0 | 1806 | 1353 | 765 |
| both | orb | 10 | distance | 2600 | 182 | 29 | 0 | 0 | 2488 | 896 | 0 |
| both | orb | 10 | angle | 2600 | 43 | 26 | 0 | 0 | 1151 | 896 | 23 |
| both | orb | 30 | distance | 2411 | 362 | 61 | 0 | 0 | 2347 | 1146 | 0 |
| both | orb | 30 | angle | 2411 | 89 | 60 | 0 | 0 | 1551 | 1146 | 92 |
| both | rtab | 10 | distance | 2920 | 42 | 6 | 0 | 0 | 2825 | 1022 | 0 |
| both | rtab | 10 | angle | 2920 | 3 | 2 | 0 | 0 | 1310 | 1022 | 24 |
| both | rtab | 30 | distance | 2865 | 97 | 4 | 0 | 0 | 2858 | 1381 | 0 |
| both | rtab | 30 | angle | 2865 | 4 | 2 | 0 | 0 | 1914 | 1381 | 106 |

On 360, ORB caught 11/67 and RTAB 0/2. On slam, ORB caught 18/115 and RTAB 6/40. The secondary ten-frame rotation rule caught 28/46 errors above 5 degrees. All 63 scored ten-frame alarms stayed over threshold at reference shifts −10, 0 and +10 ms. Both rotation budgets failed together in 47 ten-frame engine-windows. A budget violation means every available source in a complete panel missed the reference, even if it did not change the decision. No guarantee of physical correctness follows. Odometry alone caught 41/224 on translation. Requiring corroboration costs six hits here.

## Witnesses

- [slam 1067–1077](https://github.com/metalogiclabs/ORB_SLAM3/actions/runs/51974683769/job/160705112273) showed net travel of 368.463 mm (ORB) and 805.510 mm (RTAB). The recorded base odometry gave 74.178 mm and scan matching gave 139.669 mm. Reference 81.127 mm. Both trackers were flagged. The interval budgets include allowance for turning about an offset centre.
- [360 562–572](https://github.com/metalogiclabs/ORB_SLAM3/actions/runs/51974683769/job/160705112221) showed 4099.583 mm (ORB) against 310.662 mm reference. [Pose check](https://github.com/metalogiclabs/ORB_SLAM3/actions/runs/51977445384/job/160705953680) found a 4.13663 m and 133.51 degree jump in 0.16732 seconds from 571 to 572 with tracking state 2 throughout. Ten alarms cross this boundary. All 11 ORB translation alarms on 360 and 13/18 on slam had tracking state 2 throughout their intervals. Map IDs were not recorded. No assertion about why the coordinates jumped.

## What is minimal

[Wheel.lean](Wheel.lean) proves the exact integer interval test. One trusted source suffices when its interval excludes all acceptable displacements. With one arbitrary failure, both sources must exclude the claim. Each can transmit one rejection bit for a fixed query. The three-way answer needs more than a single bit. [Certificate code](certify.py) conservatively rounds serialized values in millionths of mm or degrees and instantiates [roundedAlarm](Collateral.lean.in) on every two-source alarm, including unscored windows. Lean checked 194 holdout and 37 earlier certificates, conditional on at least one valid bound. The proof does not verify the sensor model, trigonometry, JSON conversion, frame registration or truth of the premises.

[Node replay](rebuild.js) rebuilt both endpoint selections, quaternion changes, interpolation, and decisions from stored poses with no references. Across all four recordings, 24,245 windows × 6 decisions matched. This shares native tracker and scan poses. Python and Node separately associated and scored the references. The separate runs can be replayed from the pinned artifacts while GitHub retains them. [Per-sequence counts and digests](HoldoutCounts.json).
