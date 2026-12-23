# ForkPush

[Explore the interactive experiment](https://actionorbit.github.io/forkpush/) · [Watch the comparison](https://actionorbit.github.io/forkpush/ForkPush.mp4) · [Research brief](study.pdf)

**Does better tool tracking lead to better pushing?** On one calibrated model, velocity feedforward cut mean tracking error from 5.95 mm to 0.23 mm. Yet 26 of 325 commands reached the target, compared with 32 under position control. An alternative fit changed the counts to 30 and 29. This is a single-trace simulation study.

[![ForkPush interactive laboratory](preview.png)](https://actionorbit.github.io/forkpush/)

## Try two counterexamples

- [Overshoot at −6° and +2 mm](https://actionorbit.github.io/forkpush/?branch=124&mode=1&tol=5#lab) — the tool tracks closely but the part travels too far.
- [Recovery at −8° and −4 mm](https://actionorbit.github.io/forkpush/?branch=108&mode=1&tol=5#lab) — reduced angular error moves the result inside the goal.

Select a grid cell, switch controllers, then use the close-up view to inspect contact. The green outline is always the measured reference. The other inputs have no corresponding real outcomes. All browser replays use stored simulation states. No Panda hardware experiments were performed for this study.

## Evidence and credits

- [MIT MCube](https://mcube.mit.edu/push-dataset/index.html) and [Yu et al., IROS 2016](https://arxiv.org/abs/1604.04038). The reference visualization derives from one [plywood hexagon example](https://github.com/mcubelab/push-est-public/tree/334c7a1fa48ca5bbf9c22b87600a7681756f0915). Only processed plot and playback values are included.
- [MuJoCo Menagerie](https://github.com/google-deepmind/mujoco_menagerie/tree/main/franka_emika_panda). The visual mesh was converted and quantized for the browser. See [Apache 2.0 notice](Panda-LICENSE.txt).
- [Three.js](https://threejs.org/) is distributed under its [MIT license](three-LICENSE.txt).
- [Main paired runs](branches.csv) and [remaining main runs](stress.csv) total 3,900 simulations. The [half-step check](halfstep.csv) and [force-sensitive fit](alternative.csv) add 975 simulations each.
