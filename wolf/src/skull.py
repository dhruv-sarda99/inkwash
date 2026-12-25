"""Landmarks on a neutral skull. The maxilla, lower jaw, stop and orbital rim have
independent profiles. The eyes and the nose have their own small-scale surfaces."""

import numpy as np
from scipy.ndimage import map_coordinates

from frame import (
    F,
    S,
    V,
    bell,
    ear_width,
    earframe,
    eye,
    eyeAxes,
    lateral,
    lip,
    pinna,
    ry,
    rz,
    sat,
    xyz,
)
from surface import Clay, sm


def pinnae(m):
    for s in (-1, 1):
        o, n, h, u = earframe(s)

        def field(x, y, z):
            dotdir = lambda d: (x - o[0]) * d[0] + (y - o[1]) * d[1] + (z - o[2]) * d[2]
            l = dotdir(u)
            t = sat(l / 10.67)
            q = dotdir(n)
            v = dotdir(h)
            cf, cv, _ = pinna(t)
            y = v - cv
            w = ear_width(t)
            a = y / (w + 0.08)
            edge = np.maximum(0.0, 1.0 - a * a) ** 0.5
            # A cupped pinna with a thickened rolled outer margin.
            arch = (
                cf
                - 1.07 * (1.0 - t)
                - 0.76 * edge**2 * (1.0 - t)
                + np.minimum(1.0, a * a) * (1.66 - 1.25 * t)
            )
            thin = 0.51 + 0.56 * (1.0 - t) ** 2 + 0.12 * bell((abs(a) - 0.81) / 0.15)
            q = q - arch
            sides = np.abs(y) - w
            w2 = np.abs(q) - thin * (0.42 + 0.62 * edge)
            r = np.maximum(sides, w2) + np.sqrt(np.maximum(0.0, 0.18 - np.abs(sides - w2)) ** 2) * 0.14
            return np.maximum(np.maximum(r, (l - 10.65)), -l - 3.56)

        m.apply(V(-2.0, -15.0, 1.0), V(12.0, 15.0, 19.0), 0.86, field)
        m.ell(o + u * 0.93 - n * 0.84, (2.86, 3.25, 3.03), 1.14)
        m.ell(o + n * 0.26 + h * 2.89 + u * 1.32, (1.83, 1.12, 2.32), 0.58, rz(33 * s))
        m.chain(o + h * 2.73 + u * 1.35, o + h * 2.1 + u * 4.29, 1.12, 0.54, 0.52)
        m.chain(
            o - h * 2.81 + u * 1.46 + n * 0.29, o - h * 1.46 + u * 5.41 - n * 0.42, 0.83, 0.34, 0.54
        )
        m.ell(o + u * 1.76 + n * 0.9, (2.46, 2.12, 2.51), 0.33, rz(32 * s), True)


