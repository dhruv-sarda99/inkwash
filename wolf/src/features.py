"""Independent optical, dental and keratin surfaces mounted on the head and paws.
All coordinates use the same centimetre specimen as form.py."""

from collections import defaultdict
from math import pi

import numpy as np
from scipy.interpolate import CubicSpline
from scipy.ndimage import gaussian_filter1d
from scipy.spatial import cKDTree

from frame import (
    CACHE,
    EDITION,
    F,
    H,
    S,
    V,
    Y,
    Z,
    bell,
    cast,
    eye,
    eyeAxes,
    lateral,
    lip,
    mix,
    norm,
    pawdef,
    radius,
    rx,
    ry,
    rz,
    side,
    toe,
    unit,
    xyz,
)
from surface import Clay, pchip, unit_normals


def curve(points, r, sign):
    p = np.asarray(points, "f")
    knots = np.r_[0, np.cumsum(norm(p[1:] - p[:-1]))]
    return CubicSpline(knots, p, axis=0)(np.linspace(0, knots[-1], r, endpoint=sign))


def meshgrid(v, wrap=False, flip=False, col=None):
    a, b = v.shape[:2]
    idx = np.arange(a * b, dtype="i").reshape((a, b))
    if wrap:
        idx = np.concatenate((idx, idx[:, :1]), axis=1)
    f = np.stack([idx[:-1, :-1], idx[:-1, 1:], idx[1:, 1:], idx[1:, :-1]], -1).reshape(-1, 4)
    if flip:
        f = f[:, ::-1]
    return (cast(v.reshape(-1, 3)), f)


def tube(path, r, axis=Y, taper=1.0, w=14, count=None):
    path = cast(path)
    if count is not None:
        path = curve(path, count, True)
    n = unit(np.gradient(path, axis=0))
    ax = unit(np.cross(n, axis))
    dn = np.cross(n, ax)
    theta = np.linspace(0.0, 2 * pi, w, endpoint=False)[None, :, None]
    R = np.interp(np.linspace(0, 1, len(path)), np.linspace(0, 1, np.size(r)), np.ravel(r))[
        :, None, None
    ]
    vol = path[:, None, :] + R * (
        ax[:, None, :] * np.cos(theta) + dn[:, None, :] * (np.sin(theta) * taper)
    )
    return meshgrid(vol, True)


def oval(o, r, rot=np.eye(3), w=26, h=15, shape=1.0):
    p = np.linspace(-pi / 2 + 0.0001, pi / 2 - 0.0001, h)[:, None]
    t = np.linspace(0, 2 * pi, w, endpoint=False)[None, :]
    v = xyz(np.cos(t) * np.cos(p), np.sin(t) * np.cos(p), np.sin(p))
    if shape != 1:
        v = np.sign(v) * np.abs(v) ** shape
    return meshgrid(o + (v * r) @ rot.T, True)


