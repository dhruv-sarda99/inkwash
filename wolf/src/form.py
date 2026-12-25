"""An original grey wolf. Model a live animal, with the coat grown as a separate layer."""

import sys
import time

import numpy as np

from frame import CACHE, V, legs, pawdef, ry, rz, tail, toe
from surface import Clay, manifold, pchip, unit_normals


def body(m):
    # Thoracic cage widens behind the elbows. An oblique waist into the haunch.
    m.blend(
        0,
        [
            (-48, 0, 62, 0.45, 1.2),
            (-46, 0, 62, 4.95, 7),
            (-41, 0, 62.6, 8.19, 11.85),
            (-34, 0, 62.9, 9.86, 13.92),
            (-28, 0, 62.9, 9.29, 14.51),
            (-19, 0, 62.24, 8.88, 14.31),
            (-10, 0, 61.56, 10.53, 14.53),
            (1, 0, 59.91, 12.17, 16.91),
            (10.3, 0, 58.86, 12.39, 18.87),
            (18.5, 0, 58.82, 11.43, 20.88),
            (25.2, 0, 59.73, 10.41, 20.22),
            (31.2, 0, 60.39, 8.39, 16.59),
            (36, 0, 62.1, 5.69, 11.4),
            (38, 0, 62.6, 1.05, 2.1),
        ],
        1.3,
        2.12,
    )
    m.ell((21, 0, 45.84), (12.53, 6.75, 7.77), 3.25, ry(-13))
    m.ell((24.44, 0, 73.3), (15.4, 7.52, 6.55), 2.51, ry(-4.7))
    m.chain((26.1, 0, 67.2), (45.9, 0, 75.85), 12.63, 8.29, 5.66, (1, 0.815, 1.06))
    m.chain((20.55, 0, 74.7), (45.8, 0, 79.45), 5.86, 4.68, 3.51, (1, 1.1, 0.91))
    m.chain((30.57, 0, 55.3), (48.8, 0, 71.61), 8.77, 6.86, 4.87, (0.95, 0.89, 1.13))
    for s in (-1, 1):
        m.chain((27.5, s * 6.95, 63.9), (44.2, s * 5.46, 77.75), 4.48, 3.56, 2.11, (1, 0.79, 1))
        m.chain((31.9, 3.98 * s, 50.89), (48.7, 4.1 * s, 70.78), 4.41, 3.87, 2.21, (1, 0.89, 1))
        # The point and spine of the shoulder. The elbow lies below the cage.
        blade, shoulder, elbow, carp, pastern, _ = legs(True, s)
        m.chain((15.7, 8.51 * s, 73.22), (29, 9.28 * s, 56.2), 5.56, 5.76, 3.34, (1.32, 0.73, 1))
        m.ell((23.2, 9.18 * s, 62.33), (6.81, 4.58, 12.14), 2.07, ry(-39))
        m.ell((26.9 + 0.76 * s, 8.45 * s, 51.85), (7.1, 4.71, 11.18), 2.32, ry(12.5))
        m.chain(
            (20.6, 9.55 * s, 59.92),
            (20.13 + 0.72 * s, 8.63 * s, 42.61),
            6.11,
            4.38,
            3.04,
            (1.23, 0.855, 1),
        )
        m.ell((22.99 + 0.53 * s, 10.91 * s, 48.96), (5.63, 3.62, 10.94), 1.73, ry(8))
        m.chain(shoulder, elbow, 5.95, 4.12, 2.55, (1.04, 1.13, 1.1))
        m.ell((elbow[0] - 0.88, elbow[1], elbow[2] + 0.63), (3.96, 3.72, 4.33), 1.64)
        m.chain(
            (elbow[0] + 1.72, elbow[1] - 0.29 * s, elbow[2] - 0.34),
            carp,
            3.83,
            2.31,
            2.18,
            (1.1, 1.0, 1),
        )
        m.ell((23.98 + 1.13 * s, 7.77 * s, 34.82), (3.64, 3.08, 8.33), 1.36, ry(-6.9))
        m.chain(
            (elbow[0] + 0.11, elbow[1], elbow[2] - 2.0),
            (carp[0] - 0.77, carp[1], carp[2]),
            2.14,
            1.37,
            1.03,
            (1.23, 0.82, 1.0),
        )
        m.ell(carp, (3.12, 2.38, 3.47), 1.24, ry(-4))
        m.chain(carp, pastern, 2.46, 2.64, 1.28, (1.05, 1, 1))
        m.chain(
            (carp[0] - 0.66, carp[1] + 1.68 * s, carp[2] + 1.0),
            (pastern[0] + 0.13, pastern[1] + 1.98 * s, 5.2),
            0.68,
            0.8,
            0.46,
        )
        # Thigh, broad stifle, recessed flank, long Achilles and hock.
        hip, knee, hock, heel, _ = legs(False, s)
        m.ell((-35.3 - 1.41 * s, 7.4 * s, 59), (11.16, 6.15, 16.54), 4.0, ry(-15))
        m.chain(
            (-39.85, 8.68 * s, 59.31),
            (-32.94 - 1.93 * s, 8.96 * s, 39.52),
            6.91,
            5.77,
            2.75,
            (1.06, 0.78, 1.18),
        )
        m.chain(hip, knee, 9.86, 5.08, 3.1, (1.11, 0.775, 1.16))
        m.ell((-29.18 - 1.7 * s, 10.93 * s, 51.66), (6.82, 3.8, 13.24), 2.44, ry(-19.7))
        m.ell((-36.61 - 1.32 * s, 11.52 * s, 55.85), (6.46, 3.13, 13.71), 2.36, ry(-10.5))
        m.ell(knee, (6.13, 4.48, 6.63), 2.48, ry(-12))
        m.chain(knee, hock, 5.0, 2.45, 2.66, (1, 1.03, 1.02))
        m.chain(
            (-33.51 - 1.6 * s, 8.72 * s, 41.6),
            (hock[0] - 0.35, hock[1], hock[2] + 1.93),
            4.11,
            1.47,
            1.88,
        )
        m.ell((-34.18 - 2.08 * s, 8.82 * s, 35.67), (5.63, 4.21, 11.37), 2.33, ry(44.21))
        m.ell((hock[0] - 0.34, hock[1], hock[2] + 0.25), (2.89, 2.29, 3.8), 1.54, ry(-16))
        m.chain(hock, heel, 2.57, 2.32, 1.08, (0.97, 0.92, 1.06))
        m.chain(
            (hock[0] - 1.51, hock[1], hock[2] + 1.96),
            (heel[0] - 0.91, heel[1], 6.23),
            1.12,
            1.15,
            0.95,
            (1.18, 0.88, 0.99),
        )
        for front in (True, False):
            foot(m, s, front)
    a = np.linspace(0.0, 1.0, 25)
    p = tail(a)
    r = pchip(a, [(0, 3.73), (0.18, 2.91), (0.38, 2.82), (0.66, 2.39), (0.87, 1.49), (1, 0.76)])[:, 0]
    for i in range(1, len(a)):
        m.chain(p[i - 1], p[i], r[i - 1], r[i], 2.85 if i < 3 else 0.62)


