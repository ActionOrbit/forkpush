"""Post-hoc controller comparison under a force-sensitive calibration."""

from concurrent.futures import ProcessPoolExecutor

import numpy as np

from control import batch
from study import RESULT, save

if __name__ == "__main__":
    q = np.loadtxt(RESULT / "forcefit.csv", skiprows=1, delimiter=",")
    best = q[(q[:, 6] + 2 * q[:, 5]).argmin(), :3]
    p = np.load(RESULT / "study.npz")["models"]
    rank = 1 + int(np.where(np.isclose(p, best).all(1))[0][0])
    with ProcessPoolExecutor(5) as pool:
        rows = sum(pool.map(batch, [(rank, best, h) for h in range(-24, 25, 2)]), [])
    save(
        "alternative",
        "rank heading_deg extra_mm controller end_mm end_deg tip_mae_mm depth_mm forbidden_contacts pass stopped",
        [r[0] for r in rows],
    )
    a = np.array([r[0] for r in rows]).reshape(-1, 3, 11)
    print(rank, a[:, :, 9:].sum(0), a[:, :, 6].mean(0))
