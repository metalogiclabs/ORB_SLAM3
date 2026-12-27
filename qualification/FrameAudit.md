# A moving map is not a moving camera

[Historical holdout](HoldoutResults.md) · [Instrumented pairs](https://github.com/metalogiclabs/ORB_SLAM3/actions/runs/52046365648) · [Bridge measurements](https://github.com/metalogiclabs/ORB_SLAM3/actions/runs/52046576949) · [Physical witnesses](https://github.com/metalogiclabs/ORB_SLAM3/actions/runs/52047257620) · [Control](https://github.com/metalogiclabs/ORB_SLAM3/actions/runs/52047372788)

On the original TUM Pioneer 360 trace, 571→572 spans 167.315 ms. The two camera poses returned by the running system differ by 4136.63 mm and 133.51°. The associated reference differs by **57.98 mm and 2.75°**. Wheel interpolation gives 50.38 mm and 0°, laser scan matching gives 36.46 mm and 0.39°. Both reject the distance as physical motion. Both exceed their nominal 2° angular budget on that pair. This retrospective one-step check uses the same sensor rules as the ten-frame experiment. Its indices are zero-based RGB/depth associations. The original live trace lacks internal events. The exact cause of that historical transition remains unknown.

## Reproduction

The [instrument](instrument.py) records the actual previous camera pose used in the motion model, tracker state via the public wrapper, inlier count, frame, map and change indices, last relocalization ID, and the beginning of merge or loop correction. Three paired real RGB-D replays all show a large coordinate change near the historical boundary with loop closing on. The frame varies with asynchronous execution. The reverse-order pair is B. The internal step is measured in the same execution as the corresponding public output.

| 360 replay | Ending frame | Public mm | Public ° | Refreshed prior shift mm | Local mm | Local ° | Reference mm | Reference ° |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| A | 582 | 3542.5 | 158.97 | 3540.1 | 47.8 | 1.37 | 51.48 | 1.53 |
| B | 602 | 3742.1 | 132.35 | 3742.7 | 1.6 | 0.08 | 0.17 | 0.05 |
| C | 578 | 3331.0 | 146.96 | 3323.1 | 22.7 | 0.67 | 11.08 | 0.47 |

Each enabled replay logged MergeLocal. No such large adjacent tracked jump appeared in the three disabled runs. Tracked counts on/off were 748/718, 760/723 and 751/761 out of 830. Missing pairs matter. Disabling loop closing is a diagnostic intervention only. Global map pose may legitimately change.

[UpdateLastFrame](https://github.com/UZ-SLAMLab/ORB_SLAM3/blob/4452a3c4ab75b1cde34e5505a36ec3f9edcdc4c4/src/Tracking.cc#L2781) updates the previous pose through its reference keyframe. [MergeLocal](https://github.com/UZ-SLAMLab/ORB_SLAM3/blob/4452a3c4ab75b1cde34e5505a36ec3f9edcdc4c4/src/LoopClosing.cc#L1550) can change the active map then reuse the old numeric ID. For camera-to-map poses A (saved), B (refreshed previous), C (current), the public difference A⁻¹C factors into A⁻¹B times B⁻¹C. Translation lengths do not add in general. [Lean](Coordinate.lean) [checked](https://github.com/metalogiclabs/ORB_SLAM3/actions/runs/52046469628) that the complete relative transform survives exactly when both poses receive the same invertible update. A change flag is insufficient in general. This does not verify tracking, C++ arithmetic or physical accuracy.

Merge entry precedes the large jump by one or two trace records in all three replays. Map ID stays 2 and big change stays 0 across each jump. Last relocalization IDs stay 497, 497 and 115 respectively. Camera tracking remains OK for the measured pair. The explanation is a change in the coordinates used for the previous pose. The quality of the global map alignment is a separate question.

The slam control has a different kind of large step at frame 793. A 1.911 s gap spans 566.39 mm of true motion. The raw estimates of 675.65 and 752.88 mm both exceed the tolerance, but the previous pose barely changes and a coordinate fix cannot remove that error. The laser witness is missing there. On the same run at 1852 a 1834 mm apparent jump becomes a 19.47 mm step against 20.01 mm reference. The historical slam trace also contains two independent boundaries at 1776 and 1846, with raw 4277.85 and 1737.19 mm against 10.73 and 18.73 mm reference. Both physical sources reject both as motion.

## Candidate and counterexample

[Native patch](rgbd-step.patch) · [Example](step.cc) · [Native jobs](https://github.com/metalogiclabs/ORB_SLAM3/actions/runs/52046933531) · [Paired scoring](https://github.com/metalogiclabs/ORB_SLAM3/actions/runs/52047038835) · [Physical checks](https://github.com/metalogiclabs/ORB_SLAM3/actions/runs/52047166391)

Apply the patch with git apply to upstream 4452a3c4ab75b1cde34e5505a36ec3f9edcdc4c4 and rebuild clients because the class layouts change. The fork stores a standalone patch to keep it separate from the half-resolution work. The [workflow](../.github/workflows/rgbd-step.yml) restores that revision of System.cc before building with the existing compatibility edits. Call GetLastRGBDStep immediately after TrackRGBD on the same thread. This optional camera-to-previous-camera transform uses the inverse of the tracker's motion model in non-inertial RGB-D mapping mode. It requires the motion-model path that refreshed the previous pose, consecutive frame IDs, increasing timestamps and both states OK. False means break the chain. A valid result can still have a large time gap or a tracking error.

A blanket switch to this kind of local integration is rejected. On the first three enabled 360 replays, ten-frame distance errors newly above 50 mm numbered 3, 11 and 6 on shared windows. The local estimate also corrected errors. The separate native runs test a [selective policy](select-step.py). Recover the coordinate change as public step times inverse local step. Only substitute the local step if this change exceeds 500 mm or 30°. These exploratory thresholds reuse the audit scale and have no universal justification. Keep all other increments unchanged and compose in order. The [extended Lean check](https://github.com/metalogiclabs/ORB_SLAM3/actions/runs/52047678744) proves that this factor is unique and a decision on it cancels the current pose for fixed saved and refreshed poses in exact arithmetic. Floating point and threshold choice are outside the proof.

[Selective scores](https://github.com/metalogiclabs/ORB_SLAM3/actions/runs/52047530512) · [Selective witnesses](https://github.com/metalogiclabs/ORB_SLAM3/actions/runs/52047582159)

The four new native executions used the same two recordings twice each. They yielded 5,389 valid steps (747 + 706 + 1,992 + 1,944), each checked against the independently recomputed relative transform from the trace within 0.05 mm and 0.005°. On 360 B the merge jump recurred at **exactly 571→572**, with 3886.7 mm and 164.97° apparent movement. The API yielded 50.9 mm and 0.94°. The absolute distance error fell from 3828.67 to 7.06 mm. Full translation vector error fell from 3858.90 to 45.14 mm. This reproduces the failure class at the original boundary, with a different transform.

## Paired reference results

Errors above 50 mm for translation and 5° for rotation. Distance and angle compare magnitudes. The last columns evaluate the translation norm and rotation angle of the reference-relative error transform. Reference poses matched one-to-one by time within 20 ms. Comparisons use only complete chains. All-local and selective use the same tracker outputs. The final column counts newly over-threshold windows in the four columns, respectively.

| Lag | Consumer | Distance | Angle | Vector | Rotation | Newly over |
|---|---|---:|---:|---:|---:|---|
| 1 | Public | 108 | 5 | 169 | 31 | — |
| 1 | All local | 103 | 0 | 162 | 26 | 3 / 0 / 4 / 0 |
| 1 | Selective | 103 | 0 | 165 | 26 | 0 / 0 / 0 / 0 |
| 10 | Public | 305 | 38 | 574 | 54 | — |
| 10 | All local | 277 | 2 | 518 | 19 | 16 / 0 / 31 / 1 |
| 10 | Selective | 280 | 2 | 558 | 18 | 0 / 0 / 0 / 0 |

5,346/5,385 one-frame and 5,041/5,220 ten-frame matched public windows supported comparison. Excluded ten-frame windows include 43 public distance errors and 10 corroborated alarms. The selective policy changed just five individual increments ending at 579 and 572 on 360 A and B, 1847 on slam A, 1787 and 2115 on slam B. Counts include overlapping windows and repeated recordings. Zero new threshold crossings allows smaller deteriorations. For instance the corrected step at 1847 still has 71.96 mm vector error despite 49.68 mm distance error.

Replaying the frozen wheel and laser rules on matched ten-frame windows gave 45 public alarms and 20 after either policy. Of the 25 alarms that vanished, **10 remained above 50 mm under selective correction** and 9 under all-local. The selective check abstained on 4853/5041. Preserve the original alarm and the revised verdict separately. A change from outside to unknown cannot establish successful repair.

## Decision

Warranted on these traces is the separation of an apparent jump into coordinate change and local motion. The selective consumer is a candidate. No blanket upstream change is warranted. This follow-up is diagnostic, with the same recording family and visible earlier results. The [original frozen two-engine holdout](HoldoutResults.md) concerns the witness rule only. No fresh blind transfer of this ORB-specific API to RTAB-Map is claimed. The next decisive test is a fresh platform with independently recorded motion, deliberate map corrections and real rapid motion. Freeze the gate first and account for all unsupported intervals.

[Selected CI log lines by run and job](FrameAuditEvidence.json) preserve measurements beyond artifact retention. For per-window replay, the workflows above use GitHub artifacts while retained. Scoring jobs seal predicted transforms before extracting reference trajectories. The later sensor replay uses those sealed outputs and the original locked sensor files.
