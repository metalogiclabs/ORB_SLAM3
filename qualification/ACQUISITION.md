# Minimum evidence for a displacement decision

The claim concerns the magnitude of net displacement over ten associated frames, with 50 mm error allowed. It grants no permission to move. No movement was commanded. The earlier [sensor study](PHYSICAL.md) supplies the fixed reports and thresholds.

[Search](acquire.py) considers 27 combinations of inside, alarm and unknown. With at most one wrong definite report, a matching definite pair identifies the answer. Otherwise defer. Reproducing that fully informed decision on every completion prevents a free always-defer solution.

One directional camera fit or accelerometer correction costs one unit. Endpoint E costs 2, adjacent chain C costs 20 and accelerometer-assisted I costs 41 including C. Buy E and C. Stop if equal, even if both unknown. Otherwise add I for 21 more. I requires five future frames. This simulates purchases from precomputed tables, ignoring cross-window caching and unequal runtimes.

[Lean](Acquisition.lean) verifies the least sufficient cost for the dependency-closed menu. A clairvoyant selector pays 22 if E=C, otherwise 41 if C=I, otherwise 43. The deterministic policy has optimal worst-case excess 2 among normalized orders. I includes C and neither E nor C suffices alone. Lean also proves that if both truths can generate identical reports, only deferral is universally sound. The native sensors and independence assumption are outside the proof.

[ORB-SLAM3](https://github.com/metalogiclabs/ORB_SLAM3/actions/runs/51972780848) and [RTAB-Map](https://github.com/metalogiclabs/ORB_SLAM3/actions/runs/51972823377) ran fresh TUM data with camera-specific calibration. The fixed earlier rpy calibration uses no reference labels. [Blind scoring](https://github.com/metalogiclabs/ORB_SLAM3/actions/runs/51973155915) checks source and frame identity and seals predictions before fetching labels. JavaScript separately checks purchases and scoring from shared estimates. This is internal separation. Windows overlap. [Lean run](https://github.com/metalogiclabs/ORB_SLAM3/actions/runs/51973594719).

[Historical stress replay](https://github.com/metalogiclabs/ORB_SLAM3/actions/runs/51974425257) included repeated trajectories. Among 108,068 scored windows, 114 false clearances and 41 false alarms occurred even with all reports. E and C were jointly wrong 88 times. All three use imagery. The one-error premise fails empirically. Test a separately bounded source of displacement next, starting with the false clearances.

## Frozen transfer results

| Recording | Engine | Scored | Errors detected / present | Deferred | Wrong definite |
|---|---|---:|---:|---:|---:|
| fr1 floor | ORB-SLAM3 |1073|25 / 54|231|0|
| fr1 floor | RTAB-Map |925|0 / 0|143|0|
| fr2 desk | ORB-SLAM3 |2141|17 / 18|139|0|
| fr2 desk | RTAB-Map |2141|0 / 0|12|0|

Of 8200 possible engine windows, 356 lacked tracked endpoints and 1564 more lacked usable reference. All 7844 tracked windows cost 184160 versus 337292 modeled units for full acquisition, saving 45.4%. All decisions matched full. Random equal-budget selection (seed 2701) detected 40 versus 42 errors. Zero RTAB-Map positives leaves sensitivity unknown. No retuning. [Counts and artifact digests](acquisition-results.json).
