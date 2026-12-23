# Reproducing ForkPush

[Project](README.md) · [Paper source](paper/) · [Published PDF](docs/study.pdf) · [Interactive comparison](https://actionorbit.github.io/forkpush/#sweeps)

Choose a starting point according to the evidence you want to inspect.

| Question | Command | Requirements |
| --- | --- | --- |
| Are the published tables internally consistent? | `make verify` | Python 3.11, Make, no downloads |
| Can I recreate the two counterexamples in physics? | `make smoke` | Python environment below, one recording |
| Can I refit the model and rerun every command? | `make reproduce` | Same environment, CPU time for all sweeps |
| Can I compile the manuscript? | `make paper` | Make and Tectonic, no simulation |

Run commands from the repository root. Examples use a POSIX shell. The reference environment is CPython 3.11 on Apple Silicon. No GPU, display server, camera or robot is required.

## 1. Check the release offline

```bash
git clone https://github.com/ActionOrbit/forkpush.git
cd forkpush
git rev-parse HEAD
make verify
```

After cloning, the verification step works offline. Record the commit ID with any replication results. Without Make, run `python3 scripts/check.py published`.

The checker validates the [ten reference checksums](scripts/expected.sha256), recomputes the controller counts and compares the sweep summary and paired success maps to [the browser data](docs/sweeps.js). It writes a scratch file to `build/verified.js`. It does not run MuJoCo.

Expected highlights

```text
Verified 48,750 rows and 4,875 baseline matches.
Fit 1 | position, feedforward, stop: [32, 26, 27] of 325
Mean probe errors (mm): [5.95, 0.23]
```

## 2. Install and run the small experiment

```bash
python3.11 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
make smoke
python examples/push.py --heading -6 --stroke 2
python examples/push.py --heading -8 --stroke -4
```

If you use uv, replace the first three lines with `uv venv --python 3.11`, `source .venv/bin/activate` and `uv pip install -r requirements.txt`. Use `make smoke PYTHON=python` if the activated interpreter is named python.

The smoke test calls [fetch.py](scripts/fetch.py) to download the [original MIT MCube recording](https://raw.githubusercontent.com/mcubelab/push-est-public/334c7a1fa48ca5bbf9c22b87600a7681756f0915/catkin_ws/src/pnpush_planning/src/analyze/matlab/motion_surface=plywood_shape=hex_a=0_v=150_i=1.000_s=0.000_t=-0.349.json) to `data/hex.json`. The SHA-256 is `a1bb50b2f6efcf08084515ced01c50eedbd9b84ae7b792dad1e51dc64b1f35b3`. The script checks existing files before reuse. Transfer that file to the same path for an offline run. The [Panda collision model](assets/) ships with this repository.

For the first example the output should look like this.

```text
Heading -6 deg | stroke +2 mm
Controller       Probe MAE     Final XY    Final yaw    Result
Position          6.19 mm      2.81 mm     4.15 deg    PASS
Feedforward       0.22 mm      6.18 mm     2.01 deg    MISS
```

The second example switches from a miss to a pass. The yaw error drops from 6.63° to 4.95°. The example and smoke tests use the published rank-one parameters to bypass calibration. The full experiment estimates them again.

## 3. Rerun calibration, control and sensitivity experiments

```bash
make reproduce
```

This runs the stages below in order. To split the work, run `make primary` and later `make extended` in the same checkout. The runners use up to six worker processes. Each writes to `results/` or `build/`. Keep a copy of those two directories before experimenting with new settings. Rerunning a stage replaces its generated files. The released reference CSVs in `docs/` stay untouched.

| Order | Runner | Output and purpose |
| ---: | --- | --- |
| 1 | [study.py](src/study.py) | 1,001 contact fits, 650 paired arm executions, 3,900 prescribed-driver replays. Saves study.npz and per-command spread. |
| 2 | [control.py](src/control.py) | 325 rank-one stops and 2,925 trials at fits 2, 6 and 12. Saves stress.csv and guard.npy. |
| 3 | [checkstep.py](src/checkstep.py) | 975 trials with a 0.5 ms physics step. |
| 4 | [figures.py](src/figures.py) | Figures 1–3 and wrench.csv for the force diagnostic. |
| 5 | [forcefit.py](src/forcefit.py) | 1,001 alternate driver fits. Saves forcefit.csv and selected force traces. |
| 6 | [alt.py](src/alt.py) | 975 trials for the force-weighted fit, rank 8. |
| 7 | [extensions.py](src/extensions.py) | 11,375 gain, 8,125 delay and 13,000 initial-pose runs. |
| 8 | [clearance.py](src/clearance.py) | 16,250 runs with a collision-free approach. |
| 9 | [check.py](scripts/check.py), [extended_brief.py](src/extended_brief.py) | Compare all ten result tables, rebuild sweep summaries, Figure 4 and Table 4. |

To rerun a stage, use `python src/NAME.py` with the filename above after its prerequisites finish. Run `make compare` when all ten CSVs exist. To repeat only the primary checks, use `python scripts/check.py primary`. After changing an upstream stage, rerun dependent stages before interpreting the results.

### Expected outcomes

The selected pose fit has support friction 0.2, effective radius 0.021 m and probe friction 0.1. Over 401–800 ms on the same trace, it gives 2.336 mm mean position error and 1.142° mean yaw error. The measured and simulated mean force magnitudes over 230–470 ms are 4.07 N and 2.06 N.

| Contact fit | Position | Feedforward | Goal stop |
| ---: | ---: | ---: | ---: |
| 1 | 32 | 26 | 27 |
| 2 | 25 | 16 | 16 |
| 6 | 28 | 28 | 43 |
| 8, exploratory | 29 | 30 | 47 |
| 12 | 31 | 27 | 38 |

Each cell counts passes out of 325 at 800 ms. The primary experiment covers fits 1, 2, 6 and 12. Fit 8 was chosen after the force mismatch was observed. The 48,750 extended runs include 4,875 repeats of those five fits and three baseline policies. Both scoring times belong to the same rollout. None of these counts are independent real-world samples.

The comparison checks matching CSV headers and ordered rows, exact labels and identifiers, and an absolute tolerance of 0.00001 in each continuous field's reported units. It checks the selected model and force summaries against the paper, then regenerates the web tables. Baseline repeats must agree within 0.000001 in mm or degrees. Floating-point and contact-solver differences can affect borderline decisions across platforms. If a comparison fails, record the first mismatched row, OS, CPU, Python and package versions before changing any threshold.

## 4. Build the manuscript and viewer

```bash
make paper
# After make reproduce
make paper-from-results
make replay
python -m http.server 8001 --bind 127.0.0.1 --directory build/site
```

The reference build uses the figures in [paper/](paper/) and produces `build/reference/study.pdf`. The second build uses regenerated figures and Table 4 to create `build/paper/study.pdf`. Tectonic may need a network connection to retrieve TeX packages. Text and Tables 1–3 are authored in LaTeX. See [paper/README.md](paper/README.md) for their data sources.

Open [the rebuilt site](http://127.0.0.1:8001). It uses newly generated 81-frame states for 325 commands and three controllers on fit 1. The visual mesh, site UI, film, reference PDF and preview are copied from the release. To view the published version directly, use `make serve` and open [port 8000](http://127.0.0.1:8000). The 3D viewer requires WebGL 2 and gzip DecompressionStream support.

## 5. Run a custom policy

```bash
make fetch
PYTHONPATH=src python - <<'PY'
import numpy as np
from env import ForkPush
from study import branch

env = ForkPush(feedforward=True)
obs, info = env.reset(seed=0)
for delta in np.diff(branch(-6, 2)[::10], axis=0):
    obs, reward, done, truncated, info = env.step(delta)
print(info)
env.close()
PY
```

Each action is a world-frame XY increment in metres, limited to ±0.003 per axis at 100 Hz. The commanded position is clipped to the workspace. At step 80 the agent earns one if the block is within 5 mm and 5° of the goal with zero forbidden contacts. Earlier rewards are zero. Reset options accept `goal` in world metres and radians and `params` as support friction, effective radius in metres and probe friction.

| Observation slice | Meaning |
| --- | --- |
| 0–11 | Seven arm angles, two fingers, block XY relative to its base and yaw |
| 12–23 | Corresponding velocities |
| 24–26 | World probe XYZ |
| 27–29 | World goal X, Y and yaw |
| 30–31 | Commanded probe XY |
| 32–33 | Normalized time and forbidden-contact flag |

## Interpreting the data

The heading rotates the measured probe path about its starting point. Nominal stroke changes multiply its displacement by `1 + extra_mm / 50`. This changes speed as well as distance. Controller codes 0, 1 and 2 denote position, velocity feedforward and goal stop. A delay of −1 disables stopping. A trigger time of −1 means the stop never fired.

In extended CSVs, `dy_mm` and `yaw_deg` change the starting block pose while the target stays fixed. The suffixes `800` and `1200` mark the two deadlines. `bad` counts unintended contact observations. In branches.csv the historical name `forbidden_steps` refers to that same counter. Tool MAE averages the first 81 probe positions. The clearance condition moves the probe 1.5 mm back along X and removes that offset smoothly over 150 ms. It changes early motion as well as initial contact.

All branches share a single measured reference. Only the original push has a measured outcome. The physical trial schedule optionally generated by `python src/protocol.py` after the primary run is a proposal. This repository contains no physical robot driver.
