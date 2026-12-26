# What can a camera check about its own trajectory?

A ten-frame chord measures net translation in millimetres. It is invariant to a rigid change of origin and axes. It ignores orientation, motion between endpoints, and absolute pose. This experiment evaluates that one claim. It cannot establish correct localization.

## Qualification boundary

Frozen OpenCV estimator in witness.py and decision in decide.py. The camera model, interval, threshold and acceptance tests are identical for every run. Inputs are full-resolution Freiburg 1 RGB-D pairs and estimated positions. The detector receives no reference positions. The historical ORB-SLAM3 archives are conditioned on tracking status and availability of ground truth when originally exported. claims.py keeps only frame number and estimated xyz. RTAB-Map 0.23.14 exports graph poses with no ground truth file in its input directory. These are offline pose estimates. No live timing guarantee.

An independent registration implementation tracks corners both ways and fits PnP with depth at each endpoint. The forward and reverse estimates share camera calibration, images and scene. They are a single failure domain. Require both fits to pass and differ by at most 20 mm. Alarm only if both estimates put the claim more than 70 mm away on the same side. Inside requires both differences at most 30 mm. Otherwise abstain. The 50 mm target and 20 mm witness budget are experimental choices. They are unrelated to any safety standard.

Independent.lean proves interval rejection, containment, and an exact count condition. Given up to f faulty sources, *every* acceptable world must conflict with at least f+1 source reports before it can be rejected. The bound is tight in the abstract model. To avoid a vacuous alarm one must also have a feasible world. For this monitor both decisions require that at least one of the two estimates be within 20 mm. No premise establishes that from agreement. A counterexample to that premise invalidates any unconditional assurance. Integer proof units and idealized intervals do not verify floating point or the truth of any sensor reading.

## Reproduction

Use the pinned GitHub Actions revisions for the original three sequences and later two. transfer.sh takes sequence, native run ID, estimate run ID. Use Python 3, numpy 2.2.6, Node and gh with read access to the Actions artifacts. The scorer associates RGB timestamps greedily to unused reference poses within 20 ms. It does not interpolate. Differences near a decision boundary can reflect time offsets. The forecast hash is created before the reference artifact is downloaded. recount.js independently repeats pose indexing, timestamp matching, classification and counts. It shares the stored image estimates. The split is procedural and the same research team controls the pipeline.

Score fields count overlapping windows, not independent trials. bad means absolute difference of estimated and reference chord lengths exceeds 50 mm. good includes equality. unknown counts abstentions. Missing references are excluded from denominators. For detection, recall uses every bad scored window including abstentions. Report false clearances separately. For control.py the factor-of-two perturbation is algebraic and post-score. A separate native control halves camera depths before running RTAB-Map, preserving the raw input for the checker. Neither control is spontaneous failure evidence.

Do not authorize robot motion based on an inside decision. The data already include shared false clearances and a false alarm even with close directional agreement.

## Results, 27 Dec 2026 NZ

**Reject the unqualified localization claim.** Offline motion-error detection partially succeeded. Ground truth is absent from detector inputs. The 20 mm validity premise failed in practice.

| Natural windows | Scored | Over 50 mm | True alarms | False alarms | False inside | Abstained on bad |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| ORB-SLAM3 | 102272 | 6272 | 832 | 19 | 97 | 5343 |
| RTAB-Map | 3958 | 46 | 0 | 1 | 5 | 41 |

ORB-SLAM3 uses 160 historical native trajectories from four sequences, pooling baseline and historical #1024 candidate. RTAB-Map uses five fresh native trajectories. 23 RTAB-Map windows lacked paired reference poses. This is not a head-to-head ranking. ORB-SLAM3 alarms on rpy and room include repeated decisions on the same images, so 832 is not a count of independent incidents.

The original rpy frames 38–48 gave 87.46 mm forward and no reverse fit, so the monitor abstained. On xyz 426–436 it incorrectly flagged 165.96 mm when the reference was 159.37 mm. Both witnesses agreed at 266.30 and 264.91 mm. Agreement alone cannot establish a bound. On desk, changing only the depth delivered to RTAB-Map by a factor of one half produced 472 bad windows out of 563. The same detector found 253, abstained on 219 and made zero false alarms. This does not supersede the natural result.

- First wave [native](https://github.com/metalogiclabs/ORB_SLAM3/actions/runs/51966195520), [estimates](https://github.com/metalogiclabs/ORB_SLAM3/actions/runs/51966465501), [score](https://github.com/metalogiclabs/ORB_SLAM3/actions/runs/51967153250), rpy, desk and xyz. ORB-SLAM3 xyz was excluded because it was Freiburg 2 and used a different camera. Initial evaluation 51966867003 failed on an omitted scorer CLI argument. The correction left predictions untouched.
- Held-back desk2 and room [native](https://github.com/metalogiclabs/ORB_SLAM3/actions/runs/51967559866), [estimates](https://github.com/metalogiclabs/ORB_SLAM3/actions/runs/51967563514), [score](https://github.com/metalogiclabs/ORB_SLAM3/actions/runs/51967639754). Recording selection followed the first results. No tuning.
- [Half-depth](https://github.com/metalogiclabs/ORB_SLAM3/actions/runs/51967636836), [control scoring](https://github.com/metalogiclabs/ORB_SLAM3/actions/runs/51967692389), [Lean](https://github.com/metalogiclabs/ORB_SLAM3/actions/runs/51966975247). See [evidence inventory](motion-results.json). Archive downloads depend on GitHub retention.
