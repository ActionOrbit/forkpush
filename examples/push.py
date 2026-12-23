"""Run your own heading and stroke on both controllers in the Gymnasium environment."""

import argparse
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
from env import ForkPush
from study import branch


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--heading", type=float, default=-6, help="Rotation in degrees, from -24 to +24"
    )
    parser.add_argument(
        "--stroke",
        type=float,
        default=2,
        help="Nominal extra stroke in mm, from -12 to +12",
    )
    args = parser.parse_args()
    if not (-24 <= args.heading <= 24 and -12 <= args.stroke <= 12):
        parser.error("Use heading within ±24 degrees and stroke within ±12 mm.")
    path = branch(args.heading, args.stroke)[::10]
    print(f"Heading {args.heading:+g} deg | stroke {args.stroke:+g} mm")
    print("Controller       Probe MAE     Final XY    Final yaw    Result")
    for ff, name in [(False, "Position"), (True, "Feedforward")]:
        env = ForkPush(feedforward=ff)
        obs, _ = env.reset(seed=0)
        errors = [np.linalg.norm(obs[24:26] - path[0])]
        for target, delta in zip(path[1:], np.diff(path, axis=0)):
            obs, reward, done, truncated, info = env.step(delta)
            errors.append(np.linalg.norm(obs[24:26] - target))
        print(
            f"{name:<14} {np.mean(errors) * 1000:7.2f} mm {info['xy_mm']:9.2f} mm {info['yaw_deg']:8.2f} deg    {'PASS' if info['success'] else 'MISS'}"
        )
        env.close()


if __name__ == "__main__":
    main()
