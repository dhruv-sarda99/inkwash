"""Layer the pelt, from fine underfur to long, tipped guard hairs.

Groom directions follow the living form in 3D. Each fibre has an attachment on
one skin quad and its own variation in root colour, profile, lift and bend.
"""

import sys
import time
from math import pi

import numpy as np
from scipy.spatial import cKDTree

from coat import ear_uv, features, noise, pigment, regional, tint
from frame import (
    CACHE,
    F,
    S,
    V,
    Z,
    bell,
    cast,
    dot,
    ear_width,
    headR,
    lip,
    mix,
    norm,
    pinna,
    sat,
    unit,
    xyz,
)


def density(p):
    x, y, z = p.T
    q = F(p)
    a, j, h = q.T
    j = abs(j)
    front = S(0.7, 10.7, a) * S(-13.0, -6.0, h)
    brow = S(9.0, 15.9, a) * S(-11.0, -5.0, h)
    face = S(2.0, 10.0, h) * S(2.0, 5.0, j) * S(35.0, 52.0, x)
    tail_mask = S(-41.0, -55.0, x) * S(16.0, 25.0, z)
    return 38.0 + S(34.0, 8.0, z) * 62.0 + front * 71.0 + brow * 225.0 + face * 40.0 + 40.0 * tail_mask


