"""Geometry in centimetres. Head coordinates start at the nape. X forward, Z up."""

import os
from math import cos, pi, sin
from pathlib import Path

import numpy as np

BASE = Path(__file__).resolve().parent
CACHE = BASE / "cache"
EDITION = os.getenv("WOLF_EDITION", "")
if EDITION in ("lite", "full"):
    CACHE = CACHE / EDITION
QC = BASE / "qc"
OUT = BASE / "release"
for q in (CACHE, QC, OUT):
    q.mkdir(parents=True, exist_ok=True)


def V(*a):
    return np.asarray(a, dtype=np.float32)


X, Y, Z = np.eye(3, dtype="f")
O = V(0, 0, 0)


def norm(d):
    return np.linalg.norm(d, axis=-1)


def unit(d):
    return d / np.maximum(1.0e-7, norm(d)[..., None])


def dot(a, b):
    return np.sum(a * b, axis=-1)


def mix(a, b, t):
    return a + (b - a) * t


def sat(x):
    return np.clip(x, 0.0, 1.0)


def S(a, b, x):
    v = sat((x - a) / (b - a))
    return v * v * (3.0 - 2.0 * v)


def bell(x):
    return np.exp(-x * x)


def ry(d):
    a = d * pi / 180.0
    return V([cos(a), 0, sin(a)], [0, 1, 0], [-sin(a), 0, cos(a)])


def rz(d):
    a = d * pi / 180.0
    return V([cos(a), -sin(a), 0], [sin(a), cos(a), 0], [0, 0, 1])


def rx(d):
    a = d * pi / 180.0
    return V([1, 0, 0], [0, cos(a), -sin(a)], [0, sin(a), cos(a)])


angle = 9
headR = ry(angle)
root = V(46, 0, 75.9)


def H(u):
    return np.asarray(u, "f") @ headR.T + root


def F(p):
    return (np.asarray(p, "f") - root) @ headR


def xyz(x, y, z):
    return np.stack(np.broadcast_arrays(x, y, z), axis=-1).astype("f")


def HP(x, y, z):
    return H(xyz(x, y, z))


def lateral(s):
    return V(1, s, 1)


def side(s):
    return ".L" if s > 0 else ".R"


def eyeAxes(s):
    n = unit(V(0.86, 0.506 * s, 0.012))
    b = unit(np.cross(Z, n)) * s
    u = unit(np.cross(n, b)) * s
    return n, b, u


eye = V(14.67, 4.544, 2.08)
radius = 1.485
jawPivot = V(8.45, 0, -2.77)


def lip(x):
    # A shallow rise at the cheek, full stop beneath nose and free lip edge
    x = np.asarray(x)
    return (
        -5.349
        + 1.13 * bell((x - 10.47) / 3.46)
        + 0.254 * bell((x - 19.81) / 2.01)
        - 0.071 * bell((x - 24.29) / 1.54)
        + 0.276 * bell((x - 27.8) / 1.65)
    )


def earframe(s):
    b = V(5.63, s * 6.085, 5.295)
    up = unit(V(-0.168 if s > 0 else -0.198, s * (0.424 if s > 0 else 0.397), 1))
    normal = unit(V(0.912, s * 0.425, 0))
    out = unit(np.cross(up, normal)) * s
    normal = unit(np.cross(out, up)) * s
    return b, normal, out, up


def pinna(t):
    # Arcing ear, thicker on the inside margin.
    return 0.31 + 0.78 * t - 1.69 * t * t, -0.24 + 0.32 * np.sin(3.56 * t), 10.67 * t


def ear_width(t):
    return 4.31 * np.sqrt(np.maximum(0.0, 1.0 - t**2.66)) * (1.0 - 0.421 * t)


def pawdef(front, s):
    return (25.12 if front else -46.95) + (2.65 if front else -3.55) * s, (7.27 if front else 7.64) * s


def legs(front, s):
    foot, a = pawdef(front, s)
    if front:
        return [
            (17.6, s * 6.72, 74.0),
            (30.21 + 0.62 * s, s * 7.52, 56.1),
            (21.39 + 0.69 * s, s * 8.06, 39.7),
            (24.28 + 1.89 * s, s * 7.24, 12.63),
            (foot, a, 4.45),
            (foot + 5.8, a, 2.21),
        ]
    return [
        (-34.08, s * 7.02, 64.22),
        (-25.32 - 1.34 * s, s * 8.63, 43.88),
        (-45.08 - 2.69 * s, s * 8.16, 22.53),
        (foot, a, 5.38),
        (foot + 5.0, a, 2.23),
    ]


def tail(t):
    # Cubic through sacrum, rump and tuft. The distal third drifts right.
    u = 1.0 - np.asarray(t)
    return xyz(
        -42.0 * u**3 - 3.0 * 57.21 * u * u * t - 3.0 * 57.83 * u * t * t - 71.78 * t**3,
        -1.65 * t - 4.4 * t**2 + 1.48 * np.sin(t * 4.2),
        67.6 * u**3 + 3.0 * 58.88 * u * u * t + 3.0 * 26.1 * u * t * t + 21.2 * t**3,
    )


def toe(front, s, i):
    x, y = pawdef(front, s)
    l = 1.0 if front else 0.915
    dx = [4.13, 6.38, 6.5, 4.49][i]
    dy = [-3.41, -1.18, 1.19, 3.42][i]
    return V(x + dx * l, y + dy * l * s, 1.86), (i - 1.5) * 7.7 * s, l


def cast(a):
    return np.ascontiguousarray(a, dtype="f")
