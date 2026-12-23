"""Paired deterministic sweeps. Each row records the same run at two horizons."""

import csv
from concurrent.futures import ProcessPoolExecutor

import mujoco as mj
import numpy as np

from lab import World, real
from study import RESULT, branch

RANKS = (1, 2, 6, 8, 12)
GAINS = (0, 0.25, 0.5, 0.75, 1, 1.25, 1.5)
LAGS = (0, 10, 20, 40, 80)
OFFSETS = ((2, 0), (-2, 0), (0, 2), (0, -2))
HEADER = "rank heading_deg extra_mm family gain delay_ms dy_mm yaw_deg tip_mae_mm mm_800 deg_800 bad_800 pass_800 mm_1200 deg_1200 bad_1200 pass_1200 trigger_ms"


def score(a):
    diff = a.pose() - real[-1]
    xy = np.linalg.norm(diff[:2]) * 1000
    ang = abs(np.rad2deg(diff[2]))
    return [round(xy, 6), round(ang, 6), a.bad, int(xy <= 5 and ang <= 5 and not a.bad)]


def evaluate(a, p, path, gain, lag=-1, dy=0, yaw=0):
    a.setup(p, path)
    if dy or yaw:
        a.d.qpos[-2] += dy / 1000
        a.d.qpos[-1] += np.deg2rad(yaw)
        mj.mj_forward(a.m, a.d)
    history = []
    hold = None
    trigger = -1
    error = np.linalg.norm(a.d.site_xpos[a.hid, :2] - path[0])
    for i in range(0, 800, 10):
        if lag >= 0 and hold is None:
            history.append(a.pose() - real[-1])
            if i >= lag:
                e = history[(i - lag) // 10]
                if np.linalg.norm(e[:2]) < 0.0035 and abs(np.rad2deg(e[2])) < 3.5:
                    hold = path[i]
                    trigger = i
        a.drive(path[i + 10] if hold is None else hold, True, ff_gain=gain)
        error += np.linalg.norm(a.d.site_xpos[a.hid, :2] - path[i + 10])
    first = score(a)
    for _ in range(40):
        a.drive(path[-1] if hold is None else hold, True, ff_gain=gain)
    return [round(1000 * error / 81, 6), *first, *score(a), trigger]


def init():
    global arm, models
    arm = World(True)
    models = np.load(RESULT / "study.npz")["models"]


def batch(job):
    family, rank, h = job
    cases = {
        "gain": [(g, -1, 0, 0) for g in GAINS],
        "delay": [(1, d, 0, 0) for d in LAGS],
        "pose": [(g, -1, y, r) for g in (0, 1) for y, r in OFFSETS],
    }[family]
    rows = []
    for e in range(-12, 13, 2):
        path = branch(h, e)
        for case in cases:
            rows.append(
                [
                    rank,
                    h,
                    e,
                    family,
                    *case,
                    *evaluate(arm, models[rank - 1], path, *case),
                ]
            )
    return rows


if __name__ == "__main__":
    with ProcessPoolExecutor(6, initializer=init) as pool:
        for family in ("gain", "delay", "pose"):
            with open(RESULT / (family + ".csv"), "w", newline="") as fp:
                w = csv.writer(fp, lineterminator="\n")
                w.writerow(HEADER.split())
                for i, rows in enumerate(
                    pool.map(
                        batch,
                        [(family, r, h) for r in RANKS for h in range(-24, 25, 2)],
                    )
                ):
                    w.writerows(rows)
                    if i % 25 == 24:
                        print(family, i + 1, "/125", flush=True)
