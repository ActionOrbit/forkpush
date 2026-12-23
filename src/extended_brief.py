"""Build a figure and a LaTeX table from the extended simulations."""

import json
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt

root = Path(__file__).resolve().parents[1]
(root / "build/paper").mkdir(parents=True, exist_ok=True)
D = json.loads(
    (root / "results/sweeps.js").read_text().split("=", 1)[1].strip().rstrip(";")
)
fig, axes = plt.subplots(1, 2, figsize=(9, 3.3), layout="constrained")
for ax, family, title, xlab in zip(
    axes,
    ["gain", "delay"],
    ["A   Feedforward gain", "B   Pose feedback delay"],
    ["Velocity multiplier", "Delay (ms)"],
):
    for rank, color, marker in zip(
        ["1", "2", "6", "8", "12"],
        ["#284bdc", "#7956bd", "#06806d", "#de5619", "#384258"],
        ["o", "v", "s", "^", "D"],
    ):
        items = D[family][rank]
        ax.plot(
            [float(k) for k in items],
            [v[0] for v in items.values()],
            marker=marker,
            ms=4,
            c=color,
            label=rank,
            lw=1.6,
        )
    ax.spines[["right", "top", "left"]].set_visible(False)
    ax.grid(axis="y", color="#d7dfec")
    ax.set_axisbelow(True)
    ax.set_ylim(0, 50)
    ax.set_xticks([float(k) for k in items])
    ax.set_xlabel(xlab)
    ax.set_title(title, loc="left", fontsize=12, weight="bold", color="#111b36")
axes[0].set_ylabel("Passes out of 325")
axes[1].legend(
    ncol=5,
    loc="lower center",
    frameon=False,
    handlelength=1,
    columnspacing=1,
    fontsize=9,
    title="Contact fit",
)
fig.savefig(root / "build/paper/extended.pdf")
with (root / "build/paper/reset.tex").open("w") as f:
    print(r"\newcommand{\resetrows}{%", file=f)
    for r in ["1", "2", "6", "8", "12"]:
        row = [r]
        for k in ("0|0", "2|0", "-2|0", "0|2", "0|-2"):
            a = D["gain"][r]["1.0"] if k == "0|0" else D["pose"][r]["1|" + k]
            b = D["clearance"][r]["1|" + k]
            row.append(f"{a[0]} / {b[0]}")
        print(" & ".join(row), r"\\", file=f)
    print("}", file=f)
