# Recovering a distance after a map change

[Prior coordinate audit](FrameAudit.md) · [Frozen rule and test plan](https://github.com/metalogiclabs/ORB_SLAM3/blob/59d7411bc3212f54af2c430f2835266ec08ab4d7/qualification/OpenLorisPlan.md) · [Decision function](repair.py) · [Historical records](RecoveredDistances.csv)

## Historical result

All ten errors above 50 mm fell below tolerance when the proposed distance was the arithmetic mean of the interpolated wheel and laser displacements. The other 15 stayed within tolerance. The claim is restricted to the magnitude of the camera displacement over ten associated frames. It supplies neither a direction nor a trajectory correction.

After the original two-channel alarm, selective visual correction had returned **unknown** in these 25 cases. All 25 disappeared as alarms. The ten mistakes would arise from accepting that unknown as a repair. The new code keeps the original alarm, a provisional estimate, and an optional bounded estimate separate.

| Prior trace and start | Prior error mm | Midpoint error mm | Minimum guaranteed radius mm |
|---|---:|---:|---:|
| 360-b 570 | 66.15 | 0.97 | 106.96 |
| slam-a 1837 | 62.26 | 10.43 | 120.89 |
| slam-b 1777 | 76.83 | 6.56 | 255.97 |
| slam-b 1778 | 90.60 | 3.08 | 255.87 |
| slam-b 1779 | 103.49 | 9.98 | 303.45 |
| slam-b 1780 | 322.02 | 2.92 | 346.18 |
| slam-b 1783 | 70.10 | 14.77 | 350.72 |
| slam-b 1784 | 68.44 | 16.01 | 353.47 |
| slam-b 1785 | 107.35 | 3.54 | 357.14 |
| slam-b 1786 | 93.99 | 5.30 | 335.41 |

These are overlapping intervals, with eight errors around one step. The sensor readings were inspected before choosing the rule. Wheel alone and laser alone also passed all 25 windows. Their largest errors were 19.95 and 27.50 mm respectively. The observed maximum midpoint error was 16.01 mm.

[Recovery](https://github.com/metalogiclabs/ORB_SLAM3/actions/runs/52048563284) · [Proposal replay](https://github.com/metalogiclabs/ORB_SLAM3/actions/runs/52049097017) · [Independent replay](https://github.com/metalogiclabs/ORB_SLAM3/actions/runs/52049266522). The first calculation disambiguated the reference magnitude using two archived absolute errors. A second, standard-library implementation fetched hash-matched TUM archives, associated the original reference timestamps and independently interpolated wheel and laser positions. All 25 pairs of errors agreed to four decimal places.

[MathGraph receipts](MathGraphDistance.json) and [local reproduction](replay-mathgraph.sh) use rounded records in a separate consumer. Three adopted tests check within-tolerance recovery, preservation and refusal to certify over-wide uncertainty. A negative control returning the previous visual estimate as certified failed the recovery and uncertainty tests while preserving the other 15. Restoration passed all three. This tests a reduced decision fixture. Full native inputs are checked separately.

## Minimum evidence

[Lean source](MinimumDistance.lean) · [Six theorems](https://github.com/metalogiclabs/ORB_SLAM3/actions/runs/52049338528). If at least one of two intervals is sound and its identity is unknown, either interval can contain the truth. Let L and H be the outermost feasible endpoints. Any estimate has worst-case error at least (H−L)/2. The unique minimax estimate is (H+L)/2. Hence some estimate is guaranteed within 50 mm exactly when H−L ≤ 100 mm. With equal symmetric source bounds e and readings w,l this becomes |w−l| + 2e ≤ 100 mm. Agreement alone cannot establish that condition. A new observation must rule out at least one member of every remaining pair separated by more than 100 mm.

The implementation clips the feasible lower endpoint to zero and additionally checks the original symmetric interval votes, which can conservatively withhold a certificate near zero. No failed historical correction had adequate evidence under the original uncertainty budgets. The proof uses integer endpoints and doubled centers, conditional on valid premises. It does not validate sensor budgets, registration, floating point or prove the Python code correct.

## Blind transfer protocol

[Shi et al., OpenLORIS-Scene](https://lifelong-robotic-vision.github.io/dataset/scene), ICRA 2020. The [archive reader](openloris.sh) pins the Hugging Face dataset revision. ORB-SLAM3 runs the same [RGB-D patch](rgbd-step.patch) and RTAB-Map uses a [live map/odometry adapter](rt-live.cc). Both receive the same D400 frames and aligned depth at recorded calibration. Global step, local step, change threshold, ten-frame chord, 50 mm tolerance and physical rules are shared. The decision policy was committed before either native forecast. A missing Python math import and build paths were fixed without changing the thresholds. The two trackers do not have the same internal tracking or reset semantics.

Office references use external motion capture. Café uses offline laser SLAM and shares the laser channel with the witness. The jobs compare source hashes, timestamps and calibration and seal all predictions before reference scoring. The ROS bags contain the reference channel. Forecast readers restrict which channels they deserialize. This is procedural blinding within one team. The [second implementation](rebuild-physical.py) rebuilds endpoint membership, global distance, interpolation, physical votes, midpoint and bound from saved observations. It shares scan poses and the local estimate, so independence stops short of rebuilding the native trackers or ICP.

An additional [positive control](stress.py) was committed before reference access. At every tenth starting index with a local estimate, it adds 4000 mm to the raw distance and 100 mm to the selective distance. These injected scalar faults are evaluated separately from natural tracking errors.

## Results without retuning

[Sensor replay](https://github.com/metalogiclabs/ORB_SLAM3/actions/runs/52049042445) · [ORB outputs](https://github.com/metalogiclabs/ORB_SLAM3/actions/runs/52049146825) · [RTAB outputs](https://github.com/metalogiclabs/ORB_SLAM3/actions/runs/52049682016) · [All seals and scores](https://github.com/metalogiclabs/ORB_SLAM3/actions/runs/52049780630) · [Numerical replay](https://github.com/metalogiclabs/ORB_SLAM3/actions/runs/52051129270) · [Residual audit](https://github.com/metalogiclabs/ORB_SLAM3/actions/runs/52051344322)

Both trackers reported poses for all 3,416 inputs per engine. Neither crossed the large coordinate-change threshold. Each engine had 3,386 ten-frame pairs, of which 3,345 matched the reference at both ends. The 41 exclusions per engine were on office1-2. Five scored pairs per engine lacked at least one witness. Three ORB pairs lacked a complete local chain. No raw dual-source alarm fired. Zero false alarms here is vacuous.

| Recording | Engine | Scored | Natural errors | Natural caught | Injected target cases repaired | Conditional bounds on injected targets |
|---|---|---:|---:|---:|---:|---:|
| office1-1 | ORB | 799 | 0 | 0 | 57/57 | 10 |
| office1-1 | RTAB | 799 | 0 | 0 | 61/61 | 13 |
| office1-2 | ORB | 848 | 0 | 0 | 60/60 | 8 |
| office1-2 | RTAB | 848 | 0 | 0 | 61/61 | 10 |
| cafe1-1 | ORB | 1698 | 77 | 0 | 135/138 | 16 |
| cafe1-1 | RTAB | 1698 | 135 | 0 | 130/133 | 15 |

The two office runs provide 239/239 successful injected target cases, with no natural positives. Café gives 265/271. A target is an injected raw alarm followed by a still-wrong residual estimate which the two-source rule no longer rejects. Together 504/510 proposed distances are in tolerance, with only 72 conditional bounded replacements and no observed breach among those 72. The different engines share witness values and inputs. These counts are neither independent trials nor a field reliability estimate. The unfiltered midpoint control on the measured windows with agreeing sensors fails 50/1697 times on café, and 0/1643 on office, using one count per common time pair.

The initial combined build recorded and uploaded ORB successfully before the RTAB link step failed. The RTAB-only job supplied installed library paths. Paired replay used those exact ORB artifacts. Earlier failed orchestration runs did not release the scoring gate. The final workflow independently reproduced 6,772 decisions. A byte discrepancy on office1-2 was reproduced by selecting different OpenBLAS kernels, with maximum numerical deviation below 0.000001 mm across tested replays and no discrete outcome changes. [Selected job evidence](OpenLorisEvidence.json).

## Decision and remaining counterexample

Of the 212 natural café engine-window errors, 48 time pairs failed in both engines. In 15 time pairs both visual estimates and the midpoint control were outside tolerance. The six injected misses are three common time pairs. At 880→890, 910→920 and 930→940 the proposed distances were 65.91, 62.06 and 71.41 mm against 124.64, 137.82 and 126.23 mm reference. None was certified. At 910→920 the wheel and laser readings were only 10.31 mm apart. Their common underestimate is invisible to an agreement test.

Warranted is bounded historical recovery, the conditional minimum theorem and procedural transfer of the unchanged scalar computation. Rejected is general natural-error detection or automatic acceptance of a midpoint. Natural map-jump recovery remains unqualified. Leave unsupported proposals provisional. The next discriminating experiment is to transform each sensor trajectory into the camera frame using measured extrinsics before computing displacement, then independently test turns with motion capture on an unseen platform. No post-score policy changes were made.