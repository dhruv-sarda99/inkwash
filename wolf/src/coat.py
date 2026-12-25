"""Coat markings live in rest space. Pigment and hair direction are independent of view."""

import numpy as np
from scipy.ndimage import map_coordinates

from frame import CACHE, F, S, V, bell, cast, ear_width, earframe, eye, eyeAxes, lip, mix, pinna, sat

rng = np.random.default_rng(7044)
tile = rng.normal(size=(49, 37, 44)).astype("f")


def noise(p, sz=1, offset=0):
    xyzs = p / np.asarray(sz, "f") + offset
    return map_coordinates(tile, xyzs.T, order=1, prefilter=False, mode="grid-wrap")


def strata(p):
    return (
        noise(p, (3.1, 2.64, 2.99)) * 0.55
        + noise(p, (1.57, 1.24, 1.067), 17.0) * 0.32
        + noise(p, (0.49, 0.32, 0.33), 3.52) * 0.13
    )


def col(r, g, b):
    return V(r, g, b) / 255.0


dark = col(41, 38, 34)
slate = col(88, 88, 88)
pepper = col(126, 123, 114)
gray = col(151, 150, 145)
silver = col(184, 181, 171)
biscuit = col(197, 166, 124)
fawn = col(187, 155, 114)
ivory = col(238, 232, 216)
milk = col(254, 250, 239)
sand = col(227, 204, 173)
bark = col(65, 59, 51)
honey = col(161, 124, 83)


def tint(rgb, other, alpha):
    return mix(rgb, other, sat(alpha)[..., None])


def ear_uv(p):
    x, y, z = p.T
    t = p.copy()
    t[:, 1] = abs(y)
    o, n, v, u = earframe(1)
    d = t - o
    return d @ n, d @ v, d @ u


def features(p):
    q = p.copy()
    q[:, 1] = np.abs(q[:, 1])
    n, b, u = eyeAxes(1)
    d = q - eye
    return d @ n, d @ b, d @ u


def regional(p):
    x, y, z = p.T
    q = F(p)
    h, a, b = q.T
    a = abs(a)
    head = S(-1.0, 7.0, h) * S(-13.3, -6.5, b)
    legs = 1.0 - S(28.0, 49.0, z)
    taily = S(-44.0, -54.0, x) * S(14.0, 25.0, z)
    rump = S(-9.0, -31.0, x) * S(35.0, 58.0, z)
    flank = S(1.0, 11.0, abs(y))
    return q, head, legs, taily, rump, flank


