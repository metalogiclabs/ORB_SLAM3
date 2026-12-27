# Shortest collision-free localization probes

[Planner](active.py) · [Lean](Active.lean) · [Independent graph checker](active-check.js) · [Independent scorer](active-replay.py)

We minimize the length of a single fixed path for every starting hypothesis. State consists of the relative cell and the still indistinguishable pairs. Intersect the candidate free maps before moving. Delete pairs whose observations disagree. Breadth-first search terminates on an empty pair set or exhaustion. Finite maps, deterministic observations, four cardinal translations, no turning cost, no contingent branching. A 10 mm radius disc translating along adjacent 40 mm cell centers stays in their union with at least 10 mm clearance from the exterior. This assumes exact motion and static obstacles. Obstacles are in the planning maps only. The renderer presents a textured reference plane, independent of floor obstacles.

[Lean and first certificates](https://github.com/metalogiclabs/ORB_SLAM3/actions/runs/52050757903) prove the abstract distance-label lower bound, matching witness sufficiency, closed unreachable set criterion and indistinguishable observations obstruction. JavaScript separately reconstructs reachable partitions, checks all outgoing inequalities, and checks the path against the least goal distance. The concrete maps, edge geometry, Python and checker are outside Lean. No universal resolving movement exists.

[Obstacle control](https://github.com/metalogiclabs/ORB_SLAM3/actions/runs/52050898236) holds the distinguishing cell 80 mm away. Growing a barrier in just one candidate changes the common minimum through 80, 160, 240, 320 and 400 mm to impossible.

## Native transfer on synthetic motion

Fresh random four-way scenes, one hidden location each. A sixth scene with twins is rejected before rendering per panel. RGB-D frames were synthesized along the chosen path. The code reads one binary center pixel per stop. The tracker supplies relative pose validation only, requiring every pairwise distance discrepancy below 20 mm. Absolute identification comes from the marker sequence. Other pixels, adaptive policies and arbitrary continuous paths are outside the minimum. Inputs and labels generated together but distributed separately. Scoring after both predictions. No third-party custody.

[Initial](https://github.com/metalogiclabs/ORB_SLAM3/actions/runs/52050672208) five paths of 200 mm. ORB 5 correct. RTAB 1 correct, 4 deferred. [Timestamp inspection](https://github.com/metalogiclabs/ORB_SLAM3/actions/runs/52051061652) found missing frame 5 in four stationary holds. Superseding protocol allows earlier poses within the same dwell only for byte-identical RGB and depth. This is a post-panel association change. No engine-specific adjustment or threshold change.

[Fresh holdout](https://github.com/metalogiclabs/ORB_SLAM3/actions/runs/52051198530) in scene order 240, 160, 200, 200, 240 mm. Both engines passed 5/5. Maximum pairwise discrepancies ORB 9.98 mm and RTAB 2.66 mm. [Independent replay](https://github.com/metalogiclabs/ORB_SLAM3/actions/runs/52051458203) reconstructed all 20 decisions including deferrals. Same scenes across engines, five trials per panel. No robot was commanded. Unknown physical transfer, real obstacle clearance, perceptual noise, and unmodeled hypotheses.