def skull():
    m = Clay(
        [
            [(-11, 1, 0.198), (1, 9, 0.13), (9, 19, 0.082), (19, 32, 0.104)],
            [(-17, -9, 0.141), (-9, 9, 0.092), (9, 17, 0.141)],
            [(-17, -8, 0.15), (-8, 6, 0.086), (6, 21, 0.138)],
        ]
    )
    E = m.ell
    C = m.chain
    # Zygoma, cranial vault and maxilla.
    m.blend(
        0,
        [
            (-8.1, 0, 0.31, 1.0, 1.0),
            (-3.7, 0, 0.61, 6.88, 7.19),
            (4.3, 0, 0.025, 8.71, 8.98),
            (9.77, 0, -0.28, 8.56, 8.53),
            (12.95, 0, -0.16, 7.52, 7.18),
            (14.52, 0, 0.04, 6.49, 5.7),
            (15.46, 0, -0.37, 5.32, 4.9),
            (17.39, 0, -1.26, 4.05, 3.83),
            (19.98, 0, -1.86, 3.46, 3.31),
            (24.1, 0, -1.77, 3.25, 3.18),
            (26.48, 0, -1.88, 2.8, 3.05),
            (27.94, 0, -1.73, 1.76, 2.21),
            (28.45, 0, -1.38, 0.53, 0.69),
        ],
        0.69,
        2.24,
    )
    # Nasal bridge sulcus and frontal shelf.
    E((19.47, 0, 0.45), (6.98, 2.59, 1.52), 0.75, ry(6.58))
    E((23.85, 0, 0.238), (3.36, 2.27, 1.27), 0.52, ry(3.3))
    E((10.04, 0, 6.68), (5.3, 3.81, 1.9), 0.88, ry(17.41))
    E((12.48, 0, 8.98), (5.48, 0.63, 1.62), 0.51, ry(19), True)
    E((25.21, 0, -3.54), (3.44, 2.78, 1.91), 0.68)
    for s in (-1, 1):
        L = lambda x, y, z: V(x, y * s, z)
        E(L(3.97, 6.14, -2.54), (4.43, 3.355, 4.92), 1.56, ry(9.4))
        E(L(6.86, 5.92, -1.21), (6.58, 3.59, 5.94), 1.21, rz(-9 * s) @ ry(22))
        E(L(10.75, 6.37, -1.25), (4.56, 2.63, 3.67), 0.91, rz(-25 * s) @ ry(18))
        C(L(9.7, 7.47, 0.11), L(15.69, 4.73, -1.12), 1.61, 1.13, 0.47)
        E(L(12.61, 4.14, 4.36), (3.82, 2.97, 1.97), 0.785, rz(-28 * s) @ ry(23.2))
        C(L(13.85, 5.7, 3.95), L(16.04, 2.73, 3.16), 1.29, 1.11, 0.62)
        C(L(15.9, 2.12, 2.77), L(18.41, 1.8, 1.43), 1.02, 0.63, 0.76)
        C(L(15.37, 4.83, -0.71), L(20.77, 2.98, -1.89), 1.47, 1.06, 0.64)
        # Broad, continuous muzzle pads rising away from the black lip margin.
        E(L(23.06, 2.26, -2.78), (4.47, 1.999, 2.21), 0.75, rz(-4 * s) @ ry(6))
        E(L(25.82, 1.94, -3.39), (2.36, 1.74, 2.03), 0.65, rz(-27 * s))
        C(L(24.36, 2.93, -4.38), L(19.51, 3.24, -3.87), 1.18, 1.31, 0.49)
        C(L(19.51, 3.24, -3.91), L(14.18, 5.34, -3.28), 1.26, 1.129, 0.78)
        E(L(19.35, 3.14, -3.05), (4.51, 1.45, 1.79), 0.96, rz(-11.5 * s) @ ry(7))
        E(L(15.82, 4.29, 1.63), (1.76, 1.54, 1.7), 0.36, rz(24 * s) @ ry(-12), True)

    # Roll a cut lip so the jaw can open in pose mode.
    def corner(x, y, z):
        v = lip(x)
        return np.maximum(np.maximum(z - v, 10.74 - x), -13.0 - z)

    m.apply(V(10.2, -11, -14), V(31, 11, -3.8), 0.4, corner, cut=True)

    # Lower mandible fits behind the lip, with a rounded chin rather than a flat shelf.
    def limit(d, x, y, z):
        return -sm(-d, -(z - lip(x) + 0.309 * S(9.8, 13.8, x) + 0.035), 0.48)

    m.blend(
        0,
        [
            (3.4, 0, -4.8, 1.0, 1.7),
            (6, 0, -5.0, 5.46, 3.14),
            (10.8, 0, -5.51, 6.51, 3.61),
            (13.8, 0, -6.32, 5.68, 2.63),
            (16.86, 0, -6.24, 4.25, 2.01),
            (20.86, 0, -6.35, 3.31, 1.67),
            (24.84, 0, -6.46, 2.958, 1.64),
            (26.37, 0, -6.36, 2.46, 1.52),
            (27.89, 0, -6.21, 0.51, 0.53),
        ],
        0.43,
        2.32,
        limit,
    )
    for s in (-1, 1):
        E((8.16, s * 4.15, -4.16), (4.2, 3.52, 4.41), 1.39, ry(23))
        # Cut an almond under the upper orbital ridge. The outer canthus lies higher.
        n, b, u = eyeAxes(s)
        e = eye * lateral(s)

        def socket(x, y, z):
            project = lambda d: (x - e[0]) * d[0] + (y - e[1]) * d[1] + (z - e[2]) * d[2]
            q, l, h = map(project, (n, b, u))
            h = h - 0.228 * l
            arch = np.where(h > 0.0, 0.854, 0.69)
            opening = (np.abs(l / 1.618) ** 1.84 + (h / arch) ** 2 - 0.96) * 0.43
            return sm(np.maximum(opening, -q - 0.3), np.sqrt(q * q + l * l + h * h) - 1.414, 0.103)

        m.apply(e - V(3, 3, 2), e + V(4, 4, 3), 0.067, socket, True)
    E((28.46, 0, -3.36), (0.535, 0.132, 1.43), 0.064, ry(-9), True)
    pinnae(m)
    return m


def head(m):
    # Transfer the dedicated local face field into the world lattice with trilinear sampling.
    q = skull()
    xs, ys, zs = m.g
    for i in range(int(np.searchsorted(xs, 34.0)), len(xs), 13):
        ix = slice(i, min(i + 13, len(xs)))
        iy = slice(np.searchsorted(ys, -16.0), np.searchsorted(ys, 16.0))
        iz = slice(np.searchsorted(zs, 53.0), np.searchsorted(zs, 95.0))
        p = F(xyz(*np.ix_(xs[ix], ys[iy], zs[iz])))
        loc = np.array(
            [
                np.interp(d, g, np.arange(len(g)), left=-1.0, right=-1.0)
                for d, g in zip(np.moveaxis(p, -1, 0), q.g)
            ],
            "f",
        )
        v = map_coordinates(q.v, loc, order=1, cval=1.0e3, prefilter=False)
        r = m.v[ix, iy, iz]
        k = 0.061 + 3.7 * S(10.0, -3.0, p[..., 0])
        r[:] = np.minimum(r, v) - np.maximum(0.0, k - np.abs(r - v)) ** 2 / (4.0 * k)
