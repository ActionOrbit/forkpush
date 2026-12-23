<div align="center">

# ForkPush

**Does better tool tracking lead to better pushing?**

[Interactive playground](https://actionorbit.github.io/forkpush/) · [Film](https://actionorbit.github.io/forkpush/ForkPush.mp4) · [Research brief](docs/study.pdf) · [LaTeX](paper/) · [Reproduction guide](REPRODUCE.md)

[![Reproduce](https://github.com/ActionOrbit/forkpush/actions/workflows/reproduce.yml/badge.svg)](https://github.com/ActionOrbit/forkpush/actions/workflows/reproduce.yml)
![Python 3.11](https://img.shields.io/badge/Python-3.11-3349d7)
![MuJoCo 4.2.0](https://img.shields.io/badge/MuJoCo-4.2.0-087565)

[![A simulated Panda pushing the hexagonal part](docs/preview.png)](https://actionorbit.github.io/forkpush/)

</div>

We fit a planar contact model to one recorded MIT MCube push, then give a simulated Franka Panda **325 commands**. Each command changes the heading and stroke of the same measured probe path. The target is the measured block pose at 800 ms.

On the best pose fit, velocity feedforward reduced mean tool error from **5.95 to 0.23 mm**. It recovered 11 commands and lost 17. Changing the contact fit can reverse that ranking.

| Controller | Successful commands | Grid coverage |
| --- | ---: | ---: |
| Position with bias compensation | 32 / 325 | 9.8% |
| Velocity feedforward | 26 / 325 | 8.0% |
| Feedforward with a goal-aware stop | 27 / 325 | 8.3% |

A successful push ends within 5 mm and 5° of the target with no unintended contact. The stop rule gets the simulated block pose. Grid coverage describes this set of commands. All altered outcomes are simulated, and there are no new Panda hardware trials.

## Run a push

Use Python 3.11 and Make on macOS or Linux. The simulator runs on CPU without a display. The first smoke test downloads a single pinned MIT recording and checks its SHA-256. The arm collision model is included.

```bash
git clone https://github.com/ActionOrbit/forkpush.git
cd forkpush
python3.11 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
make smoke
python examples/push.py --heading -6 --stroke 2
```

| Command | Position control | Feedforward | Replay |
| --- | --- | --- | --- |
| −6°, +2 mm | 2.81 mm, 4.15° ✓ | 6.18 mm, 2.01° ✗ | [Overshoot](https://actionorbit.github.io/forkpush/?branch=124&mode=1&tol=5#lab) |
| −8°, −4 mm | 4.92 mm, 6.63° ✗ | 3.29 mm, 4.95° ✓ | [Recovery](https://actionorbit.github.io/forkpush/?branch=108&mode=1&tol=5#lab) |

Each cell reports final block position and yaw errors. The browser replays stored states. The Python example runs fresh MuJoCo trajectories and accepts intermediate headings and strokes.

## Reproduce the study

| Goal | Command | Output |
| --- | --- | --- |
| Check published results offline, Python standard library only | `make verify` | CSV checksums, pass labels and action maps |
| Refit and run primary experiments and controls | `make primary` | `results/`, Figures 1–3 |
| Run all experiments from scratch | `make reproduce` | Ten CSV comparisons, Figure 4 and reset table |
| Build the supplied [paper source](paper/study.tex) with Tectonic | `make paper` | `build/reference/study.pdf` |
| Compile after a full rerun | `make paper-from-results` | `build/paper/study.pdf` |
| Export fresh replays after a full rerun | `make replay` | `build/site/` |
| Serve the published site locally | `make serve` | [localhost:8000](http://127.0.0.1:8000) |

See [REPRODUCE.md](REPRODUCE.md) for the stage order, expected values, comparison tolerances, Gymnasium API and troubleshooting.

## Experiments and downloads

The [paired trials](docs/branches.csv) and [remaining main trials](docs/stress.csv) cover 3,900 arm executions. We also ran 975 [half-step checks](docs/halfstep.csv) and 975 [force-sensitive trials](docs/alternative.csv). The [1,001 calibration fits](docs/calibration.csv) and [12-model spread](docs/spread.csv) use a prescribed probe.

| Extended study | Conditions for each fit and command | Runs |
| --- | --- | ---: |
| [Gain](docs/gain.csv) | 0 to 1.5 in steps of 0.25 | 11,375 |
| [Observation delay](docs/delay.csv) | 0, 10, 20, 40 and 80 ms | 8,125 |
| [Initial pose](docs/pose.csv) | ±2 mm in Y or ±2° in yaw, two controllers | 13,000 |
| [Clear approach](docs/clearance.csv) | Four offsets and nominal pose, two controllers | 16,250 |

The 48,750 extended simulations include 4,875 baseline repeats. We score each once at 800 ms and again after holding the last command for 400 ms. On fit 6, delaying the stop observation by 20 ms reduced passes from 43 to 28, with 35 triggers in both conditions. [Compare fits and deadlines online](https://actionorbit.github.io/forkpush/#sweeps).

## Repository

| Path | Contents |
| --- | --- |
| [src/](src/) | MuJoCo scene, inverse kinematics, controllers, environment and experiment runners |
| [assets/](assets/) | Headless Panda MJCF, collision meshes and provenance |
| [paper/](paper/) | LaTeX manuscript, figures and generated table |
| [examples/](examples/) · [tests/](tests/) | Runnable controller comparison and regression checks |
| [scripts/](scripts/) | Pinned input download and reference comparison |
| [docs/](docs/) | GitHub Pages site, PDF, video, processed replays and reference CSVs |

## Attribution

The [MIT MCube dataset](https://mcube.mit.edu/push-dataset/index.html) is described by Yu et al., [More than a Million Ways to Be Pushed](https://arxiv.org/abs/1604.04038), IROS 2016. We use one plywood hexagon example. Its raw recording stays outside Git.

The Panda is derived from [MuJoCo Menagerie](assets/README.md) under [Apache 2.0](assets/LICENSE). The viewer uses [Three.js](docs/three-LICENSE.txt) under MIT terms. See [CITATION.cff](CITATION.cff) for project citation metadata. The PDF is a research brief.
