"""Export the 975 simulated replays to an isolated copy of the static site."""

import base64
import gzip
import json
import shutil

import numpy as np

from lab import ROOT, real
from study import RESULT

D = ROOT / "build/site"


def pack(buf):
    return base64.b64encode(gzip.compress(buf, compresslevel=5, mtime=0)).decode()


def main():
    shutil.copytree(ROOT / "docs", D, dirs_exist_ok=True)
    vals = np.load(RESULT / "study.npz")
    ctrl = np.loadtxt(RESULT / "branches.csv", skiprows=1, delimiter=",").reshape(
        -1, 2, 10
    )
    arm = vals["arm"].reshape(325, 2, 81, 15)
    guard = np.load(RESULT / "guard.npy")
    arm = np.concatenate([arm, guard[:, None]], axis=1)
    cp = np.loadtxt(RESULT / "stress.csv", skiprows=1, delimiter=",")
    sc = cp[cp[:, 0] == 1]
    stats = np.concatenate(
        [ctrl[:, :, [3, 4, 5, 9]], sc[:, None, [4, 5, 6, 9]]], axis=1
    )
    spread = np.loadtxt(RESULT / "spread.csv", skiprows=1, delimiter=",")
    alt = np.loadtxt(RESULT / "alternative.csv", skiprows=1, delimiter=",")
    ranks = []
    for k in (1, 2, 6, 12, 8):
        if k == 1:
            q = stats
            ranks.append([k, q[:, :, 3].sum(0).tolist(), q[:, :, 2].mean(0).tolist()])
        else:
            rows = alt if k == 8 else cp[cp[:, 0] == k]
            v1 = rows.reshape(325, 3, 11)
            ranks.append([k, v1[:, :, 9].sum(0).tolist(), v1[:, :, 6].mean(0).tolist()])
    w = np.loadtxt(RESULT / "wrench.csv", skiprows=1, delimiter=",")
    fn = np.loadtxt(RESULT / "weight2_driver.csv", skiprows=1, delimiter=",")[:, 3]
    forces = np.column_stack(
        [np.convolve(f, np.ones(15) / 15, "valid")[::3] for f in (w[:, 1], w[:, 2], fn)]
    )
    v = dict(
        ranks=ranks,
        forces=forces,
        stats=stats,
        spread=spread,
        real=real[::10],
        nominal=vals["nominal"],
        joint=vals["joint"],
        xy=vals["xy_only"],
        cloud=vals["cloud"],
        stopped=sc[:, -1],
        motion=pack(arm.astype("<f4").tobytes()),
    )
    data = {
        k: (np.round(x, 7).tolist() if isinstance(x, np.ndarray) else x)
        for k, x in v.items()
    }
    data["real"] = [
        [round(x, 4), round(y, 4), round(theta, 3)] for x, y, theta in data["real"]
    ]
    data["forces"] = [[round(n, 2) for n in row] for row in data["forces"]]
    (D / "data.js").write_text(
        "window.LAB=" + json.dumps(data, separators=(",", ":")) + ";"
    )
    for f in (ROOT / "docs").glob("*.csv"):
        shutil.copyfile(RESULT / f.name, D / f.name)
    shutil.copyfile(RESULT / "sweeps.js", D / "sweeps.js")
    print("Exported 325 × 3 replays to build/site.")


if __name__ == "__main__":
    main()