def flow(p, n):
    x, y, z = p.T
    s = np.where(y > 0, 1.0, -1.0).astype("f")
    nx, ny, nz = n.T
    q, head, legs, taily, rump, flank = regional(p)
    h, a, b = q.T
    a = abs(a)
    t, u, v = features(q)
    # Primary flows along the back and down from the brisket.
    neck = S(19.0, 45.0, x) * S(34.0, 59.0, z)
    upper = S(48.0, 80.0, z)
    belly = S(54.0, 39.0, z) * S(31.0, 46.0, z)
    L = 4.95 + 1.7 * upper + 1.4 * bell((x - 25.0) / 20.1) * upper + 1.55 * belly
    flow = xyz(
        -0.87 + 0.44 * S(61.0, 44.0, z), s * 0.183, -0.28 - 0.41 * flank - 0.53 * belly - 0.26 * neck
    )
    flow = tint(flow, xyz(0.26, s * 0.18, -1.0), S(28.0, 34.0, x) * S(76.0, 60.0, z))
    # Pinch at the shoulder, hock feathering and rotating flank streams.
    towards_paw = xyz(-0.155 - 0.27 * rump, s * 0.017, -1.0)
    saddle = bell((x - 15.0 - 0.21 * (63.0 - z)) / 5.7) * S(28.0, 55.0, z)
    flow[:, 0] += 0.55 * saddle
    greave = S(51.5, 27.0, z)
    flow = tint(flow, towards_paw, greave)
    back = S(-19.0, -37.0, x) * S(56.0, 39.0, z)
    trousers = back * S(-24.0, -39.0, x) * S(19.0, 39.0, z)
    flow = tint(flow, xyz(-0.54, s * 0.081, -1.0), trousers)
    L = mix(L, 1.5 + back * 0.61, greave)
    L += trousers * 2.32
    L += 2.37 * S(51.0, 39.0, z) * S(14.0, 31.0, z) * S(-0.1, -0.93, nx)
    L = mix(L, 0.69, S(13.0, 5.0, z))
    flow = tint(flow, xyz(0.64, s * 0.09, -0.48), S(8.0, 3.0, z))
    flow = tint(flow, xyz(-0.43 - 0.42 * S(43.0, 18.0, z), -0.22, -1.0), taily)
    L = mix(L, 8.07 + 2.65 * bell((z - 41.0) / 16.3), taily)
    lift = 0.51 + 0.13 * neck - 0.11 * legs + 0.27 * taily
    # Local directions of the under-chin fan, the cheek whorl and the cranium.
    pad = abs(lip(h) - b)
    onFace = S(-4.0, 4.0, h) * S(-15.8, -6.27, b)
    facial = xyz(-0.91, 0.114 * s, -0.095 - 0.31 * S(1.0, 8.0, a))
    outside = S(3.0, 8.0, a)
    facial[:, 1] += s * (0.24 * S(0.0, 6.0, a) + 0.27 * bell((h - 13.28) / 4.5))
    facial[:, 2] -= 0.59 * outside
    facial[:, 2] += 1.02 * S(1.6, 6.0, b)
    cheek = S(4.35, 8.87, a) * S(3.0, 9.0, h) * S(18.6, 11.8, h) * S(7.9, 2.0, b)
    cheek2 = S(1.93, 8.87, a) * S(2.0, 8.0, h) * S(18.0, 10.8, h) * S(6.01, 2.39, b) * S(-9.0, -3.0, b)
    feather = (
        bell((a - 8.66) / 2.24)
        * S(4.25, 9.0, h)
        * S(17.6, 12.22, h)
        * S(-9.2, -4.0, b)
        * S(8.52, 2.0, b)
    )
    facial = tint(facial, xyz(-0.623, 0.756 * s, -0.16 - 0.42 * S(1.0, -5.0, b)), cheek)
    facial = tint(facial, xyz(-0.173, s * 0.32, -0.96), S(-2.8, -7.0, b) * S(17.0, 8.0, h))
    nose_h = S(14.5, 19.3, h)
    facial = tint(facial, xyz(-1.0, s * 0.192, 0.34), nose_h * S(-1.27, 0.74, b))
    facial = tint(facial, xyz(-0.79, s * 0.071, -0.64), nose_h * S(1.1, -1.37, b))
    # Hair grows radially away from the lids and sweeps toward the temple.
    er = np.sqrt((u / 1.485) ** 2 + ((v - 0.207 * u) / 0.941) ** 2)
    eyeMask = S(3.48, 1.16, er) * S(4.0, 0.31, abs(t - 1.3))
    outward = xyz(-u * 0.51, 0.84 * s * u, v - 0.063 * u)
    facial = tint(facial, unit(outward) + V(-0.46, 0, 0.081), eyeMask * 0.82)
    crown = S(13.64, 7.26, h) * S(3.6, 8.11, b)
    FL = 4.52 - 2.21 * S(3.2, 10.0, h) + 0.26 * crown
    FL = mix(FL, 0.792, S(7.56, 15.2, h))
    FL = mix(FL, 0.391, S(17.31, 25.7, h))
    FL = mix(FL, 5.4 - 1.41 * S(8.0, 14.0, h) + 1.82 * S(2.9, -2.3, b), np.maximum(feather, cheek2))
    FL *= 1.0 - 0.62 * eyeMask
    FL *= 1.0 - 0.43 * S(15.0, 23.0, h) * S(1.32, 0.21, pad)
    FL = FL * (1.0 - 0.33 * crown)
    L = mix(L, FL, onFace)
    L = L * (1.0 - 0.336 * S(29.0, 43.0, x) * S(66.0, 79.0, z) * S(6.0, 1.64, h))
    L *= 1.0 - 0.085 * legs
    L *= 1.0 - 0.195 * S(36.0, 58.0, x) * S(0.799, 0.094, nz) * S(1.0, -6.0, b)
    L += 0.84 * cheek2
    L *= 1.0 - 0.131 * S(45.0, 39.0, z) * S(20.0, 35.0, z) * S(11.0, 20.0, x)
    L += 1.43 * bell((x - 36.0) / 8.37) * S(3.0, 9.0, a) * S(39.0, 51.0, z) * S(74.0, 61.0, z)
    L += 0.383 * nose_h * S(1.0, -1.41, b) * S(20.0, 26.0, h) * S(-7.31, -4.29, b)
    L *= 1.0 - 0.17 * S(47.0, 66.0, z) * S(33.0, 49.0, x) * S(2.0, -1.0, h)
    lift = mix(lift, 0.29 + 0.48 * cheek + 0.18 * feather + 0.137 * S(7.0, 1.0, h), onFace)
    # Brown guard hairs around the rim and silver furnishings inside each ear.
    d, r, l = ear_uv(q)
    et = sat(l / 10.67)
    eratio = (r - pinna(et)[1]) / (0.083 + ear_width(et))
    ear = S(5.91, 8.83, b) * S(1.92, 4.39, a) * S(12.0, 8.6, h)
    I = S(-0.98, 0.12, d) * S(0.94, 0.46, abs(eratio)) * S(0.93, 0.61, et)
    feathers = S(-0.59, -0.87, eratio) * S(0.907, 0.54, et) * S(-1.0, 0.48, d)
    direction = unit(xyz(-0.32 + I * 1.1, s * (0.25 + 0.41 * feathers), 1.0 - I * 0.334))
    facial = tint(facial, direction, ear)
    L = mix(L, 1.33 - 0.73 * et + 0.88 * I + feathers * 2.31, ear)
    lift = mix(lift, 0.35 + 0.31 * I, ear)
    local = np.maximum(ear, onFace)
    flow = tint(flow, facial @ headR.T, local)
    alpha = np.ones_like(L)
    alpha *= S(0.877, 1.37, er) + S(1.58, 2.08, abs(t - 1.0)) * S(1.37, 0.877, er)
    alpha *= 1.0 - S(25.68, 27.27, h) * S(-3.16, -1.6, b)
    alpha *= 1.0 - S(12.37, 16.4, h) * S(0.591, 0.144, pad)
    alpha *= S(0.087, 0.92, z)
    alpha *= 1.0 - S(10.8, 14.0, h) * S(1.48, 0.24, pad) * S(1.96, 1.06, a)
    alpha *= 1.0 - S(26.43, 28.16, h) * S(0.935, 0.073, a) * S(-7.59, -4.12, b)
    # Bend at the white throat and let feathers trail just a little.
    flow = unit(flow + xyz(-0.13, 0.062 * s, 0.0))
    d = unit(flow - n * dot(n, flow)[:, None])
    return d, lift, L, alpha