class Detail:
    def __init__(self, body):
        self.all = defaultdict(list)
        self.p = F(body[body[:, 0] > 41])

    def add(self, k, part, col=V(0.01, 0.009, 0.009), head=True):
        p, f = part
        p = H(p) if head else p
        n = unit_normals(p, f)
        c = cast(np.broadcast_to(col, p.shape))
        self.all[k].append((p, f, n, c))

    def finish(self):
        data = {}
        groups = []
        parts = []
        faces = []
        cols = []
        normals = []
        base = 0
        for name, chunks in self.all.items():
            start = base
            for p, f, n, c in chunks:
                parts.append(p)
                faces.append(f + base)
                cols.append(c)
                normals.append(n)
                base += len(p)
            groups.append((name, start, base))
        data.update(
            p=cast(np.concatenate(parts)),
            f=np.vstack(faces).astype("i"),
            n=cast(np.concatenate(normals)),
            c=cast(np.concatenate(cols)),
            group=np.array(groups),
        )
        for k in ("p", "n", "c"):
            assert np.isfinite(data[k]).all()
        np.savez(CACHE / "parts.npz", **data)
        print(len(groups), "parts", base, "vertices")

    def nose(self):
        m = Clay(
            [[(24.57, 31.8, 0.038)], [(-4, 4, 0.038)], [(-5.7, 3.22, 0.041)]],
            0.65 if EDITION == "lite" else 1.0,
        )
        m.blend(
            2,
            [
                (-3.694, 28.46, 0, 0.135, 0.27),
                (-3.59, 28.49, 0, 0.69, 0.85),
                (-3.31, 28.46, 0, 1.17, 1.54),
                (-2.78, 28.29, 0, 1.63, 2.31),
                (-2.26, 28.19, 0, 1.89, 2.59),
                (-1.64, 28.12, 0, 2.02, 2.73),
                (-0.91, 28.08, 0, 2.06, 2.706),
                (-0.22, 27.92, 0, 2.05, 2.53),
                (0.316, 27.61, 0, 1.82, 2.29),
                (0.788, 27.21, 0, 1.41, 1.81),
                (1.086, 26.94, 0, 1.05, 1.37),
                (1.196, 26.89, 0, 0.35, 0.73),
            ],
            0.14,
            2.42,
        )
        m.ell((28.86, 0, -1.13), (1.34, 2.47, 1.01), 0.38, ry(-7))
        for s in [-1, 1]:
            m.ell((28.67, s * 1.94, -1.31), (1.19, 0.82, 1.22), 0.46, rz(s * 8.0))
            m.ell(
                (29.69, s * 1.484, -1.796),
                (1.568, 0.676, 0.693),
                0.17,
                rz(17 * s) @ rx(s * -13.0) @ ry(10.0),
                True,
                2.24,
            )
            m.ell((29.74, s * 1.59, -1.83), (1.02, 0.826, 0.495), 0.22, rz(13 * s) @ rx(-17 * s), True)
            m.chain((29.74, s * 1.58, -1.66), (29.18, s * 2.38, -2.13), 0.46, 0.196, 0.11, cut=True)
            m.chain((29.18, s * 2.38, -2.13), (28.75, s * 2.78, -1.35), 0.215, 0.133, 0.083, cut=True)
            m.ell((29.56, s * 1.1, -2.65), (0.6, 0.712, 0.6), 0.21, rz(9 * s))
            m.ell((28.7, s * 1.274, -2.09), (0.38, 0.377, 0.43), 0.076, cut=True)
        m.chain((29.71, 0, -3.75), (30.09, 0, -2.56), 0.163, 0.063, 0.079, cut=True)
        v, f = m.extract(3)
        x, y, z = v.T
        from coat import noise

        # Roll the top of the nose into the short hair on the bridge.
        z -= 0.137 * (y / 1.81) ** 2 * S(-0.295, 0.984, z)
        z += 0.063 * bell(y / 0.88) * S(-0.06, 1.02, z) * S(25.93, 27.18, x)
        level = S(27.9, 29.3, x) * S(-3.51, -1.37, z)
        ridge = np.abs(noise(v, 0.086, 19.8))
        granules = noise(v, 0.0492, 0.197) + 0.68 * noise(v, 0.179, 22.0)
        bump = unit_normals(v, f) * ((0.003 - 0.007 * ridge + 0.0089 * granules) * level)[:, None]
        v += bump
        color = (
            np.array([0.0118, 0.0101, 0.0101])[None, :] * np.clip(0.88 + 0.16 * z, 0.08, 1.3)[:, None]
        )
        shade = 0.055 + 0.945 * S(28.65, 29.85, x + 0.59 * (abs(y) - 1.3) ** 2 + 0.89 * (z + 1.91) ** 2)
        color *= (shade * np.clip(1.0 + 0.221 * granules, 0.38, 1.78))[:, None]
        self.add("Rhinarium", (v, f), color)
        self.add(
            "Nasal cleft",
            tube(
                [
                    [28.91, 0, -3.21],
                    [28.33, 0, -3.66],
                    [28.06, 0, -4.19],
                    [27.79, 0, -4.62],
                    [27.64, 0, -4.89],
                ],
                [0.26, 0.209, 0.123, 0.119, 0.189],
                count=30,
            ),
            (0.005, 0.003, 0.004),
        )

    def eyes(self, s):
        k = side(s)
        e = eye * lateral(s)
        n, b, u = eyeAxes(s)
        g = unit(V(0.984, 0.197 * s, 0.049))
        h = unit(np.cross(Z, g))
        v = unit(np.cross(g, h))
        rotation = np.stack((g, h, v), 1)
        self.add(
            "Sclera" + k, oval(e, [radius - 0.047] * 3, rotation, w=76, h=51), (0.021, 0.012, 0.009)
        )
        t = np.linspace(0.0, 2.0 * pi, 216, endpoint=False)[None, :]
        l = np.linspace(0.00045, 1.0, 58)[:, None]
        r = l * 0.942
        q = np.sqrt((radius - 0.016) ** 2 - r * r) - 0.019 * (1.0 - l * l)

        def shell(d):
            return (
                e + g * d[..., None] + (np.cos(t) * r)[..., None] * h + (np.sin(t) * r)[..., None] * v
            )

        lam = np.arctan2(np.sin(t), np.cos(t))
        rng = np.random.default_rng(301 + s)
        rays = gaussian_filter1d(rng.normal(0, 1, t.shape[1]), 0.72, mode="wrap")
        mask = np.cos(41 * lam + 0.3 * np.sin(l * 8) + np.sin(lam * 11) * 1.6)
        sparkle = rays * 0.23 + 0.115 * mask + 0.073 * np.sin(78 * lam + 1.9 * np.sin(lam * 23) + l * 3)
        valley = 0.466 + 0.039 * np.sin(12 * lam) + 0.048 * np.sin(7 * lam)
        pupil = S(0.387, 0.422, l)
        light = (0.716 - 0.31 * np.sin(t) + sparkle) * (
            0.69 + 0.27 * bell((l - 0.71) / 0.222) - 0.17 * bell((l - valley) / 0.047)
        )
        c = (
            xyz(0.425, 0.272, 0.091) * light[..., None]
            + xyz(0.064, 0.092, 0.041) * S(0.6, 0.94, l)[..., None]
        ) * pupil[..., None] * S(0.961, 0.804, l)[..., None] + V(0.002, 0.00165, 0.00085)
        self.add("Iris" + k, meshgrid(shell(q), True, True), c.reshape(-1, 3))
        self.add(
            "Cornea" + k,
            meshgrid(
                shell(np.sqrt((radius + 0.014) ** 2 - r * r) + 0.041 * (1.0 - l * l) ** 2), True, True
            ),
            (0.038, 0.022, 0.014),
        )
        # Lay a continuous rim from the eyeball over the sculpted orbital opening.
        a = np.linspace(0.0, pi * 2, 124, endpoint=False)
        c = np.cos(a)
        ss = np.sin(a)
        w = 1.284 * c
        arc = ss * np.where(ss > 0.0, 0.816, 0.674) * (0.85 + 0.15 * np.abs(ss)) + 0.168 * c - 0.032

        def proj(w0, h0, p):
            return e + b * w0[:, None] + u * h0[:, None] + n * p[:, None]

        d = self.p - e
        P = d @ n
        ok = (np.abs(P) < 3.6) & (np.abs(d @ b) < 4.7) & (np.abs(d @ u) < 4.2)
        tree = cKDTree(np.stack([d[ok] @ b, d[ok] @ u], axis=1))

        def at(w, h):
            indices = tree.query(np.stack([w, h], axis=1), k=6)[1]
            return gaussian_filter1d(P[ok][indices].max(1), 3.0, mode="wrap")

        orig = np.sqrt(np.maximum(0.1, (radius + 0.014) ** 2 - w * w - arc * arc))
        outer_w = w + 0.98 * c
        outer_h = arc + 1.1 * ss + 0.06 * c
        outer_l = at(outer_w, outer_h)
        # Black wet edge, meibomian lip, then an outer plane merging into skin.
        wet = []
        surround = []
        for delta, depth in (
            (-0.046, -0.156),
            (-0.021, -0.022),
            (0.005, 0.041),
            (0.054, 0.066),
            (0.097, 0.097),
            (0.139, 0.082),
            (0.172, 0.06),
            (0.195, 0.046),
        ):
            point = proj(
                w + delta * c, arc + delta * ss, orig + depth + np.maximum(0.0, -c) * delta * 0.82
            )
            wet.append(point)
        self.add("Waterline" + k, meshgrid(np.stack(wet), True, s > 0), (0.008, 0.004, 0.003))
        for u0 in np.linspace(0.0, 1.0, 15):
            alpha = S(0.0, 1.0, u0)
            l2 = mix(orig + 0.077 + 0.167 * np.maximum(0.0, -c), outer_l - 0.38, alpha)
            l2 += 0.074 * np.sin(u0 * pi) + 0.076 * bell((u0 - 0.26) / 0.225) * np.maximum(ss, 0.0)
            surrounding = proj(mix(w + 0.132 * c, outer_w, u0), mix(arc + 0.132 * ss, outer_h, u0), l2)
            surround.append(surrounding)
        shade = mix(
            V(0.024, 0.015, 0.011),
            V(0.441, 0.37, 0.287),
            np.linspace(0, 1, len(surround))[:, None, None] ** 1.31,
        )
        self.add(
            "Eyelid" + k,
            meshgrid(np.stack(surround), True, s > 0),
            np.broadcast_to(shade, np.array(surround).shape).reshape(-1, 3),
        )
        # Tapered tear duct, set into the inner corner.
        self.add(
            "Waterline" + k,
            tube(
                [wet[3][62], e - b * 1.351 - u * 0.46 + n * 1.05, e - b * 1.78 - u * 0.72 + n * 1.22],
                [0.146, 0.143, 0.003],
                axis=n,
                count=14,
            ),
            (0.009, 0.004, 0.003),
        )

    def mouth(self):
        x = np.linspace(11.14, 27.94, 132)
        centers = pchip(
            x,
            [
                (11.0, 7.58, -0.02, 0.24, 0.1),
                (12.7, 6.43, -0.13, 0.49, 0.19),
                (14.1, 5.29, -0.13, 0.714, 0.34),
                (16.3, 4.13, -0.124, 0.83, 0.504),
                (18.44, 3.91, -0.16, 0.716, 0.487),
                (20.18, 3.68, -0.09, 0.714, 0.405),
                (22.15, 3.36, -0.165, 0.717, 0.403),
                (23.7, 3.13, -0.126, 0.66, 0.423),
                (25.51, 2.92, -0.181, 0.64, 0.425),
                (26.57, 2.34, -0.15, 0.857, 0.396),
                (27.26, 1.559, -0.089, 1.04, 0.355),
                (27.68, 0.81, 0.014, 1.06, 0.29),
                (27.94, 0, 0.042, 0.81, 0.27),
            ],
        )
        T = np.arange(22)[None, :] * (2 * pi / 22.0)
        y, dz, dy, r = centers.T
        for s in (-1, 1):

            def lips(r0, y0, z0, xx):
                return xyz(
                    xx[:, None],
                    s * (y0[:, None] + dy[:, None] * np.cos(T)),
                    z0[:, None] + r0[:, None] * np.sin(T),
                )

            self.add(
                "Upper lip",
                meshgrid(lips(r * 0.899, y * 0.98, lip(x) + dz, np.minimum(x, 27.79)), True, s < 0),
                (0.009, 0.006, 0.006),
            )
            # Round the lip around the incisors in plan view. A section kept
            # in the YZ plane would let the corner teeth pierce the front.
            y0 = y * 0.863
            toe = S(25.28, 27.27, x)
            front = 25.54 + 1.706 * np.sqrt(np.maximum(0.02, 1.0 - (y0 / 2.739) ** 2))
            x0 = mix(x - 0.045, front, toe)
            vx, vy = -np.gradient(y0), np.gradient(x0)
            vy[-1] = 0.0
            gauge = np.hypot(vx, vy)
            radius0 = mix(dy, 0.393, S(25.6, 27.19, x))
            cx = radius0 * vx / gauge
            cy = radius0 * vy / gauge
            z0 = lip(x) + dz - 0.246 - 0.156 * toe
            lower = xyz(
                x0[:, None] + cx[:, None] * np.cos(T),
                s * (y0[:, None] + cy[:, None] * np.cos(T)),
                z0[:, None] + (r * 0.747 + toe * 0.142)[:, None] * np.sin(T),
            )
            self.add("Lower lip", meshgrid(lower, True, s < 0), (0.011, 0.008, 0.007))
        self.add(
            "Throat",
            oval(V(13.31, 0, -4.23), [3.45, 4.71, 2.37], ry(4.0), w=45, h=22),
            (0.025, 0.0045, 0.0041),
        )
        self.add(
            "Palate",
            oval(V(19.71, 0, -3.79), [7.57, 2.61, 0.73], ry(3.0), w=64, h=29, shape=0.77),
            (0.093, 0.028, 0.025),
        )
        # The tongue sits behind the incisors with a shallow central groove.
        tongue, faces = oval(V(18.82, 0, -5.71), [7.17, 1.78, 0.766], ry(2.0), w=88, h=39, shape=0.84)
        tx, ty, tz = tongue.T
        groove = bell(ty / 0.141) * S(15.0, 22.0, tx) * S(-5.95, -5.14, tz)
        tz -= 0.073 * groove
        self.add("Tongue", (tongue, faces), V(0.109, 0.024, 0.027) * (1.0 - 0.31 * groove[:, None]))
        # Mucosal fold stretches from the corner, closing the cheek pocket.
        for s in (-1, 1):
            u = np.linspace(0.0, 1.0, 27)[None, :]
            v = np.linspace(0.0, 1.0, 13)[:, None]
            x0 = 10.16 + 11.86 * u - 0.72 * np.sin(np.pi * v) * u
            y0 = s * (5.48 - 3.71 * u - 0.198 * np.sin(np.pi * v) + 0.08 * np.cos(u * pi * 5.93))
            z0 = lip(x0) + 0.722 - 1.568 * v
            c = np.broadcast_to(
                V(0.044, 0.0089, 0.0098) * (1.0 - np.sin(pi * v)[:, None, :] * 0.5), (13, 27, 3)
            ).reshape(-1, 3)
            self.add("Cheek pocket", meshgrid(xyz(x0, y0, z0), False, s < 0), c)

    def teeth(self):
        from bite import dental

        dental(self)

    def claws(self):
        for s in (-1, 1):
            for front in (True, False):
                k = ("Fore" if front else "Hind") + side(s)
                x, y = pawdef(front, s)
                for j in range(4):
                    p, a, l = toe(front, s, j)
                    rot = rz(a)
                    arr = np.array(
                        [
                            [0.895, 0, 0.255],
                            [1.88, 0, 0.156],
                            [2.51, 0, -0.188],
                            [2.94, 0, -0.626],
                            [3.248, 0, -1.091],
                            [3.34, 0, -1.43],
                        ]
                    )
                    track = p + (arr * V(l * 0.94, l, 1.0)) @ rot.T
                    self.add(
                        "Claws " + k,
                        tube(
                            track,
                            [0.18, 0.647, 0.524, 0.313, 0.171, 0.045],
                            axis=Y,
                            w=19,
                            count=23,
                            taper=0.652,
                        ),
                        (0.048, 0.035, 0.028),
                        False,
                    )
                    self.add(
                        "Pads " + k,
                        oval(
                            p * V(1, 1, 0) + V(0.55, 0, 0.52),
                            [1.71 * l, 0.99 * l, 0.524],
                            rot,
                            w=24,
                            h=17,
                            shape=0.83,
                        ),
                        (0.023, 0.019, 0.019),
                        False,
                    )
                self.add(
                    "Pads " + k,
                    oval(V(x + 0.79, y, 0.65), [2.86 * l, 2.445 * l, 0.653], w=36, h=22, shape=0.83),
                    (0.028, 0.021, 0.017),
                    False,
                )
                if front:
                    self.add(
                        "Carpal pad" + side(s),
                        oval(V(x - 3.06, y, 11.679), [0.87, 1.27, 1.29], ry(17)),
                        (0.021, 0.015, 0.014),
                        False,
                    )
                    self.add(
                        "Dewclaw" + side(s),
                        tube(
                            [
                                [x + 0.08, y - s * 2.16, 10.35],
                                [x + 0.68, y - s * 2.86, 9.11],
                                [x + 1.25, y - s * 2.99, 8.12],
                                [x + 1.31, y - s * 2.92, 7.62],
                            ],
                            [0.32, 0.434, 0.271, 0.016],
                            axis=Y,
                            count=18,
                        ),
                        (0.046, 0.032, 0.024),
                        False,
                    )


def generate():
    d = Detail(np.load(CACHE / "body.npz")["p"])
    d.nose()
    for s in (-1, 1):
        d.eyes(s)
    d.mouth()
    d.teeth()
    d.claws()
    d.finish()


if __name__ == "__main__":
    generate()
