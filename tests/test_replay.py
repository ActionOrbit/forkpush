"""Small physics checks that need no outputs from the long experiment."""

import csv
import sys
import unittest
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
from control import guarded
from env import ForkPush
from extensions import evaluate
from lab import World, real, tip
from study import branch, endpoint


class TestReplay(unittest.TestCase):
    def test_reference_frame(self):
        self.assertAlmostEqual(
            np.linalg.norm(real[-1, :2] - real[0, :2]), 0.042, places=4
        )
        np.testing.assert_allclose(branch(0, 0), tip, atol=1e-12)
        self.assertAlmostEqual(np.rad2deg(real[-1, 2] - real[0, 2]), -33.8, places=1)

    def test_two_counterexamples(self):
        for h, e, passes in [(-6, 2, [1, 0]), (-8, -4, [0, 1])]:
            for mode in (0, 1):
                with self.subTest(h=h, e=e, controller=mode):
                    env = ForkPush(feedforward=bool(mode))
                    obs, _ = env.reset(seed=0)
                    self.assertEqual(obs.shape, (34,))
                    for i, delta in enumerate(np.diff(branch(h, e)[::10], axis=0)):
                        obs, reward, done, truncated, info = env.step(delta)
                        self.assertEqual(done, i == 79)
                        self.assertFalse(truncated)
                        if i < 79:
                            self.assertEqual(reward, 0)
                    self.assertEqual(reward, passes[mode])
                    self.assertEqual(info["forbidden"], 0)
                    with (ROOT / "docs/branches.csv").open() as f:
                        row = next(
                            r
                            for r in csv.DictReader(f)
                            if (
                                int(r["heading_deg"]),
                                int(r["extra_mm"]),
                                int(r["velocity_ff"]),
                            )
                            == (h, e, mode)
                        )
                    self.assertAlmostEqual(
                        info["xy_mm"], float(row["end_mm"]), places=4
                    )
                    self.assertAlmostEqual(
                        info["yaw_deg"], float(row["end_deg"]), places=4
                    )
                    print(
                        f"{h:+} deg {e:+} mm  FF={mode}  XY={info['xy_mm']:.2f} mm  yaw={info['yaw_deg']:.2f} deg  pass={int(reward)}"
                    )

    def test_stop_matches_zero_latency(self):
        a = World(True)
        params = (0.2, 0.021, 0.1)
        path = branch(-6, 2)
        states, triggered = guarded(a, params, path)
        row = evaluate(a, params, path, 1, 0)
        np.testing.assert_allclose(endpoint(states), row[1:3], atol=1e-6)
        self.assertEqual(bool(triggered), row[-1] >= 0)


if __name__ == "__main__":
    unittest.main()
