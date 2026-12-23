"""Paired initial-pose sensitivity with a collision-free probe approach."""

import csv
from concurrent.futures import ProcessPoolExecutor

import mujoco as mj
import numpy as np

import extensions as exp
from extensions import HEADER, OFFSETS, RANKS, init
from study import RESULT, branch


def batch(job):
    rank, h = job
    rows = []
    for e in range(-12, 13, 2):
        path = branch(h, e)
        # At t=0, shift 1.5 mm away. Return smoothly to the branch at 150 ms.
        path[:151, 0] -= 0.00075 * (1 + np.cos(np.arange(151) * np.pi / 150))
        for g in (0, 1):
            for dy, ang in ((0, 0), *OFFSETS):
                case = (g, -1, dy, ang)
                rows.append(
                    [
                        rank,
                        h,
                        e,
                        "clearance",
                        *case,
                        *exp.evaluate(exp.arm, exp.models[rank - 1], path, *case),
                    ]
                )
    return rows


if __name__ == "__main__":
    init()
    a = exp.arm
    path = branch(0, 0)
    path[0, 0] -= 0.0015
    for y, r in ((0, 0), *OFFSETS):
        a.setup(exp.models[0], path)
        a.d.qpos[-2] += y / 1000
        a.d.qpos[-1] += np.deg2rad(r)
        mj.mj_forward(a.m, a.d)
        assert a.d.ncon == 0
    with ProcessPoolExecutor(6, initializer=init) as pool:
        with open(RESULT / "clearance.csv", "w", newline="") as fp:
            w = csv.writer(fp, lineterminator="\n")
            w.writerow(HEADER.split())
            for i, rows in enumerate(
                pool.map(batch, [(r, h) for r in RANKS for h in range(-24, 25, 2)])
            ):
                w.writerows(rows)
                if i % 25 == 24:
                    print(i + 1, "/125", flush=True)
