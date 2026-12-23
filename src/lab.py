"""ForkPush: planar rigid-body system ID and 7-axis controller experiments."""

import json
import xml.etree.ElementTree as ET
from pathlib import Path

import mujoco as mj
import numpy as np
from scipy.spatial.transform import Rotation

ROOT = Path(__file__).resolve().parents[1]
DT = 0.001
M = 0.9827
R = 0.0605
BASE = np.array([0.475, 0.0])
t = np.arange(801) * DT
if not (ROOT / "data/hex.json").is_file():
    raise FileNotFoundError(
        "Run python scripts/fetch.py before importing the simulator."
    )
raw = json.loads((ROOT / "data/hex.json").read_text())
start = max(v[0][0] for v in raw.values())


def sync(key):
    a = np.asarray(raw[key])
    return np.array([np.interp(t, a[:, 0] - start, col) for col in a.T[1:]]).T


real = sync("object_pose")
tip = sync("tip_pose")[:, :2]
force = np.linalg.norm(sync("ft_wrench")[:, :2], axis=1)
theta = np.pi - np.arctan2(*(tip[0] - real[0, :2])[::-1])


def rot(a):
    return np.array([[np.cos(a), -np.sin(a)], [np.sin(a), np.cos(a)]])


origin = real[0, :2].copy()
real[:, :2] = (real[:, :2] - origin) @ rot(theta).T + BASE
real[:, 2] += theta
tip = (tip - origin) @ rot(theta).T + BASE


def fmt(v):
    return " ".join(map(str, v))


def xml(arm=False):
    e = (
        ET.parse(ROOT / "assets/panda.xml").getroot()
        if arm
        else ET.fromstring(
            '<mujoco><compiler angle="radian"/><option integrator="implicitfast"/><asset/><worldbody/></mujoco>'
        )
    )
    e.find("option").attrib.update(timestep=str(DT), cone="elliptic")
    w = e.find("worldbody")
    if arm:
        e.remove(e.find("keyframe"))
        e.find("compiler").set("meshdir", str(ROOT / "assets/assets"))
        parent = w.find(".//body[@name='hand']")
        center = "0 0 .18"
        ET.SubElement(
            parent,
            "geom",
            type="cylinder",
            pos="0 0 .12",
            size=".004 .06",
            contype="0",
            conaffinity="0",
            rgba=".1 .1 .12 1",
        )
        ET.SubElement(
            w,
            "geom",
            name="bench",
            type="box",
            pos=".49 0 -.025",
            size=".32 .42 .025",
            contype="1",
            conaffinity="3",
        )
    else:
        parent = ET.SubElement(
            w, "body", name="driver", mocap="true", pos=fmt([*tip[0], 0.0065])
        )
        center = "0 0 0"
    ET.SubElement(
        parent,
        "geom",
        type="sphere",
        name="probe",
        size=".00475",
        pos=center,
        contype="2",
        conaffinity="4",
        friction=".2 .001 .0001",
        solref=".003 1",
        solimp=".97 .995 .001",
    )
    ET.SubElement(parent, "site", name="tcp", pos=center, size=".001")
    pts = [
        (R * np.cos(a), R * np.sin(a), z)
        for a in np.arange(6) * np.pi / 3
        for z in [-0.0065, 0.0065]
    ]
    ET.SubElement(e.find("asset"), "mesh", name="hex", vertex=fmt(np.ravel(pts)))
    block = ET.SubElement(w, "body", name="work", pos=fmt([*BASE, 0.0065]))
    ET.SubElement(
        block,
        "inertial",
        pos="0 0 0",
        mass=str(M),
        diaginertia=".000762 .000762 .001497",
    )
    for name, typ, axis in [
        ("x", "slide", "1 0 0"),
        ("y", "slide", "0 1 0"),
        ("yaw", "hinge", "0 0 1"),
    ]:
        ET.SubElement(block, "joint", name=name, type=typ, axis=axis)
    ET.SubElement(
        block,
        "geom",
        name="steel",
        mesh="hex",
        type="mesh",
        contype="4",
        conaffinity="2",
        friction=".01 .001 .0001",
        solref=".003 1",
        solimp=".97 .995 .001",
    )
    return ET.tostring(e, encoding="unicode")


