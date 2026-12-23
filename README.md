# ForkPush · ActionOrbit

[Explore the interactive experiment](https://actionorbit.github.io/forkpush/) · [Watch the comparison](https://actionorbit.github.io/forkpush/ForkPush.mp4) · [Research brief](study.pdf)

**Does better tool tracking lead to better pushing?** On one calibrated model, velocity feedforward cut mean tracking error from 5.95 mm to 0.23 mm. Yet 26 of 325 commands reached the target, compared with 32 under position control. An alternative fit changed the counts to 30 and 29. This is a single-trace simulation study.

[![ForkPush interactive laboratory](preview.png)](https://actionorbit.github.io/forkpush/)

## Try two counterexamples

- [Overshoot at −6° and +2 mm](https://actionorbit.github.io/forkpush/?branch=124&mode=1&tol=5#lab) — the tool tracks closely but the part travels too far.
- [Recovery at −8° and −4 mm](https://actionorbit.github.io/forkpush/?branch=108&mode=1&tol=5#lab) — reduced angular error moves the result inside the goal.

Select a grid cell, switch controllers, then use the close-up view to inspect contact. The green outline is always the measured reference. The other inputs have no corresponding real outcomes. All browser replays use stored simulation states. No Panda hardware experiments were performed for this study.

## Extended experiments

[Explore all four experiments](https://actionorbit.github.io/forkpush/#sweeps) · [Read the extended brief](study.pdf)

We reran 325 commands on five contact fits. Each simulation follows one command for 800 ms and holds the last waypoint for another 400 ms. Each row includes both endpoints.

| Sweep | Settings per command and fit | Runs |
| --- | --- | ---: |
| [Feedforward gain](gain.csv) | 0 to 1.5 in steps of 0.25 | 11,375 |
| [Stop latency](delay.csv) | 0, 10, 20, 40 and 80 ms | 8,125 |
| [Initial block pose](pose.csv) | ±2 mm in Y or ±2° in yaw, two controllers | 13,000 |
| [Clear approach](clearance.csv) | Four offsets plus nominal, two controllers | 16,250 |

The 48,750 runs include 4,875 baseline repeats at the first scoring time. Full feedforward minimized mean tool error on all five fits and increased the pass count over position control on one. On fit 6, a 20 ms observation delay cut the stop controller’s pass count from 43 to 28. Its trigger count stayed at 35.

The original start can put the probe up to 0.66 mm inside the block. For the approach control we shifted the probe 1.5 mm back along X and blended that offset to zero over the first 150 ms with a half cosine. This changes the early trajectory as well as initial contact.

Run `python3 verify_extensions.py` from a checkout to validate baseline agreement, check pass labels, and rebuild `sweeps.js` from the CSVs with the standard library. This script verifies the exported tables. The physics runner is separate.

- `gain` multiplies the joint velocity term. Zero is position control. A delay of −1 disables the stop rule.
- `dy_mm` and `yaw_deg` describe initial offsets. The world-frame goal is held fixed.
- `tip_mae_mm` averages the original 81 samples through 800 ms. The columns ending in 800 and 1200 give final translation error, absolute yaw error, unintended contact count and binary pass at each time. A pass requires ≤5 mm, ≤5° and zero unintended contacts. A trigger time of −1 means the controller never held early.

## Evidence and credits

- [MIT MCube](https://mcube.mit.edu/push-dataset/index.html) and [Yu et al., IROS 2016](https://arxiv.org/abs/1604.04038). The reference visualization derives from one [plywood hexagon example](https://github.com/mcubelab/push-est-public/tree/334c7a1fa48ca5bbf9c22b87600a7681756f0915). Only processed plot and playback values are included.
- [MuJoCo Menagerie](https://github.com/google-deepmind/mujoco_menagerie/tree/main/franka_emika_panda). The visual mesh was converted and quantized for the browser. See [Apache 2.0 notice](Panda-LICENSE.txt).
- [Three.js](https://threejs.org/) is distributed under its [MIT license](three-LICENSE.txt).
- [Main paired runs](branches.csv) and [remaining main runs](stress.csv) total 3,900 simulations. The [half-step check](halfstep.csv) and [force-sensitive fit](alternative.csv) add 975 simulations each.
