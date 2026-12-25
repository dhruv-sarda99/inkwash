"""Spot whiskers, orbital down and eyelashes. The wet lid stays uncovered."""

from math import pi

import numpy as np
from scipy.spatial import cKDTree

from coat import pigment, tint
from frame import CACHE, F, H, S, V, X, cast, dot, eye, eyeAxes, headR, lateral, sat, side, unit

rng = np.random.default_rng(1105534)


def uvmap(ids, u, v):
    return cast(np.stack((ids % 1000 + 0.08 + 0.84 * u, ids // 1000 + 0.08 + 0.84 * v), axis=1) * 0.001)


def store(name, p, w, c, uv, ids):
    print(name, len(w), flush=True)
    np.savez(
        CACHE / ("coat-" + name + ".npz"),
        p=cast(p),
        w=cast(w),
        tint=cast(c),
        uv=cast(uv),
        ids=ids.astype("i"),
    )


def whiskers(raw):
    p, f = raw["p"], raw["f"]
    where = np.flatnonzero(p[f[:, 0], 0] > 50.0)
    q = F(p[f[where]].mean(axis=1))
    search = cKDTree(q)
    data = []

    def hair(origin, s, ctrl, width, shade):
        j = search.query(origin * lateral(s))[1]
        path = H([q[j]] + [q[j] + V(*pt) * lateral(s) for pt in ctrl])
        data.append((path, width, shade, where[j]))

    u = rng.uniform
    for s in (1, -1):
        for k in range(4):
            for i in range(6):
                x = 26.94 - i * 0.786 + 0.046 * k + u(-0.2, 0.2)
                y = 3.69 - 0.23 * (x - 24.98)
                z = -4.25 + 0.704 * k + u(-0.19, 0.19)
                delta = u(2.21, 6.14) + 0.476 * i + 0.097 * k
                bow = u(-0.72, 0.92)
                lift = u(0.15, 1.19) + 0.14 * k
                dx = u(-6.1, 0.69) + (x - 23.7) * 0.521
                fall = u(1.51, 4.11) + 1.0 - 0.51 * k
                w = u(0.006, 0.0157)
                d = u(0.016, 0.133)
                if i > 3 and k < 2:
                    d = u(0.163, 0.577)
                hair(
                    V(x, y, z),
                    s,
                    [
                        (
                            dx * t - 0.19 * np.sin(t * pi),
                            delta * t,
                            lift * np.sin(t * pi * 0.87) + bow * t - fall * t * t,
                        )
                        for t in [0.24, 0.5, 0.77, 1.0]
                    ],
                    w,
                    V(d, d * 0.94, d * 0.91),
                )
        for j in range(8):
            delta = u(1.36, 3.35)
            L = u(0.97, 4.0)
            dy = u(1.5, 3.55)
            p0 = V(17.36 - u(1.2, 2.58), u(4.98, 6.09), u(3.16, 3.84))
            hair(
                p0,
                s,
                [
                    (t * delta - t * t * 1.69, dy * t, L * t + 0.29 * np.sin(t * pi))
                    for t in [0.25, 0.5, 0.75, 1.0]
                ],
                u(0.009, 0.014),
                V(0.185, 0.169, 0.126),
            )
        for j in range(7):
            L = u(0.39, 1.6)
            dx = u(-1.0, 1.12)
            dy = u(0.2, 1.66)
            hair(
                V(25.45, u(0.1, 2.54), -8.02),
                s,
                [(t * dx, t * dy, -L * t) for t in (0.25, 0.50, 0.75, 1.0)],
                0.014,
                V(0.319, 0.305, 0.281),
            )
    v, w, c, k = map(np.array, zip(*data))
    store("whiskers", v, w, c, uvmap(k, 0.5, 0.5), k)


def eyes(raw):
    for name, a, b in raw["group"]:
        if not name.startswith("Eyelid"):
            continue
        s = 1 if name.endswith("L") else -1
        a = int(a)
        b = int(b)
        p = raw["p"][a:b]
        f = raw["f"]
        f = f[(f[:, 0] >= a) & (f[:, 0] < b)] - a
        count = 6481
        ids = rng.integers(len(f), size=count)
        u, v = rng.uniform(0.001, 0.999, (2, count))
        lower = np.minimum(u, v)
        weight = np.stack([1.0 - np.maximum(u, v), u - lower, lower, v - lower], axis=1)
        points = p[f[ids]]
        center = F((points * weight[:, :, None]).sum(1))
        n, h, r = eyeAxes(s)
        d = center - eye * lateral(s)
        wid = d @ h
        high = d @ r
        outward = unit(wid[:, None] * h + 1.2 * high[:, None] * r)
        cover = ids // 124 / 14.0
        normals = unit(np.cross(points[:, 2] - points[:, 0], points[:, 3] - points[:, 1])) @ headR
        normals = normals * np.where(dot(normals, n)[:, None] < 0.0, -1.0, 1.0)
        g = unit(
            outward
            + 0.095 * normals
            + n * 0.15
            - X * 0.13
            + V(0, 0.093 * s, 0.056)
            + rng.normal(0.0, 0.15, size=center.shape)
        )
        alpha = sat(np.hypot(wid * 0.758, (high - 0.135 * wid) * 1.28) - 0.99)
        length = rng.uniform(0.085, 0.455, size=count) + cover * 0.571
        band = cover * 1.11 + alpha * 0.18 + (0.1 * rng.normal(size=count))
        c = tint(V(0.026, 0.016, 0.012), V(0.568, 0.472, 0.38), S(0.1, 0.86, band))
        c = tint(c, V(0.047, 0.029, 0.021), S(0.24, 0.98, high) * 0.71 + S(0.017, -1.0, wid) * 0.63)
        c = tint(c, V(0.077, 0.043, 0.026), S(0.41, -0.64, high) * S(-1.31, -0.54, high) * 0.61)
        # Warm lower orbital fur breaks up the silhouette of the dark margin.
        blend = S(-0.032, -0.706, high) * S(0.023, 0.49, cover) * (0.4 + 0.6 * S(-1.4, 0.3, wid))
        c = tint(c, V(0.439, 0.332, 0.229), blend)
        c = tint(c, V(0.64, 0.56, 0.443), S(0.274, 0.74, cover) * S(-0.05, -1.28, high) * 0.73)
        length *= 1.0 - S(0.24, 0.02, cover) * 0.62
        length *= 1.0 + S(0.0, -0.84, high) * 0.33
        # Longer outer lashes catch a narrow edge of light.
        lash = (cover < 0.11) & (high > 0.16) & (rng.random(count) < 0.23)
        length[lash] = rng.uniform(0.26, 0.64, lash.sum())
        g[lash] = unit(0.64 * n + outward[lash] * 0.56 + h * 0.31)
        c[lash] = V(0.008, 0.005, 0.004)
        # Fade the orbital tufts into the face colour beyond the wet edge.
        original = pigment(H(center))
        c = tint(c, original, S(0.27, 0.89, cover) * 0.74)
        c *= rng.uniform(0.31, 1.41, size=count)[:, None]
        h0 = high - 0.17 * wid
        under = S(-0.542, -1.232, h0) * S(-1.91, -1.0, wid) * S(1.99, 0.91, wid)
        weight = S(0.19, 0.88, np.sqrt((1.6 * wid) ** 2 + h0**2) - 0.36)
        tone = 0.6 + np.clip(c[:, 0] * 1.38, 0.0, 0.59)
        c = tint(c, V(0.699, 0.562, 0.392) * tone[:, None], 0.73 * under * weight)
        rad = rng.uniform(0.0044, 0.0096, size=count)
        path = np.stack(
            [
                H(center + (t * (g + outward * 0.16 * t)) * length[:, None])
                for t in (0.0, 0.256, 0.511, 0.775, 1.0)
            ],
            1,
        )
        store("brow" + side(s), path, rad, c, uvmap(ids, u, v), ids)


if __name__ == "__main__":
    whiskers(dict(np.load(CACHE / "body.npz")))
    eyes(dict(np.load(CACHE / "parts.npz")))