def foot(m, s, front):
    x, y = pawdef(front, s)
    l = 1.0 if front else 0.915
    m.ell((x + 0.81, y, 3.39), (4.51 * l, 3.63 * l, 2.91), 1.26, ry(10.93))
    m.ell((x + 1.78, y, 2.19), (4.17 * l, 3.89 * l, 1.98), 0.87)
    for i in range(4):
        p, a, r = toe(front, s, i)
        ro = rz(a) @ ry(13.0)
        # Raised knuckle and independent digital pad.
        m.ell(p - V(0.64, 0, -0.57), (2.78 * r, 1.337 * r, 2.08), 0.49, ro)
        m.ell(p, (2.411 * r, 1.29 * r, 1.766), 0.29, rz(a))
        m.chain(
            (x + 0.06, y + s * (i - 1.56) * 1.48 * r, 4.25),
            p + V(-0.61, 0, 1.04),
            1.22 * r,
            1.01 * r,
            0.74,
        )
    if front:
        m.ell((x - 0.05, y - s * 2.17, 9.79), (1.05, 0.98, 1.72), 0.68, ry(-20))

    # Soft, planted sole. Keep each paw's underside level.
    def trim(d, x, y, z):
        return np.maximum(d, 0.109 - z)

    sl = tuple(np.searchsorted(g, a) for g, a in zip(m.g, [x - 7, y - 5.8, -1.6]))
    hi = tuple(np.searchsorted(g, a) for g, a in zip(m.g, [x + 11.7, y + 5.8, 2]))
    view = tuple(slice(a, b) for a, b in zip(sl, hi))
    m.v[view] = np.maximum(m.v[view], (0.108 - m.g[2][view[2]])[None, None, :])


def lattice(quality, head_only=False):
    if head_only:
        return Clay(
            [
                [(23, 45, 0.33), (45, 56, 0.16), (56, 79, 0.113)],
                [(-19, -10, 0.235), (-10, 10, 0.1), (10, 19, 0.235)],
                [(43, 61, 0.31), (61, 80, 0.109), (80, 96, 0.162)],
            ],
            quality,
        )
    return Clay(
        [
            [
                (-83, -55, 0.54),
                (-55, -12, 0.333),
                (-12, 11, 0.521),
                (11, 39, 0.343),
                (39, 52, 0.23),
                (52, 79, 0.138),
            ],
            [(-22, -12, 0.37), (-12, 12, 0.154), (12, 22, 0.37)],
            [(-6, 7, 0.181), (7, 39, 0.385), (39, 59, 0.418), (59, 81, 0.129), (81, 97, 0.182)],
        ],
        quality,
    )


def build(quality=1, head_only=False):
    from skull import head

    t = time.perf_counter()
    clay = lattice(quality, head_only)
    if not head_only:
        body(clay)
    else:
        clay.ell((42, 0, 73), (13.46, 9.86, 10.65), 1.51, ry(-20))
    print("Body", round(time.perf_counter() - t, 2), flush=True)
    head(clay)
    print("Cranium", round(time.perf_counter() - t, 2), flush=True)
    p, f = clay.extract(4)
    del clay
    print("Skin range", p.min(0), p.max(0), "euler / non-manifold", manifold(p, f), flush=True)
    n = unit_normals(p, f)
    out = CACHE / ("bust.npz" if head_only else "body.npz")
    np.savez(out, p=p, f=f, n=n)
    print("Saved", out, "in", round(time.perf_counter() - t, 2), flush=True)


if __name__ == "__main__":
    build(float(sys.argv[1]) if len(sys.argv) > 1 else 1.0, "head" in sys.argv)
