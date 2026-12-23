"""Gymnasium environment. Actions are incremental world XY in metres, at 100 Hz."""

import gymnasium as gym
import numpy as np

from lab import World, real, tip
from study import branch


class ForkPush(gym.Env):
    """80-step planar pushing task with a sparse terminal reward."""

    metadata = {"render_modes": []}

    def __init__(self, feedforward=True):
        super().__init__()
        self.sim = World(True)
        self.ff = feedforward
        self.params = np.array(
            [0.2, 0.021, 0.1]
        )  # Published rank-one fit, including before calibration.
        self.action_space = gym.spaces.Box(-0.003, 0.003, (2,), np.float64)
        self.observation_space = gym.spaces.Box(-np.inf, np.inf, (34,), np.float64)

    def obs(self):
        d = self.sim.d
        return np.r_[
            d.qpos,
            d.qvel,
            d.site_xpos[self.sim.hid],
            self.goal,
            self.xy,
            self.k / 80,
            self.sim.bad > 0,
        ]

    def reset(self, *, seed=None, options=None):
        super().reset(seed=seed)
        opts = options or {}
        self.goal = np.asarray(opts.get("goal", real[-1]), float)
        self.k = 0
        self.xy = tip[0].copy()
        self.sim.setup(opts.get("params", self.params), tip)
        return self.obs(), {}

    def step(self, action):
        if self.k >= 80:
            raise RuntimeError("Reset before continuing")
        if not self.action_space.contains(np.asarray(action, dtype=np.float64)):
            raise ValueError("Invalid Cartesian increment")
        self.k += 1
        self.xy = np.clip(self.xy + np.asarray(action), [0.34, -0.11], [0.57, 0.11])
        self.sim.drive(self.xy, self.ff)
        d = self.sim.pose() - self.goal
        xy = float(np.linalg.norm(d[:2]) * 1e3)
        yaw = abs(float(np.rad2deg(np.arctan2(np.sin(d[2]), np.cos(d[2])))))
        terminal = self.k == 80
        success = terminal and xy <= 5 and yaw <= 5 and not self.sim.bad
        return (
            self.obs(),
            float(success),
            terminal,
            False,
            dict(xy_mm=xy, yaw_deg=yaw, success=bool(success), forbidden=self.sim.bad),
        )


if __name__ == "__main__":
    from gymnasium.utils.env_checker import check_env

    e = ForkPush()
    check_env(e, skip_render_check=True)
    e.reset()
    for u in np.diff(branch(0, 0)[::10], axis=0):
        o, r, done, _, info = e.step(u)
    print(info)
