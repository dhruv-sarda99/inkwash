"""A nonuniform grid lets the sculpt resolve eyelids and soft paw pads without voxelising
the entire animal at the resolution of the face. Quads are relaxed tangentially."""

from itertools import product

import numpy as np
from scipy.interpolate import PchipInterpolator
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import connected_components

from frame import V, cast, dot, mix, norm, sat, unit, xyz


def ramp(seq, quality=1.0):
    parts = [
        np.linspace(a, b, 1 + int(np.ceil((b - a) / h * quality)), dtype="f")[:-1] for a, b, h in seq
    ]
    return np.concatenate(parts + [V(seq[-1][1])])


def pchip(t, A):
    a = np.array(A, "f")
    return PchipInterpolator(a[:, 0], a[:, 1:], extrapolate=True)(np.clip(t, a[0, 0], a[-1, 0])).astype(
        "f"
    )


def sm(a, b, k):
    if k <= 1.0e-6:
        return np.minimum(a, b)
    return np.minimum(a, b) - np.maximum(0.0, k - np.abs(a - b)) ** 2 * (0.25 / k)


def subtract(a, b, k):
    return -sm(-a, b, k)


def boxdist(x, y, z, r):
    return (np.sqrt((x / r[0]) ** 2 + (y / r[1]) ** 2 + (z / r[2]) ** 2) - 1) * min(r)


def ell(p, c, r):
    return (norm((p - c) / r) - 1.0) * min(r)


