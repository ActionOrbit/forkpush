"""Select three matched commands from each pair outcome, then randomize trial order."""

from itertools import product

import numpy as np

from study import RESULT, save

q = np.loadtxt(RESULT / "branches.csv", skiprows=1, delimiter=",").reshape(-1, 2, 10)
rng = np.random.default_rng(20261223)
rows = []
for x, y in product([0, 1], repeat=2):
    ix = np.where(np.all(q[:, :, 9] == [x, y], axis=1))[0]
    # Start near the unmodified command. Then maximize distance to prior selections.
    coords = q[ix, 0, :2] / [24, 12]
    chosen = [int(np.argmin(np.linalg.norm(coords, axis=1)))]
    while len(chosen) < 3:
        chosen.append(
            int(
                np.argmax(
                    np.linalg.norm(coords[:, None] - coords[chosen], axis=2).min(1)
                )
            )
        )
    for k in ix[chosen]:
        for n, c in product(range(1, 6), range(2)):
            h, e = q[k, c, :2].astype(int)
            rows.append([k, h, e, n, ["position", "feedforward"][c], x, y])
rng.shuffle(rows)
save(
    "proposed_trials",
    "order branch heading_deg extra_mm repeat controller sim_position_pass sim_ff_pass",
    [[i + 1, *v] for i, v in enumerate(rows)],
)
