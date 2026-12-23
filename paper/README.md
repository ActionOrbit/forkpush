# ForkPush research brief

**When More Accurate Tracking Yields Fewer Successful Pushes**
[Six-page PDF](../docs/study.pdf) · [Project page](https://actionorbit.github.io/forkpush/) · [Replication guide](../REPRODUCE.md)

This is a project manuscript based on a single recorded push. It has no arXiv identifier.

## Compile a copy

From the repository root with Tectonic on PATH, run `make paper`. The PDF appears at `build/reference/study.pdf`. Tectonic may download TeX packages on first use. To use a LaTeX editor, import this entire directory, choose **study.tex** as the main document and compile twice with XeLaTeX. The bibliography is embedded.

## Trace the figures and tables

| Manuscript item | Inputs | Generator |
| --- | --- | --- |
| Fig. 1, action maps | Paired branches and goal-stop runs | [figures.py](../src/figures.py) |
| Fig. 2, paths, yaw and force | Calibrated trajectories and measured force | [figures.py](../src/figures.py) |
| Fig. 3, tracking and coverage | Paired branches and four fits | [figures.py](../src/figures.py) |
| Tables 1–2, model selection | baselines.csv, forcefit.csv and wrench.csv | [study.py](../src/study.py), [forcefit.py](../src/forcefit.py) |
| Table 3, counts | branches.csv, stress.csv | [control.py](../src/control.py) |
| Fig. 4 and Table 4 | Gain, delay, pose and clearance sweeps | [extended_brief.py](../src/extended_brief.py) |

[study.tex](study.tex) includes [extra.tex](extra.tex), which loads the generated rows in [reset.tex](reset.tex). All four PDF figures and the generated rows are included for standalone compilation.

After `make reproduce`, run `make paper-from-results` to compile with regenerated figures and reset rows in `build/paper/`. The narrative and Tables 1–3 are typeset in the source. They describe the published configuration and must be reviewed manually for new experiments. The build checks the reference results before compiling.
