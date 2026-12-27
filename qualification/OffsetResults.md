# Camera-centre motion and the 212 missed alarms

[Original trial](OpenLorisResults.md) · [Precommit](https://github.com/metalogiclabs/ORB_SLAM3/blob/9bb65e87d708ee2db12691a35a8cea30bca81886/qualification/OffsetPlan.md) · [Implementation](offset.py) · [Independent computation](verify-offset.py) · [Measurements](OffsetEvidence.json)

## Historical verdict

Physical offsets explain part of the disagreement between the robot and camera displacements. They cannot restore any of the 212 missed alarms with the original decision rule under the stated planar model. Counting both trackers gives 77 ORB-SLAM3 and 135 RTAB-Map errors above 50 mm, with 48 overlapping time pairs. These are overlapping ten-frame chords, not 212 independent incidents. All errors occurred on cafe1-1.

[The historical replay](https://github.com/metalogiclabs/ORB_SLAM3/actions/runs/52081517267) reused the sealed live tracker outputs and the wheel/ICP traces. It used the static transforms read from each matching source archive. For wheel odometry the lever is the camera translation in base coordinates. For laser odometry it is the translation in the laser frame obtained by composing the inverse laser mounting transform with the camera mounting transform. The measured horizontal radii are 232.19 and 96.54 mm approximately.

For a sensor at positions p and q with orientations R and S and a camera at fixed offset r in that sensor's frame, the camera chord vector is

    (q − p) + (S − R)r

Rotate the lever at each endpoint after interpolation. Add the resulting difference before taking the norm. The existing visual pose stream stays unchanged. A single scale adjustment cannot in general perform this operation. The laser pose remains a planar ICP estimate, and the budgets assume yaw motion. Tilt, time alignment, scan deformation and slip are not bounded by the rigid formula.

### What changed on cafe1-1

| Treatment | Midpoint errors / 1697 | True alarms / 212 | False alarms | False inside |
|---|---:|---:|---:|---:|
| Original | 50 | 0 | 0 | 0 |
| Transport only | 13 | 0 | 0 | 0 |
| Smaller allowance only | 50 | 1 | 0 | 68 |
| Transport and smaller allowance | 13 | 1 | 0 | 52 |
| Reversed transport and smaller allowance | 35 | 0 | 0 | 54 |

Midpoint means the arithmetic mean of the two physical displacement magnitudes on every complete pair, irrespective of the alarm. It is a diagnostic. The camera-centred mean fixed 37 and introduced no new threshold excursions. Mean absolute error fell from 12.79 to 11.06 mm. Of 15 instances where both visual trackers and the old midpoint failed, 10 still failed. At 910→920 the physical mean moved from 62.06 to 79.37 mm, still short of 137.82 mm. Reversing the offsets also improved some counts, so improvement alone does not verify the mounting model.

The original per-source allowance is 20 mm plus the maximum displacement from a 500 mm lever over the measured turn plus 2°. After transporting the known lever, the experimental alternative keeps 20 mm and charges 2r sin(1°) for residual yaw uncertainty. This yields 28.10 and 23.37 mm. Both allowances were simultaneously violated on 80 time pairs. The single RTAB detection with both changes was 632→642. The allowance-only variant detected a different interval, 901→911. Narrowing the allowance is rejected. A false inside is an explicit within-tolerance verdict on a bad estimate, distinct from abstention.

[MathGraph replay](offset-mathgraph.sh) · [Receipts and module hashes](OffsetMathGraph.txt). Three adopted claims cover historical physical improvement with no newly bad pairs, no false inside, and no false alarms. Replacing transport with the old policy lost the improvement. The combined candidate failed the inside claim 52 times. Restoring geometry with the original allowance passed all three. This is a replay of the recorded decisions and sensor values. It does not re-estimate the calibration.

### Minimum repair and limits

[Lean](Lever.lean) proves that the offset difference is necessary and sufficient to recover each vector coordinate over integer inputs. When only squared planar distance is requested, the minimum sufficient correction given the original squared distance is the change in that scalar, 2d·u + ‖u‖² for raw vector d and lever difference u. Two magnitudes cannot supply the missing direction. These are information requirements, not a minimum instruction count or a C++ correctness theorem.

[212 ideal-witness cases and 52 false-inside cases](https://github.com/metalogiclabs/ORB_SLAM3/actions/runs/52082012245) · [All-direction enclosures](https://github.com/metalogiclabs/ORB_SLAM3/actions/runs/52082267035). Even when both readings equal the reference, the old test still requires absolute error greater than 50 mm plus the larger allowance. All 212 errors fell inside that blind interval. The stronger calculation permits every planar mounting direction with horizontal radii at most 233 and 97 mm. The distance change cannot exceed the lever chord. The original trigonometric allowance therefore bounds the possible change by 0.466 or 0.194 times its turn term. The generated Lean cases verify the integer inequalities even with outward rounding. They assume the archived values, calibrated radii and geometric bounds. They do not formally verify the sensor data, real trigonometry or Python conversion.

[Reference sensitivity](https://github.com/metalogiclabs/ORB_SLAM3/actions/runs/52081652724). 208 of the 212 were underestimates. Linear translation interpolation with orientation SLERP left 144 above threshold at the nominal timestamp and 129 above threshold at all of −10, 0 and +10 ms. Comparing against the robot base instead would remove 81 and add seven, but changes the target physical point. Neither control changes the primary scores. The café reference is based on offline laser SLAM, so these are benchmark discrepancies, not independently proven camera tracking failures.

[Precision theorem](Precision.lean) · [Checked counts](https://github.com/metalogiclabs/ORB_SLAM3/actions/runs/52082438294). With two valid symmetric bounds a,b and arbitrary signed errors in their intervals, guaranteed dual rejection requires and suffices that the true error exceed 50 + 2 max(a,b) mm. One arbitrary witness can veto a rejection. The median historical error was 59.40 mm. If both genuinely had 5 mm bounds, 98 of 212 would be guaranteed detectable. At 20 mm only seven would. This describes worst-case guarantees, not observed recall or a prescription to reduce a budget.

## Blind transfer

[OpenLORIS-Scene](https://lifelong-robotic-vision.github.io/dataset/scene) by Shi et al. supplied office1-3, office1-4 and cafe1-2. [Native runs](https://github.com/metalogiclabs/ORB_SLAM3/actions/runs/52081223420) · [Isolated retry](https://github.com/metalogiclabs/ORB_SLAM3/actions/runs/52082142117/job/161041203751) · [Sensor acquisition](https://github.com/metalogiclabs/ORB_SLAM3/actions/runs/52081259727) · [All six seals and scores](https://github.com/metalogiclabs/ORB_SLAM3/actions/runs/52082178940) · [Independent format check](https://github.com/metalogiclabs/ORB_SLAM3/actions/runs/52083272668).

The same ORB binary and RTAB-Map 0.23.14 live adapter processed the three recordings. The initial office1-4 ORB process aborted with exit 134. An isolated retry used the same settings and completed. Cause unresolved. The first complete native outputs were selected by job status, with the original café output retained. A redundant café retry was excluded. No label was used to select runs. The jobs compared input hashes and sealed predictions on all recordings before decoding references. This is procedural blinding within one team. Two arithmetic implementations used shared odometry and ICP poses. Separate reference scoring used standalone trajectory files and bag transforms. The reference formats describe the same reference system. Only the office reference has external motion capture.

All 7,695 reported engine pairs were replayed before scoring. 7,675 matched the reference, of which 7,663 had both witnesses. ORB reported 2,607 of 2,698 café frames, RTAB all 2,698. Missing tracking is outside the reported-pair denominator. No large map change was detected on these recordings. The tests concern reported displacement, not absolute localization or recovery from a new map merge.

| Fresh recording | Engine | Complete scored pairs | Errors | Original hits | Geometry hits | Combined hits | Combined false inside |
|---|---|---:|---:|---:|---:|---:|---:|
| office1-3 | ORB | 349 | 0 | 0 | 0 | 0 | 0 |
| office1-3 | RTAB | 349 | 4 | 0 | 0 | 0 | 0 |
| office1-4 | ORB | 847 | 2 | 0 | 0 | 0 | 0 |
| office1-4 | RTAB | 847 | 12 | 3 | 3 | 5 | 0 |
| cafe1-2 | ORB | 2585 | 171 | 0 | 0 | 0 | 67 |
| cafe1-2 | RTAB | 2686 | 178 | 5 | 5 | 9 | 85 |
| Total | Both | 7663 | 367 | 8 | 8 | 14 | 152 |

Original and geometry-only alarms occurred at the same eight RTAB endpoints. No false alarm occurred in either arm. False inside counts fell from 16 to 13 with transport only. The combined arm gained six hits but issued 152 false inside verdicts. On 223 unique café windows both smaller allowances failed simultaneously. Neither arm is a reliable clearance mechanism.

On 1,196 unique motion-capture intervals mean absolute error of the wheel/laser midpoint fell from 8.98 to 3.62 mm. Both versions already had zero physical midpoint errors above 50 mm there. On 2,686 unique complete café intervals the mean fell from 14.01 to 13.11 mm and threshold errors fell from 86 to 81, with five rescued and none introduced. These are physical estimates, not changes in either tracker. The [same MathGraph claims](offset-holdout.sh) were [replayed](OffsetHoldout.txt) on the held-out files. The strict reduction claim cannot pass on the office sequences because the initial count is already zero. Café passes the decrease test and fails clearance.

## Disposition

Retain the rigid-point transformation as a measurement correction. Reject automatic clearance and the smaller uncertainty policy. Every historical miss is consistent with an alarm that lacks sufficient resolving power, even if its inputs were exact. Better geometry does not establish better detection. The next useful test is independent high-precision displacement during rapid turns, with synchronized timestamps and a verified error bound, before making another clearance claim. No upstream code was changed.
