"""Fit contact parameters on the prefix, then execute a fixed grid of actions."""

import csv
from concurrent.futures import ProcessPoolExecutor
from itertools import product

import numpy as np

from lab import ROOT, R, World, real, rot, tip

RESULT = ROOT / "results"
RESULT.mkdir(exist_ok=True)


def scores(y, sl):
    diff = y[sl, :3] - real[sl]
    return [
        np.mean(np.linalg.norm(diff[:, :2], axis=1)) * 1000,
        np.mean(abs(np.rad2deg(diff[:, 2]))),
    ]


def save(name, headers, rows):
    with open(RESULT / (name + ".csv"), "w", newline="") as f:
        cw = csv.writer(f)
        cw.writerow(headers.split())
        cw.writerows(rows)


def sweep():
    env = World()
    rows = []
    for p in product(
        np.arange(0.2, 0.81, 0.1),
        np.arange(0.012, 0.049, 0.003),
        [0.02, 0.05, 0.1, 0.15, 0.2, 0.25, 0.3, 0.4, 0.5, 0.6, 0.75],
    ):
        y = env.replay(p)
        xy, ang = scores(y, slice(180, 401))
        rows.append(
            [*p, xy, ang, xy + np.deg2rad(ang) * R * 1000, *scores(y, slice(401, None))]
        )
    save(
        "calibration",
        "mu radius probe xy_train angle_train loss xy_tail angle_tail",
        rows,
    )
    return np.array(rows)


def branch(angle, extra):
    """Rotate in degrees and scale by a nominal stroke correction in millimetres."""
    return (tip - tip[0]) @ rot(np.deg2rad(angle)).T * (1 + extra / 50) + tip[0]


def endpoint(y):
    diff = y[-1, :3] - real[-1]
    return [np.linalg.norm(diff[:2]) * 1000, abs(np.rad2deg(diff[2]))]


def evaluate_arm(u):
    a = World(True)
    p, angle = u
    cases = []
    for extra in range(-12, 13, 2):
        path = branch(angle, extra)
        for comp in [False, True]:
            states = a.rollout(p, path, comp)
            e = endpoint(states)
            err = np.linalg.norm(states[:, 3:5] - path[::10], axis=1) * 1000
            passed = int(e[0] <= 5 and e[1] <= 5 and a.bad == 0)
            cases.append(
                (
                    [
                        angle,
                        extra,
                        int(comp),
                        *e,
                        err.mean(),
                        err.max(),
                        a.maxdepth * 1000,
                        a.bad,
                        passed,
                    ],
                    states,
                )
            )
    return cases


def main():
    data = sweep()
    order = np.argsort(data[:, 5])
    p = data[order[0], :3]
    print("best", data[order[:4]], flush=True)
    models = [
        ("nominal", (0.4, 0.035, 0.2)),
        ("xy_only", data[data[:, 3].argmin(), :3]),
        ("joint", p),
    ]
    env = World()
    a = World(True)
    metrics = []
    out = {}
    for tag, pr in models:
        y = env.replay(pr)
        metrics.append(
            [
                tag,
                *pr,
                *scores(y, slice(180, 401)),
                *scores(y, slice(401, None)),
                *endpoint(y),
            ]
        )
        out[tag] = y[::10]
    for comp in [False, True]:
        y = a.rollout(p, comp=comp)
        tag = "velocity" if comp else "position"
        metrics.append([tag, *p, *errarm(y, 18, 41), *errarm(y, 41, 81), *endpoint(y)])
        out[tag] = y
    save(
        "baselines",
        "method mu radius probe train_mm train_deg tail_mm tail_deg end_mm end_deg",
        metrics,
    )
    print("calibration complete", flush=True)
    with ProcessPoolExecutor(5) as pool:
        arms = sum(pool.map(evaluate_arm, [(p, i) for i in range(-24, 25, 2)]), [])
    rows, states = zip(*arms)
    save(
        "branches",
        "heading_deg extra_mm velocity_ff end_mm end_deg tip_mae_mm tip_max_mm depth_mm forbidden_steps pass",
        rows,
    )
    print("arm", np.array(rows).reshape(-1, 2, 10).mean(0), flush=True)
    # Candidate models chosen only by fit on prefix
    candidates = data[order[:12], :3]
    cloud = []
    for h, e in product(range(-24, 25, 2), range(-12, 13, 2)):
        path = branch(h, e)
        cloud.append([env.replay(pr, path)[-1] for pr in candidates])
    np.savez_compressed(
        RESULT / "study.npz",
        arm=np.array(states),
        cloud=cloud,
        models=candidates,
        **out,
    )
    prob = []
    for j, item in enumerate(np.array(cloud)):
        diff = item - real[-1]
        xy = np.linalg.norm(diff[:, :2], axis=1) * 1000
        aa = np.abs(np.rad2deg(diff[:, 2]))
        prob.append(
            [
                *rows[2 * j][:2],
                int(sum((xy <= 5) & (aa <= 5))),
                np.ptp(np.rad2deg(item[:, 2])),
                1000
                * np.max(
                    np.linalg.norm(item[:, None, :2] - item[None, :, :2], axis=-1)
                ),
            ]
        )
    save("spread", "heading_deg extra_mm passes yaw_range_deg diameter_mm", prob)
    print("spread", max(prob, key=lambda a: a[3]), flush=True)


def errarm(y, i, j):
    d = y[i:j, :3] - real[::10][i:j]
    return [
        np.linalg.norm(d[:, :2], axis=1).mean() * 1e3,
        np.abs(np.rad2deg(d[:, 2])).mean(),
    ]


if __name__ == "__main__":
    main()
