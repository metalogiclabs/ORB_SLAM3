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
