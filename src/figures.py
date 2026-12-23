import matplotlib
import mujoco as mj
import numpy as np

from lab import BASE, ROOT, World, force, real, t, tip
from study import RESULT, save

matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.colors import ListedColormap

plt.rcParams.update(
    {
        "font.size": 9,
        "axes.spines.right": False,
        "axes.spines.top": False,
        "axes.edgecolor": "#a9bcc4",
        "axes.labelcolor": "#233649",
        "text.color": "#182c41",
        "xtick.color": "#38536a",
        "ytick.color": "#38536a",
        "pdf.fonttype": 42,
    }
)
P = ROOT / "build" / "paper"
P.mkdir(parents=True, exist_ok=True)
blue, teal, red, gold = "#203954", "#078472", "#d95628", "#ba7a0b"


def savefig(f, name):
    f.tight_layout(pad=0.5)
    f.savefig(P / (name + ".pdf"), bbox_inches="tight")
    f.savefig(RESULT / (name + ".png"), bbox_inches="tight", dpi=160)
    plt.close(f)


d = np.load(RESULT / "study.npz")
a = np.loadtxt(RESULT / "branches.csv", delimiter=",", skiprows=1).reshape(-1, 2, 10)
s = np.loadtxt(RESULT / "stress.csv", delimiter=",", skiprows=1)
b = np.c_[a[:, :, -1], s[:325, 9]]
e = World()
e.reset(d["models"][0])
simf = [0.0]
for k in range(800):
    e.d.mocap_pos[0, :2] = tip[k + 1]
    e.step()
    f = np.zeros(3)
    for j in range(e.d.ncon):
        w = np.zeros(6)
        mj.mj_contactForce(e.m, e.d, j, w)
        f += e.d.contact[j].frame.reshape(3, 3).T @ w[:3]
    simf.append(np.linalg.norm(f[:2]))
save("wrench", "time_ms measured_xy_N modeled_xy_N", zip(range(801), force, simf))
print("force 230:470", np.mean(force[230:471]), np.mean(simf[230:471]))
f, ax = plt.subplots(1, 3, figsize=(7.2, 2.15))
for nm, v, color in [
    ("Measured", real[::10], blue),
    ("Nominal", d["nominal"], gold),
    ("XY fit", d["xy_only"], red),
    ("Joint fit", d["joint"], teal),
]:
    ax[0].plot(
        (v[:, 0] - BASE[0]) * 1000, v[:, 1] * 1000, color=color, label=nm, lw=1.6
    )
    ax[1].plot(t[::10] * 1000, np.rad2deg(v[:, 2] - real[0, 2]), color=color, lw=1.6)
ax[0].set(xlabel="X displacement (mm)", ylabel="Y (mm)")
ax[0].legend(fontsize=6.6, loc="upper left", frameon=False, labelspacing=0.25)
ax[1].set(xlabel="Time (ms)", ylabel="Yaw change (deg)")
ax[2].plot(t * 1000, force, color=blue, lw=1, label="Sensor")
ax[2].plot(t * 1000, simf, color=teal, lw=1, label="Joint fit")
ax[2].set(xlabel="Time (ms)", ylabel="Planar force (N)")
ax[2].legend(frameon=False, fontsize=7)
for a1 in ax[1:]:
    a1.axvspan(180, 400, color=blue, alpha=0.06)
    a1.axvline(400, color=blue, lw=0.7, ls=":")
savefig(f, "fit")
f, ax = plt.subplots(1, 3, figsize=(7.2, 1.93), sharey=True)
for i, v in enumerate(["Position", "Feedforward", "Stop"]):
    ax[i].imshow(
        b[:, i].reshape(25, 13).T,
        origin="lower",
        extent=(-25, 25, -13, 13),
        cmap=ListedColormap(["#e1e8eb", teal]),
        interpolation="none",
    )
    ax[i].plot(0, 0, "+", color=blue, ms=7)
    ax[i].set(
        xticks=[-24, -12, 0, 12, 24],
        yticks=[-12, 0, 12],
        xlabel="Heading (deg)",
        title=f"{v}   {int(b[:, i].sum())}/325",
    )
    ax[i].set_xticks(range(-25, 26, 2), minor=True)
    ax[i].set_yticks(range(-13, 14, 2), minor=True)
    ax[i].tick_params(which="minor", length=0)
    ax[i].grid(which="minor", color="white", lw=0.45)
ax[0].set_ylabel("Stroke (mm)")
savefig(f, "maps")
f, ax = plt.subplots(1, 2, figsize=(7.2, 2.2))
for r, c in enumerate((blue, red)):
    v = a[:, r, :]
    ax[0].scatter(
        v[:, 5], v[:, 3], color=c, s=4, alpha=0.47, label=["Position", "Feedforward"][r]
    )
ax[0].set(xlabel="Mean probe tracking error (mm)", ylabel="Final XY error (mm)")
ax[0].legend(frameon=False, fontsize=7, loc="upper center")
for c, nm, color in zip(
    range(3), ["Position", "Feedforward", "Stop"], [blue, red, teal]
):
    counts = [b[:, c].sum()] + [
        s[(s[:, 0] == i) & (s[:, 3] == c), 9].sum() for i in [2, 6, 12]
    ]
    ax[1].bar(np.arange(4) + (c - 1) * 0.24, counts, width=0.22, color=color, label=nm)
ax[1].set(
    xticks=range(4),
    xticklabels=["1", "2", "6", "12"],
    xlabel="Calibration rank",
    ylabel="Passing branches",
    ylim=(0, 57),
)
ax[1].legend(
    frameon=False,
    ncol=3,
    fontsize=6.7,
    loc="upper center",
    handlelength=1,
    columnspacing=0.9,
)
savefig(f, "rank")
print(
    "fit loss",
    np.sort(np.loadtxt(RESULT / "calibration.csv", skiprows=1, delimiter=",")[:, 5])[
        [0, 11]
    ],
)
print(
    "spread quantiles",
    np.percentile(
        np.loadtxt(RESULT / "spread.csv", skiprows=1, delimiter=",")[:, 3], [50, 95]
    ),
)
print("rank 1 arm contact", a[:, :, 7].max(), s[:, 7].max())
