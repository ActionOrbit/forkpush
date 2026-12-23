"""Goal-aware stopping ablation and sensitivity on three alternative prefix fits."""

from concurrent.futures import ProcessPoolExecutor

import numpy as np

from lab import World, real
from study import RESULT, branch, endpoint, save


def guarded(a, p, path):
    a.setup(p, path)
    states = []
    hold = None
    for i in range(0, 801, 10):
        if i:
            err = a.pose() - real[-1]
            if (
                hold is None
                and np.linalg.norm(err[:2]) < 0.0035
                and abs(np.rad2deg(err[2])) < 3.5
            ):
                hold = path[i - 10].copy()
            a.drive(path[i] if hold is None else hold, True)
        states.append(np.r_[a.pose(), a.d.site_xpos[a.hid], a.d.qpos[:9]])
    return np.array(states), int(hold is not None)


def batch(u):
    rank, p, h = u
    a = World(True)
    out = []
    for e in range(-12, 13, 2):
        path = branch(h, e)
        for c in [2] if rank == 1 else [0, 1, 2]:
            if c == 2:
                y, trigger = guarded(a, p, path)
            else:
                y, trigger = a.rollout(p, path, bool(c)), 0
            xy, ang = endpoint(y)
            err = np.linalg.norm(y[:, 3:5] - path[::10], axis=1) * 1000
            out.append(
                (
                    [
                        rank,
                        h,
                        e,
                        c,
                        xy,
                        ang,
                        err.mean(),
                        a.maxdepth * 1000,
                        a.bad,
                        int(xy <= 5 and ang <= 5 and a.bad == 0),
                        trigger,
                    ],
                    y if rank == 1 else None,
                )
            )
    return out


if __name__ == "__main__":
    p = np.load(RESULT / "study.npz")["models"]
    with ProcessPoolExecutor(6) as pool:
        rows = sum(
            pool.map(
                batch,
                [
                    (rank, p[rank - 1], h)
                    for rank in (1, 2, 6, 12)
                    for h in range(-24, 25, 2)
                ],
            ),
            [],
        )
    save(
        "stress",
        "rank heading_deg extra_mm controller end_mm end_deg tip_mae_mm depth_mm forbidden_contacts pass stopped",
        [r[0] for r in rows],
    )
    np.save(RESULT / "guard.npy", np.array([r[1] for r in rows if r[1] is not None]))