def sample_roots(raw, scale=1.0, seed=4313, bust=False):
    p = raw["p"]
    f = raw["f"]
    n = raw["n"]
    v0, v1, v2, v3 = p[f].transpose(1, 0, 2)
    weight = 0.5 * norm(np.cross(v2 - v0, v3 - v1)) * density(v0) * scale
    if bust:
        weight *= S(23.0, 37.0, v0[:, 0]) * S(42.0, 52.0, v0[:, 2])
    rng = np.random.default_rng(seed)
    ids = np.repeat(np.arange(len(f)), np.floor(weight + rng.random(len(weight))).astype("i"))
    rng.shuffle(ids)
    u, v = rng.uniform(0.003, 0.997, (2, len(ids))).astype("f")
    # Root barycentrics use the same diagonal as Blender's quad interpolation.
    a = np.minimum(u, v)
    b = np.maximum(u, v)
    corner = f[ids]
    wgt = np.stack([1.0 - b, u - a, a, v - a], axis=-1)

    def transfer(values):
        return cast((values[corner] * wgt[:, :, None]).sum(axis=1))

    roots = transfer(p)
    N = unit(transfer(n))
    # Each surface patch has an independent island in a non-overlapping UV atlas.
    uv = np.stack((ids % 1000 + 0.08 + 0.84 * u, ids // 1000 + 0.08 + 0.84 * v), axis=1) * 0.001
    return roots, N, cast(uv), ids.astype("i")


def groom(roots, N, uv, ids, rng, scale, part):
    rand = lambda n: rng.standard_normal(n, dtype="f")
    p = roots
    n = N
    d, lift, L, alpha = flow(p, n)
    valid = (rng.random(len(p)) < alpha) & (norm(n) > 0.99)
    p, n, d, lift, L, uv, ids = [x[valid] for x in (p, n, d, lift, L, uv, ids)]
    total = len(p)
    g = min(total, max(int(total * 0.044 * scale**-0.72), 42))
    # The guide sample is uniform in screen-independent physical area.
    tr = cKDTree(p[:g])
    r, jj = tr.query(p, k=1)
    diff = p[jj] - p
    local = S(0.68 * L, 0.08 * L, r) * S(0.39, 0.78, dot(n, n[jj]))
    local = cast(local)
    groove = rand(g)[jj]
    swirl = np.cross(n, d)
    swirl_noise = noise(p, (1.61, 0.72, 0.92)) * S(0.32, 4.28, L)
    d = unit(d + swirl * (0.146 * swirl_noise + groove * 0.111 + rand(total) * 0.105)[:, None])
    d = unit(tint(d, d[jj], local * 0.48))
    # Three complementary levels. The densest layer ends below the lighter tips.
    variate = rng.random(total, dtype="f")
    down = variate < 0.36
    long = variate > 0.89
    gmod = rand(g)[jj]
    length = L * np.clip(
        1.0 + 0.149 * rand(total) + 0.148 * gmod + 0.116 * noise(p, (2.6, 1.3, 1.87)), 0.54, 1.62
    )
    length = length * (1.0 - 0.391 * down + 0.19 * long)
    length = np.minimum(length, np.maximum(0.27, p[:, 2] - 0.04))
    lift = np.clip(lift + rand(total) * 0.136 + rand(g)[jj] * 0.179 + 0.134 * down, 0.068, 1.46)
    guide_bias = np.clip(0.66 * local + 0.085, 0.0, 0.89)
    direction = unit(d + lift[:, None] * n)
    temporal = noise(p, (0.373, 0.281, 0.396))
    flowLocks = noise(p, (0.99, 0.357, 0.734), 12.47)
    ripple = noise(p, (1.69, 1.21, 0.996), 9.224)
    # Longer hairs share a curved spine, then separate toward the tip.
    grouping = S(0.87, 3.66, L)
    direction = unit(direction + swirl * (ripple * 0.208 * grouping)[:, None])
    curl = (
        swirl * (rand(total) * 0.074 + groove * 0.132 + flowLocks * 0.23)[:, None]
        - Z * (0.226 * S(0.74, 4.66, L))[:, None]
    )
    bend = -0.29 * lift[:, None] * n + curl
    attract = (diff - dot(diff, direction)[:, None] * direction) * guide_bias[:, None]
    base = p - 0.004 * n
    phase = rng.uniform(0, pi * 2, total).astype("f")
    strand = []
    for t in [0.0, 0.215, 0.494, 0.77, 1.0]:
        wav = (np.sin(phase + t * 7.63) - np.sin(phase)) * (0.008 + 0.024 * down)
        point = (
            base
            + (length * t)[:, None] * (direction + (t - 0.34) * bend + swirl * wav[:, None])
            + attract * t**1.26
        )
        point[:, 2] = np.maximum(0.007, point[:, 2])
        strand.append(point)
    # Guard hairs are thinner than the apparent edge of an ink stroke.
    width = (0.0078 + 0.0042 * S(0.72, 4.0, L)) * (0.86 + 0.25 * rng.random(total)) * (scale ** (-0.36))
    width *= np.where(down, 0.824, np.where(long, 0.82, 1.01))
    root_ink = pigment(p, n)
    color = root_ink.copy()
    tinting = 0.767 + 0.36 * rand(g)[jj] + 0.46 * rand(total)
    random = rng.random(total)
    tinting += 0.92 * S(0.82, 1.0, random)
    tinting *= np.where(down, 1.073, 1.0)
    color = np.clip(color * (np.clip(tinting, 0.073, 2.45))[:, None], 0.003, 1.0)
    saturation = S(0.026, 0.16, color.mean(1))
    # Flecks of silver and deep graphite in the saddle. Dark fur grows light
    # among underhairs, light fur is broken by a few dark-tipped strands.
    color = tint(
        color,
        V(0.716, 0.681, 0.632),
        S(0.867, 0.984, random) * (0.23 + 0.61 * long) * (1.0 - 0.4 * saturation),
    )
    color = tint(
        color,
        V(0.008, 0.006, 0.005),
        S(0.105, 0.04, random) * (0.72 + 0.28 * long) * (1.0 - 0.821 * saturation),
    )
    # Mottling across locks, with individual silver hairs.
    darkmask = S(0.54, 0.091, root_ink.mean(1))
    groups = noise(p, (0.484, 0.41, 0.411), 10.37)
    val = np.clip(0.79 + 0.43 * groups + 0.44 * rand(g)[jj] + 0.35 * rand(total), 0.041, 1.94)
    color *= mix(1.0, val, 0.94 * darkmask)[:, None]
    # Dark and silver lock variation survives grazing light and distance.
    Linner = F(p)
    a = np.abs(Linner[:, 1])
    dark = bell((a - 6.369) / 2.876) * S(-1.33, 2.0, Linner[:, 2]) * S(16.0, 9.0, Linner[:, 0])
    body = S(0.0, -5.0, Linner[:, 0]) * S(30.0, 64.0, p[:, 2])
    silver = bell((a - 7.55) * 0.4) * bell((Linner[:, 2] + 3.0) * 0.479) * S(17.0, 9.0, Linner[:, 0])
    color *= np.clip(
        1.0
        + (temporal * 0.47 + flowLocks * 0.43) * (0.68 + 0.44 * darkmask)
        - 0.29 * dark
        - 0.158 * body,
        0.05,
        2.0,
    )[:, None]
    puff = S(13.0, 19.0, Linner[:, 0]) * S(-3.0, -5.9, Linner[:, 2])
    color = tint(color, V(0.493, 0.444, 0.396), S(0.683, 0.915, random) * puff * 0.83)
    color = tint(
        color,
        V(0.007, 0.005, 0.004),
        S(0.15, 0.035, random) * S(0.31, 0.74, dark + 0.86 * body + 0.36 * silver),
    )
    color = tint(
        color, V(0.623, 0.587, 0.539), S(0.904, 0.952, random) * S(36.0, 67.0, p[:, 2]) * 0.916
    )
    color = tint(
        color,
        V(0.044, 0.031, 0.019),
        S(0.805, 0.76, random)
        * S(-0.2, 0.69, flowLocks)
        * bell((Linner[:, 2] - 3.0) / 6.21)
        * S(16.0, 11.8, Linner[:, 0])
        * 0.73,
    )
    xx, yy, zz = p.T
    hall = F(p)
    crown = S(3.41, 8.3, hall[:, 2]) * S(8.0, 4.0, a) * S(-12.0, -4.0, hall[:, 0])
    color *= np.clip(1.0 + ripple * 0.438 * S(21.0, 52.0, zz) + 0.286 * groove * 0.68, 0.12, 1.812)[
        :, None
    ]
    color *= np.maximum(0.34, 1.0 - 0.51 * crown)[:, None]
    # Broken markings on the chest and flanks.
    waterfall = S(45.0, 57.0, zz) * S(-26.0, -16.0, hall[:, 2]) * S(5.0, -8.0, hall[:, 0])
    darkscarf = (
        bell((hall[:, 0] + 4.99 * noise(p, 3.0) + 7.2 + hall[:, 2] * 0.176) / 4.7)
        * S(3.88, 11.0, a)
        * S(-26.0, -11.0, hall[:, 2])
    )
    color = tint(color, V(0.018, 0.014, 0.011), darkscarf * 0.86)
    color = tint(color, V(0.086, 0.071, 0.058), S(0.27, 0.84, flowLocks) * waterfall * 0.47)
    color = tint(
        color,
        V(0.012, 0.009, 0.007),
        S(-57.0, -67.6, xx + 1.65 * ripple) * S(29.0, 40.0, zz + 18.0) * 0.976,
    )
    # Pale, broken guard hairs along the shoulders and the upper back.
    shoulders = S(46.0, 68.0, zz) * S(41.0, 25.0, xx) * S(-52.0, -39.0, xx)
    frosting = S(0.748, 0.911, random) * S(-1.1, 0.42, ripple) * (0.37 + 0.41 * long) * shoulders
    color = tint(color, V(0.615, 0.58, 0.544), frosting)
    color = tint(
        color,
        V(0.006, 0.005, 0.004),
        S(0.29, 0.056, random) * S(-0.78, 0.31, temporal) * shoulders * 0.864,
    )
    color = np.clip(color, 0.001, 1.0)
    result = dict(p=cast(np.stack(strand, 1)), w=cast(width), tint=cast(color), uv=uv, ids=ids)
    for v in result.values():
        assert np.isfinite(v).all()
    print("Groom", part, "hairs", len(p), "colour", np.round(color.mean(0), 3), flush=True)
    return result


def make(scale=0.25, bust=False):
    start = time.perf_counter()
    raw = np.load(CACHE / "body.npz")
    roots, N, uv, ids = sample_roots(raw, scale, bust=bust)
    print("Surface samples", len(roots), flush=True)
    rng = np.random.default_rng(39954)
    isHead = (roots[:, 0] > 47.0) & (roots[:, 2] > 55.0)
    for part, mask in [("mask", isHead), ("mantle", ~isHead)]:
        if not mask.any():
            continue
        data = groom(roots[mask], N[mask], uv[mask], ids[mask], rng, scale, part)
        np.savez(CACHE / ("coat-" + part + ".npz"), **data)
        print(part, len(data["w"]), round(time.perf_counter() - start, 1), flush=True)


if __name__ == "__main__":
    make(float(sys.argv[1]) if len(sys.argv) > 1 else 0.25, "bust" in sys.argv)
