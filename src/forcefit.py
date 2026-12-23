"""Probe-velocity sensitivity. Only the driver state is prescribed."""

import xml.etree.ElementTree as ET
from concurrent.futures import ProcessPoolExecutor

import mujoco as mj
import numpy as np

from lab import BASE, DT, R, World, force, real, tip, xml
from study import RESULT, endpoint, errarm, save, scores


class Velocity(World):
    def __init__(self):
        e = ET.fromstring(xml())
        body = e.find(".//body[@name='driver']")
        body.attrib.pop("mocap")
        ET.SubElement(body, "inertial", pos="0 0 0", mass="50", diaginertia="1 1 1")
        for axis in ("1 0 0", "0 1 0"):
            ET.SubElement(body, "joint", type="slide", axis=axis)
        self.m = mj.MjModel.from_xml_string(ET.tostring(e, encoding="unicode"))
        self.d = mj.MjData(self.m)
        self.arm = False
        self.probe = self.m.geom("probe").id

    def predict(self, p):
        self.reset(p)
        d = self.d
        m = self.m
        out = np.empty((801, 4))
        out[0] = [*real[0], 0]
        wrench = np.zeros(6)
        displacement = tip - tip[0]
        vel = np.diff(tip, axis=0) / DT
        for k in range(800):
            d.qpos[:2] = displacement[k]
            d.qvel[:2] = vel[k]
            self.step()
            v = 0.0
            if d.ncon:
                mj.mj_contactForce(m, d, 0, wrench)
                v = np.linalg.norm(
                    (d.contact[0].frame.reshape(3, 3).T @ wrench[:3])[:2]
                )
            out[k + 1] = [*d.qpos[-3:], v]
        out[1:, :2] += BASE
        return out


def smooth(y):
    return np.convolve(y, np.ones(15) / 15, "valid")


def metrics(y):
    diff = abs(smooth(y[:, 3]) - smooth(force))
    xy, deg = scores(y, slice(180, 401))
    f = diff[173:394].mean()
    loss = xy + np.deg2rad(deg) * R * 1000
    return [
        xy,
        deg,
        f,
        loss,
        loss + f,
        *scores(y, slice(401, None)),
        diff[401:573].mean(),
        y[230:471, 3].mean(),
    ]


def sweepvel(part):
    s = Velocity()
    return [[*p, *metrics(s.predict(p))] for p in part]


if __name__ == "__main__":
    grid = np.loadtxt(RESULT / "calibration.csv", skiprows=1, delimiter=",")
    with ProcessPoolExecutor(5) as pool:
        rows = np.array(sum(pool.map(sweepvel, np.array_split(grid[:, :3], 10)), []))
    save(
        "forcefit",
        "mu radius probe train_xy train_deg train_force pose_loss combined_loss tail_xy tail_deg tail_force mean_force",
        rows,
    )
    e = Velocity()
    a = World(True)
    for tag, i in [
        ("old", grid[:, 5].argmin()),
        ("pose", rows[:, 6].argmin()),
        ("combined", rows[:, 7].argmin()),
        ("weight2", (rows[:, 6] + 2 * rows[:, 5]).argmin()),
        ("forceonly", rows[:, 5].argmin()),
    ]:
        p = rows[i, :3]
        print(tag, rows[i], flush=True)
        v = e.predict(p)
        np.savetxt(
            RESULT / (tag + "_driver.csv"),
            v,
            delimiter=",",
            header="x_m,y_m,yaw_rad,force_N",
            comments="",
        )
        y = a.rollout(p)
        print("arm", errarm(y, 41, 81), endpoint(y))
    ref = np.loadtxt(RESULT / "wrench.csv", skiprows=1, delimiter=",")[:, 2]
    print(
        "mocap",
        metrics(np.column_stack([World().replay(grid[grid[:, 5].argmin(), :3]), ref])),
    )