class Clay:
    def __init__(self, steps, scale=1):
        self.g = [ramp(a, scale) for a in steps]
        self.v = np.full(tuple(map(len, self.g)), 2e4, "f")
        print("Working volume", self.v.shape, round(self.v.nbytes / 1024**2, 1), "MiB", flush=True)

    def apply(self, lo, hi, k, fun, cut=False, pad=0):
        r = k + max(0.9, k * 0.23) + pad
        sl = tuple(
            slice(np.searchsorted(g, m - r), np.searchsorted(g, M + r, "right"))
            for g, m, M in zip(self.g, lo, hi)
        )
        view = self.v[sl]
        if view.size == 0:
            raise ValueError((lo, hi))
        vec = [g[s] for g, s in zip(self.g, sl)]
        x, y, z = np.ix_(*vec)
        d = fun(x, y, z)
        view[...] = (subtract if cut else sm)(view, d, k)

    def ell(self, pos, r, k=0.3, rot=None, cut=False, shape=2.0):
        p = cast(pos)
        r = cast(r)
        a = np.eye(3, dtype="f") if rot is None else rot
        margin = np.sqrt((a * a) @ (r * r)) * (1.0 if shape == 2.0 else 1.23)

        def field(x, y, z):
            x = x - p[0]
            y = y - p[1]
            z = z - p[2]
            v = [(x * a[0, i] + y * a[1, i] + z * a[2, i]) / r[i] for i in range(3)]
            length = (
                np.sqrt(sum(q * q for q in v))
                if shape == 2.0
                else sum(np.abs(q) ** shape for q in v) ** (1.0 / shape)
            )
            return (length - 1.0) * np.sqrt(r.min() * np.median(r))

        self.apply(p - margin, p + margin, k, field, cut)

    def chain(self, a, b, r0, r1=None, k=1.0, scale=(1, 1, 1), cut=False):
        if r1 is None:
            r1 = r0
        a = cast(a)
        b = cast(b)
        s = cast(scale)
        d = (b - a) / s
        pad = max(r0, r1) * s

        def field(x, y, z):
            q = [(v - a[i]) / s[i] for i, v in enumerate((x, y, z))]
            u = sat(sum(q[i] * d[i] for i in range(3)) / dot(d, d))
            return np.sqrt(sum((q[i] - d[i] * u) ** 2 for i in range(3))) - mix(r0, r1, u)

        self.apply(np.minimum(a, b) - pad, np.maximum(a, b) + pad, k, field, cut)

    def blend(self, axis, table, k=0.5, ar=2.0, limit=None, cut=False):
        # Each row gives coordinate, centre across the other two axes, two radii.
        a = cast(table)
        other = [i for i in range(3) if i != axis]
        lo, hi = np.zeros(3, "f"), np.zeros(3, "f")
        lo[axis] = a[0, 0]
        hi[axis] = a[-1, 0]
        for i, n in enumerate(other):
            lo[n] = np.min(a[:, 1 + i] - a[:, 3 + i])
            hi[n] = np.max(a[:, 1 + i] + a[:, 3 + i])

        def field(x, y, z):
            v = [x, y, z]
            u = v[axis]
            c, d, r, s = np.moveaxis(pchip(u, a), -1, 0)
            A = np.abs((v[other[0]] - c) / r)
            B = np.abs((v[other[1]] - d) / s)
            radial = (np.sqrt(A * A + B * B) if ar == 2 else (A**ar + B**ar) ** (1.0 / ar)) - 1
            dist = radial * np.sqrt(r * s)
            dist = np.maximum(dist, np.maximum(a[0, 0] - u, u - a[-1, 0]))
            return dist if limit is None else limit(dist, x, y, z)

        self.apply(lo, hi, k, field, cut)

    def clean(self):
        # Resolve ambiguous saddles on the samples before quad extraction. Always
        # fill the closer of the two outside corners so that the process converges.
        for _ in range(12):
            bits = self.v < 0.0
            changes = 0
            for i in range(3):
                g = np.moveaxis(bits, i, 0)
                grid = np.moveaxis(self.v, i, 0)
                mask = g[:, :-1, :-1] != g[:, 1:, :-1]
                mask &= g[:, :-1, :-1] == g[:, 1:, 1:]
                mask &= g[:, :-1, 1:] == g[:, 1:, :-1]
                ij = np.argwhere(mask)
                if len(ij):
                    for a, b, c in ij:
                        sub = grid[a, b : b + 2, c : c + 2]
                        where = np.unravel_index(np.where(sub >= 0.0, sub, np.inf).argmin(), (2, 2))
                        sub[where] = -0.023
                    changes += len(ij)
            if changes:
                continue
            # A pair of equal signs only at opposite corners of a cube can
            # produce two independent vertex fans which share a point.
            cubes = [
                tuple(slice(j, m - 1 + j) for j, m in zip(c, bits.shape))
                for c in product([0, 1], repeat=3)
            ]
            qq = bits[cubes[0]].astype("uint8")
            for k in range(1, 8):
                qq += bits[cubes[k]] * np.uint8(1 << k)
            pat = np.zeros(256, bool)
            for k in range(4):
                v = (1 << k) + (1 << (7 - k))
                pat[v] = pat[255 - v] = True
            ij = np.argwhere(pat[qq])
            if not len(ij):
                break
            for a, b, c in ij:
                cells = self.v[a : a + 2, b : b + 2, c : c + 2]
                count = (cells < 0.0).sum()
                if count == 6:
                    cells[
                        np.unravel_index(np.where(cells >= 0.0, cells, np.inf).argmin(), (2, 2, 2))
                    ] = -0.012
                elif count == 2:
                    cells[
                        np.unravel_index(np.where(cells < 0.0, cells, -np.inf).argmax(), (2, 2, 2))
                    ] = 0.012

    def extract(self, relax=3, main=True):
        self.clean()
        f = self.v
        axes = self.g
        for i in range(3):
            assert (np.take(f, [0, -1], axis=i) > 0).all(), ("cut off", i)
        neg = f < 0
        state = neg[:-1, :-1, :-1]
        hit = np.zeros_like(state)
        corners = np.array(list(product((0, 1), repeat=3)), "i")
        for c in corners[1:]:
            hit |= state != neg[tuple(slice(j, n + j) for j, n in zip(c, state.shape))]
        ijk = np.argwhere(hit).astype("i")
        lut = np.full(state.shape, -1, "i")
        lut[tuple(ijk.T)] = np.arange(len(ijk))
        del hit
        cornersV = np.stack([f[tuple((ijk + d).T)] for d in corners], 0)
        pos = np.zeros_like(ijk, "f")
        num = np.zeros(len(ijk), "f")
        quads = []
        triaxis = np.eye(3, dtype="i")
        for a in range(3):
            for j, c in enumerate(corners):
                if c[a]:
                    continue
                p, q = cornersV[j], cornersV[j + (4 >> a)]
                mask = (p < 0) != (q < 0)
                pos[mask] += c
                pos[mask, a] += p[mask] / (p[mask] - q[mask])
                num[mask] += 1
            h = ijk[(cornersV[0] < 0) != (cornersV[4 >> a] < 0)]
            u, v = triaxis[(a + 1) % 3], triaxis[(a + 2) % 3]
            qi = np.stack([lut[tuple(p.T)] for p in [h, h - u, h - u - v, h - v]], axis=1)
            rev = ~neg[tuple(h.T)]
            qi[rev] = qi[rev, ::-1]
            quads.append(qi)
        faces = np.concatenate(quads, axis=0)
        w = pos / num[:, None]
        assert faces.min() >= 0 and np.isfinite(w).all()
        p = xyz(*(mix(g[i], g[i + 1], s) for g, i, s in zip(axes, ijk.T, w.T)))
        if main:
            A = adj(p, faces)
            n, key = connected_components(A, directed=False)
            if n > 1:
                counts = np.bincount(key)
                keep = key == counts.argmax()
                print("Discard stray voxels", np.sum(~keep), flush=True)
                new = np.cumsum(keep) - 1
                faces = new[faces[keep[faces[:, 0]]]].astype("i")
                p = p[keep]
        a = adj(p, faces)
        count = (a @ np.ones((len(p), 1), "f")).clip(min=1)
        for i in range(relax):
            p += 0.51 * ((a @ p) / count - p)
            p -= 0.27 * ((a @ p) / count - p)
        print("Extracted", len(p), "vertices", len(faces), "quads", flush=True)
        return cast(p), faces


def adj(p, f):
    a = f.ravel()
    b = np.roll(f, -1, 1).ravel()
    return coo_matrix((np.ones(len(a), "f"), (a, b)), (len(p), len(p))).tocsr()


def unit_normals(p, f):
    n = np.zeros_like(p)
    e = np.cross(p[f[:, 2]] - p[f[:, 0]], p[f[:, 3]] - p[f[:, 1]])
    for j in range(4):
        np.add.at(n, f[:, j], e)
    return unit(n)


def manifold(p, f):
    pairs = np.stack((f, np.roll(f, -1, axis=1)), axis=-1).reshape(-1, 2)
    a = np.sort(pairs, axis=1).astype("int64")
    h, count = np.unique(a[:, 0] * len(p) + a[:, 1], return_counts=True)
    return len(p) - len(h) + len(f), int((count != 2).sum())
