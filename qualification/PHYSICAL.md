# Does the accelerometer add information?

We froze two comparisons. First we reused the original five TUM Freiburg 1 recordings with known aggregate outcomes. The axis calibration uses only rpy, so report rpy separately. Then we selected two new recordings, plant and 360, and froze their RTAB-Map evaluations before seeing either output. No motion thresholds, calibration data or code changed between those two tests. All runs are offline. A second implementation in Node checks scoring from the same recorded estimates. It does not independently reproduce camera or IMU estimates.

## Physical measurement

The decision concerns error in net translation over ten associated frame indices. A bad window exceeds 50 mm absolute error in this distance. Reference timestamps are paired within 20 ms for scoring only. Positions alone do not test orientation, global drift or loop consistency. The original archives also condition inclusion on tracking and reference availability. Repeated runs and overlapping windows are dependent.

Take forward and reverse visual transformations on adjacent RGB-D frames. Use them to express accelerometer samples in a common local coordinate frame. Interpolate acceleration at image timestamps. Fit one of 48 signed permutations once on rpy, minimizing median vector disagreement with adjacent visual motion, without pose references. The selected axes are negative x, negative y and positive z. This is a fitted convention. Sensor clocks, lever arm, high-frequency content and bias variation are not calibrated. Visual rotation and depth still enter the method. This is an additional physical measurement, with shared failure modes.

For each component, write average velocity as the integrated measured acceleration plus an unknown affine function of interval midpoint. Its intercept represents initial velocity and its slope absorbs any constant world-frame acceleration offset, including gravity. Interpolate the residual between two adjacent five-frame velocity averages to reconstruct the middle ten frames. Calculation uses actual time spans and double trapezoidal integration. This needs five later frames. If any required transform is missing or time steps exceed 100 ms, the new checks abstain.

[Lean](Anchors.lean) proves uniqueness with two distinct exact anchors, ambiguity with one and failure with arbitrary curvature in the integer affine model. The proof does not validate the physical assumptions, numerical integration or sensor quality. The prior [conditional interval theorem](Independent.lean) still requires at least one direction within 20 mm. The data violate this premise.

## Controls

- old uses the original endpoint motion detector.
- chain composes adjacent camera transformations over the target interval.
- flanks uses the outer velocity measurements alone.
- inertial adds the time-aligned acceleration correction.
- shift uses the identical calculation after rolling accelerations by half a recording.
- joint variants require agreement between chain and the named check.
- guard accepts an old decision only if inertial agrees. The offline experiment computes all intermediate estimates, so it demonstrates a decision rule, not measured savings from selective sensing.

All methods use the original 20 mm directional agreement gate, 70 mm alarm separation and 30 mm inside threshold. A prediction of inside on a bad window is a false clearance. Absent estimates count as abstentions in recall. The distance statistics use only windows with available estimates and score the average of the two directions. They have different denominators from decision counts.

## Results

Fresh RTAB-Map runs, 1838 scored windows. All 123 bad windows occurred in 360. Plant added 1104 good windows. Counts pooled over the two recordings.

| Rule | True alarms | False alarms | False clearances | Correct inside | Unresolved bad | Unresolved good |
|---|---:|---:|---:|---:|---:|---:|
| Original |0|0|7|743|116|972|
| Camera chain |16|2|7|1434|100|279|
| Flanks |41|46|0|1012|82|657|
| Shifted |14|216|27|752|82|747|
| Inertial |35|2|0|1330|88|383|
| Chain and inertial |5|0|0|1257|118|458|

The inertial method achieved 94.6% alarm precision and 28.5% recall. The misaligned and omitted acceleration controls separate the value of the measured signal from taking more frames. The chain alone had lower median error on plant. On 360 the median distance errors in mm were 11.04 for inertial, 12.68 for chain, 18.73 for flanks and 38.56 for shifted.

The earlier recordings prevent extrapolating the observed zero false clearances. On rpy, the calibration sequence, the inertial method gave two false clearances for RTAB-Map, and its two estimates at 38–48 were 127 and 90 mm against a 12 mm reference. They failed the agreement gate. On the four earlier RTAB recordings excluding rpy it caught 17/33 with 23 false alarms. On ORB-SLAM3 desk, desk2 and room, requiring agreement between chain and inertial caught 1573/4080 with 26 false alarms and 25 false clearances. No new ORB-SLAM3 execution was performed in this extension.

The method uses real accelerometer data but requires camera-derived velocity anchors and rotation. It cannot guarantee integrity when camera or timing failures affect these together. A useful next test would withhold a wheel or independent velocity stream and select when to query it. No assertion of safe operation follows.

## Evidence

[All counters and digests](physical-results.json) · [Extraction](https://github.com/metalogiclabs/ORB_SLAM3/actions/runs/51970004542) · [Replay](https://github.com/metalogiclabs/ORB_SLAM3/actions/runs/51970242563) · [Lean](https://github.com/metalogiclabs/ORB_SLAM3/actions/runs/51970299769) · [Fresh native qualification](https://github.com/metalogiclabs/ORB_SLAM3/actions/runs/51970408276).

The initial desk guard job timed out waiting for extraction. [Direct replay](https://github.com/metalogiclabs/ORB_SLAM3/actions/runs/51970811385) and the subsequent successful retry produced identical decision counts. One shifted-control mean differed by about 3e-14 mm. The inventory uses direct replay for desk. GitHub artifact retention limits later downloads. See the physical, guard, anchors and physical-transfer workflow YAML files for executable protocols.
