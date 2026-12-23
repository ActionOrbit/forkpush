from concurrent.futures import ProcessPoolExecutor

import numpy as np

from control import guarded
from lab import World
from study import RESULT, branch, endpoint, save


def run(h):
    a = World(True)
    p = np.load(RESULT / "study.npz")["models"][0]
    a.m.opt.timestep = 0.0005
    out = []
    for e in range(-12, 13, 2):
        path = branch(h, e)
        for mode in range(3):
            y = guarded(a, p, path)[0] if mode == 2 else a.rollout(p, path, bool(mode))
            xy, angle = endpoint(y)
            out.append(
                [
                    h,
                    e,
                    mode,
                    xy,
                    angle,
                    a.bad,
                    int(xy <= 5 and angle <= 5 and not a.bad),
                ]
            )
    return out


if __name__ == "__main__":
    with ProcessPoolExecutor(5) as pool:
        r = sum(pool.map(run, range(-24, 25, 2)), [])
    save(
        "halfstep",
        "heading_deg extra_mm controller end_mm end_deg forbidden_contacts pass",
        r,
    )
    print(np.array(r).reshape(-1, 3, 7)[:, :, -1].sum(0))