class World:
    """Use a prescribed probe for calibration or a joint-controlled Panda for rollouts."""

    def __init__(self, arm=False):
        self.arm = arm
        self.m = mj.MjModel.from_xml_string(xml(arm))
        self.d = mj.MjData(self.m)
        self.probe = self.m.geom("probe").id
        self.steel = self.m.geom("steel").id
        self.hid = self.m.site("tcp").id
        if arm:
            self.ikdata = mj.MjData(self.m)
            self.hand = self.m.body("hand").id

    def reset(self, params, yaw=real[0, 2]):
        m, d = self.m, self.d
        mj.mj_resetData(m, d)
        self.mu, self.radius, grip = params
        m.geom_friction[self.probe, 0] = grip
        d.qpos[-1] = yaw
        if self.arm:
            d.qpos[:9] = [0, 0.15, 0, -2.2, 0, 2.35, 0.785, 0.005, 0.005]
            d.ctrl[7] = 32
        mj.mj_forward(m, d)

    def pose(self):
        return self.d.qpos[-3:] + [*BASE, 0]

    def step(self):
        m, d = self.m, self.d
        vx, vy, w = d.qvel[-3:]
        c = self.radius
        # Regularized maximum-dissipation wrench on an ellipsoid.
        f = -self.mu * M * 9.81 / (vx * vx + vy * vy + (w * c) ** 2 + 0.006**2) ** 0.5
        d.qfrc_applied[-3:] = [f * vx, f * vy, f * w * c * c]
        mj.mj_step(m, d)

    def replay(self, params, path=tip, end=800):
        self.reset(params)
        out = np.empty((end + 1, 3))
        out[0] = self.pose()
        for i in range(end):
            self.d.mocap_pos[0, :2] = path[i + 1]
            self.step()
            out[i + 1] = self.d.qpos[-3:]
        out[1:, :2] += BASE
        return out

    def ik(self, p, q, n=6):
        m, d = self.m, self.ikdata
        J = np.zeros((6, m.nv))
        dq = q.copy()
        for _ in range(n):
            d.qpos[:7] = dq
            mj.mj_kinematics(m, d)
            mj.mj_comPos(m, d)
            target = d.xpos[self.hand] + d.xmat[self.hand].reshape(3, 3)[:, 2] * 0.18
            mj.mj_jac(m, d, J[:3], J[3:], target, self.hand)
            omega = Rotation.from_matrix(
                np.diag([1.0, -1.0, -1.0]) @ d.xmat[self.hand].reshape(3, 3).T
            ).as_rotvec()
            err = np.r_[p - target, omega]
            if np.linalg.norm(err) < 1e-7:
                break
            A = J[:, :7]
            dq += np.clip(
                A.T @ np.linalg.solve(A @ A.T + np.eye(6) * 1e-6, err), -0.15, 0.15
            )
            dq = np.clip(dq, m.jnt_range[:7, 0], m.jnt_range[:7, 1])
        return dq

    def setup(self, params, path):
        self.reset(params)
        d = self.d
        q = self.ik(np.r_[path[0], 0.0065], d.qpos[:7], 30)
        d.qpos[:7] = q
        mj.mj_forward(self.m, d)
        d.ctrl[:7] = q
        self.q = q.copy()
        self.oldq = q.copy()
        self.maxdepth = 0
        self.bad = 0

    def drive(self, xy, comp=True, ff_gain=1.0):
        """Track a world-frame XY waypoint for 10 ms. Bias compensation is always on."""
        d, m = self.d, self.m
        self.q = self.ik(np.r_[xy, 0.0065], self.q, 3)
        gain = m.actuator_gainprm[:7, 0]
        dq = (self.q - self.oldq) / 0.01
        d.ctrl[:7] = (
            self.q + (d.qfrc_bias[:7] - ff_gain * m.actuator_biasprm[:7, 2] * dq) / gain
            if comp
            else self.q + d.qfrc_bias[:7] / gain
        )
        self.oldq = self.q.copy()
        for _ in range(round(0.01 / m.opt.timestep)):
            self.step()
            for j in range(d.ncon):
                a = d.contact[j]
                if set(a.geom) != {self.probe, self.steel}:
                    self.bad += 1
                self.maxdepth = max(self.maxdepth, -a.dist)
        mj.mj_forward(m, d)

    def rollout(self, params, path=tip, comp=True):
        """Sample block pose, probe XYZ and nine arm/finger coordinates at 100 Hz."""
        self.setup(params, path)
        d = self.d
        states = []
        for i in range(0, 801, 10):
            if i:
                self.drive(path[i], comp)
            states.append(np.r_[self.pose(), d.site_xpos[self.hid], d.qpos[:9]])
        return np.array(states)


if __name__ == "__main__":
    s = World()
    a = World(True)
    p = (0.4, 0.035, 0.2)
    print(real[::200], tip[::200])
    print(s.replay(p)[::200])
    for comp in [True, False]:
        y = a.rollout(p, comp=comp)
        print(y[::20, :6], y[0, 6:], a.bad, a.maxdepth)