def pigment(p, n=None):
    x, y, z = p.T
    y = abs(y)
    q, head, legs, taily, rump, flank = regional(p)
    h, a, b = q.T
    a = abs(a)
    j = strata(p)
    patch = noise(p, (8.0, 3.6, 5.1), 4.8)
    ridge = z + 1.85 * j + 2.09 * patch
    # Dark dorsal saddle, tawny hips, interrupted bar across the shoulder.
    base = tint(silver, sand, S(62, 39, ridge))
    base = tint(base, fawn, S(73, 57, ridge) * S(38, 56, ridge) * S(-9, -27, x))
    base = tint(base, ivory, S(41.0, 7.0, z + 5.11 * patch))
    trunk = S(29, 58, z)
    mask = S(53, 68, ridge + 2.0 * np.sin(0.115 * x) + 2.74 * rump)
    base = tint(base, pepper, mask)
    cape = S(57.0, 72.0, ridge - 1.5 * np.sin(0.276 * x))
    base = tint(base, slate, cape)
    base = tint(base, dark, S(66.0, 77.0, ridge) * 0.74 + 0.24 * mask * j)
    base = tint(base, slate, bell((x - 17.2 - 0.38 * (65.0 - z) + 2 * j) / 5.12) * flank * trunk)
    base = tint(
        base,
        ivory,
        bell((x - 10.01 - 0.444 * (64.0 - z) + 1.86 * j) / 4.02) * S(56.0, 73.0, ridge) * 0.596,
    )
    base = tint(
        base,
        ivory,
        S(32.0, 10.0, x)
        * S(5.0, -3.0, z - 46.0 - rump * 6.0 + 1.32 * j)
        * S(24.0, 39.0, z)
        * S(-33.0, -14.0, x),
    )
    base = tint(base, biscuit, legs * (0.18 + 0.53 * rump + 0.19 * patch))
    base = tint(base, sand, S(33.0, 7, z) * (0.38 + 0.24 * patch))
    base = tint(
        base, dark, S(7.0, 1.0, z) * S(0.1, 0.81, -n[:, 2]) if n is not None else S(3.0, 0.4, z)
    )
    # Ring of dark silver between the outer throat ruff and lighter chest.
    collar = h - 0.14 * b + 0.891 * j + 0.71 * patch + 0.235 * (a - 6.1)
    base = tint(base, bark, bell((collar + 5.91) / 4.34) * S(1.0, 9.0, a) * S(-25.0, -7.0, b))
    base = tint(base, gray, bell((collar + 0.8) / 4.54) * S(-24.0, -8.0, b))
    base = tint(
        base,
        ivory,
        S(0.0, 10.0, x - 26.0 + (63.0 - z) * 0.51 - 2.17 * y + j * 3.1)
        * S(-1.0, -9.0, b)
        * S(32.0, 46.0, z),
    )
    base = tint(
        base,
        ivory,
        S(-3.0, 2.0, collar) * S(1.0, -7.0, b) * S(-21.0, -10.0, b) * S(-1.0, 5.0, a) * 0.83,
    )
    # Dark guard hairs on the tail and a charcoal tip.
    tailcolor = tint(fawn, pepper, S(-5.0, 2.0, (x + 58.0) + j * 1.86 + z * 0.136))
    tailcolor = tint(
        tailcolor, dark, S(-62.0, -70.0, x + 1.4 * j) + 0.53 * S(54.0, 62.0, z + patch * 3.0)
    )
    base = tint(base, tailcolor, taily)
    # Crown and face. Draw the darker line on the kink between the white
    # ruff and the silver mask. Carry its point forward onto the bridge.
    t, u, v = features(q)
    rad = np.sqrt(((u + 0.02) / 1.64) ** 2 + ((v - 0.194 * u) / 1.03) ** 2)
    zz = b + 0.242 * j + 0.173 * patch
    face = tint(gray, slate, S(6.0, 9.0, zz) * 0.8)
    face = tint(face, dark, 0.47 * bell((a - 0.71) / 1.62) * S(-0.1, 3.22, b) * S(4.9, 12.0, h))
    face = tint(face, pepper, 0.8 * bell((a - 4.1) / 1.94) * S(4.0, 7.0, b))
    face = tint(face, biscuit, 0.69 * bell((a - 3.6) / 1.29) * S(2.0, 6.0, b))
    face = tint(face, slate, S(5.1, 8.8, a) * 0.75 * S(-4.0, 1.0, zz))
    face = tint(
        face, bark, bell((a - 7.9 + 0.31 * b) / 1.64) * S(-2.0, 0.14, b) * S(6.32, 4.8, b) * 0.48
    )
    muzzle = S(13.7, 20.73, h + 0.71 * j)
    cheekline = zz - 0.64 - 0.056 * (h - 10.0) + 0.48 * (a - 5.6) - 0.94 * bell((a - 4.71) / 1.94)
    cheek = S(1.27, -0.74, cheekline) * S(2.0, 7.93, h + 0.48 * j)
    face = tint(face, ivory, cheek)
    face = tint(face, milk, 0.8 * cheek * S(4.34, 7.2, a))
    face = tint(face, biscuit, bell((h - 19.81) / 4.67) * S(-1.87, 1.64, zz) * S(4.55, 2.1, a))
    face = tint(face, sand, muzzle * S(0.65, -1.59, zz))
    face = tint(face, milk, muzzle * S(0.31, -1.77, zz) * S(0.84, 3.32, a))
    face = tint(
        face, fawn, bell((h - 15.83) / 2.48) * bell((b - 2.81) / 1.12) * S(4.19, 2.21, a) * 0.72
    )
    face = tint(face, ivory, S(-5.83, -7.016, b) * S(4.91, 18.23, h))
    # Amber brow, outer line, tear trail, and natural dark eyelid.
    face = tint(
        face,
        honey,
        bell((u + 0.59) / 2.11) * bell((v - 1.09 - 0.25 * u) / 1.02) * S(1.97, 5.9, a) * 0.9,
    )
    face = tint(
        face, bark, bell((u + 1.43 + 0.17 * v) / 0.46) * S(0.59, -0.69, v) * S(-2.43, -1.34, v) * 0.872
    )
    face = tint(face, dark, S(0.45, 1.06, u) * S(3.88, 1.62, u) * bell((v - 0.51 - 0.064 * u) / 0.36))
    face = tint(face, col(39, 34, 30), S(1.48, 1.0, rad))
    face = tint(face, col(24, 19, 18), S(1.09, 0.795, rad))
    face = tint(face, pepper, bell((b + 0.55) / 1.5) * S(23.0, 27.69, h))
    face = tint(face, dark, S(25.8, 28.0, h) * S(-3.71, -0.99, b))
    face = tint(face, slate, S(26.0, 28.32, h) * S(1.97, 0.53, a))
    face = tint(face, col(34, 28, 23), S(1.06, 0.173, abs(lip(h) - b)) * S(11.3, 16.0, h))
    face = tint(face, col(87, 84, 80), bell((h - 26.77) / 1.63) * bell((b + 5.94) / 1.16))
    # Ears have a dark edge, a buff underfur band and a deep concha.
    depth, jj, ll = ear_uv(q)
    te = sat(ll / 10.67)
    aa = np.abs(jj - pinna(te)[1]) / (0.15 + ear_width(te))
    ear = S(4.8, 9.2, b) * S(2.1, 5.0, a) * S(12.0, 7.9, h)
    e = tint(honey, dark, S(0.53, 0.99, aa) + S(0.54, 0.93, te))
    e = tint(e, biscuit, S(0.6, 0.1, ll * 0.131) * 0.34)
    e = tint(e, bark, S(0.77, 0.44, aa) * S(0.97, 0.41, te) * 0.95)
    e = tint(e, slate, S(-0.77, -2.49, depth) * 0.49)
    e = tint(e, dark, S(0.8, 0.43, aa) * S(0.72, 0.34, te) * 0.58)
    face = tint(face, e, ear)
    # Dark hackles frame a pale throat. Cool grey temples and a grizzled bridge.
    crown = S(-0.9, 6.7, b + 0.7 * j) * S(20.5, 12.45, h)
    trim = S(4.67, 7.29, a) * S(-0.26, 2.11, b + 0.49 * j) * S(18.91, 10.79, h)
    face = tint(
        face,
        col(42, 40, 40),
        sat(0.73 * crown + 0.47 * trim + 0.14 * j * S(3.0, 7.0, a)) * S(12.0, 7.0, b),
    )
    face = tint(face, col(84, 78, 71), S(0.38, 4.71, b - 0.5 * a + 0.4 * j) * S(19.0, 15.78, h) * 0.69)
    face = tint(
        face, ivory, S(0.91, -0.32, b - 0.15 * a + 0.37 * j) * S(3.13, 4.76, a) * S(5.0, 10.0, h) * 0.82
    )
    face = tint(face, bark, S(1.39, 1.0, rad) * 0.56)
    face = tint(face, col(23, 18, 16), S(1.06, 0.67, rad))
    # Two layers on the mask, a charcoal stripe from the outer canthus
    # and a warm crescent in the short fur immediately beneath.
    track = bell((v - 0.241 * u - 0.092) / 0.337) * S(0.83, 1.44, u) * S(3.83, 1.99, u)
    face = tint(face, col(27, 24, 21), track)
    tear = bell((u + 1.49 - 0.22 * v) / 0.298) * S(-2.66, -1.4, v) * S(-0.21, -0.72, v)
    amber = bell((v + 0.998 - 0.173 * u) / 0.69) * S(-2.23, -0.83, u) * S(2.54, 0.69, u)
    face = tint(face, biscuit, amber * 0.61)
    face = tint(face, col(52, 37, 28), tear * 0.72)
    glow = bell((u - 0.084) / 1.667) * bell((v - 1.44 - 0.09 * u) / 0.499)
    face = tint(face, fawn, glow * 0.711 * S(1.6, 3.0, a))
    face = tint(face, col(40, 39, 35), 0.34 * S(6.0, 8.0, b) * S(9.0, 6.0, a))
    chin = S(1.42, 0.44, abs(b - lip(h)))
    face = tint(face, col(84, 70, 61), S(20.0, 26.4, h) * chin * 0.73)
    collar_mask = S(58.0, 72.0, z + patch * 2.7) * S(7.1, -1.7, h)
    base = tint(base, col(23, 22, 21), collar_mask * 0.873)
    base = tint(base, col(43, 38, 36), S(50.0, 68.0, ridge - 0.16 * x) * S(39.0, 28.0, x) * 0.66)
    base = tint(
        base,
        col(52, 45, 41),
        S(-44.0, -55.0, x)
        * S(2.21, -1.13, y - 5.0 + patch)
        * S(64.0, 25.1, z)
        * S(12.0, 27.0, z)
        * 0.64,
    )
    front_tie = bell((h + 0.31 * b + 0.84 * j + 8.59) / 4.98) * S(-29.0, -14.0, b) * S(1.92, 8.0, a)
    base = tint(base, col(47, 41, 39), front_tie * 0.956)
    base = tint(base, ivory, S(-0.6, -5.01, b) * S(-7.7, -3.1, h) * 0.68)
    # Break the dark saddle into buff bars against the pale flank and neck.
    seam = (
        bell((ridge - 61.13 - 0.118 * x - 0.63 * np.sin(x * 0.44)) / 6.53)
        * S(7.0, 11.0, y)
        * S(39.0, 21.0, x)
    )
    base = tint(base, col(178, 151, 124), seam * (0.38 + 0.18 * j))
    gorget = S(27.0, 42.0, x) * S(3.0, -6.0, b) * S(-29.0, -16.0, b) * S(13.0, 6.0, a + 0.45 * j)
    base = tint(base, ivory, gorget * 0.63)
    base = tint(base, milk, S(35.0, 13.0, z + patch * 3.35) * S(2.0, 7.0, z) * 0.32)
    forehead = bell((h - 13.4) / 5.87) * S(1.83, 4.52, b) * S(4.36, 1.81, a)
    face = tint(face, col(157, 139, 118), 0.27 * forehead)
    face = tint(face, biscuit, ear * 0.26 * S(0.47, 0.88, te) * S(0.96, 0.62, aa))
    base = tint(base, face, np.maximum(ear, head))
    add = (
        1.0 + j * (0.327 + 0.119 * head) + patch * 0.124 + noise(p, (0.332, 0.173, 0.176), 7.71) * 0.046
    )
    return cast((np.clip(base * add[:, None], 0.019, 1.0)) ** 2.22)


if __name__ == "__main__":
    raw = np.load(CACHE / "body.npz")
    c = pigment(raw["p"], raw["n"])
    np.save(CACHE / "pelt.npy", c)
