"""Painted anatomical fades on the connected skin, relaxed over the quad graph."""

import numpy as np
from scipy.spatial import cKDTree

from frame import CACHE, F, S, earframe, lip, pawdef, sat, side, tail
from skeleton import skeleton
from surface import adj


def weights(p, f):
    bones = skeleton()
    labels = list(bones)
    W = np.zeros((len(p), len(bones)), "f")
    x, y, z = p.T
    W[:, 0] = 1.0

    def fade(name, alpha):
        a = sat(alpha)
        W[:] *= 1.0 - a[:, None]
        W[:, labels.index(name)] += a

    # The deep chest carries shoulders. The breastbone and shoulder blades
    # move separately. Soft belly weights spread through the lumbar region.
    fade("Lumbar", S(-31.0, -3.0, x))
    fade("Chest", S(-9.3, 13.4, x))
    t = np.linspace(0.0, 1.0, 521)
    points = tail(t)
    dst, idx = cKDTree(points).query(p)
    val = sat((x + 42.0) / -7.0) * S(10.3, 3.66, dst)
    a = S(6.06, 3.74, dst) * S(-40.0, -44.63, x) * S(50.0, 59.0, z)
    alpha = np.maximum(val, a)
    take = np.flatnonzero(alpha > 0.00001)
    u = np.clip(t[idx[take]] * 13.0 - 0.5, 0, 11.99999)
    W[take] *= 1.0 - alpha[take, None]
    for i in range(13):
        W[take, labels.index("Tail.%02d" % (i + 1))] += alpha[take] * np.maximum(0.0, 1.0 - abs(u - i))
    for s in [-1, 1]:
        lat = s * y
        front = "Front" + side(s) + "."
        back = "Back" + side(s) + "."
        frontSide = S(0.0, 5.64, lat) * S(1.0, 16.0, x) * S(40.0, 32.0, x) * (1.0 - alpha)
        chestShare = frontSide * S(81.0, 50.0, z) * S(8.65, 14.21, lat)
        fade(front + "Socket", 0.42 * chestShare)
        fade(front + "Pivot", frontSide * S(76.0, 57.0, z) * S(4.21, 12.51, lat) * 0.92)
        lead = S(0.12, 1.98, lat) * S(1.0, 12.0, x)
        fore = lead * S(59.0 + 0.24 * (x - 19.0), 41.1, z) * (0.71 + 0.29 * S(1.35, 6.26, lat))
        fade(front + "Upper", fore)
        elbow = lead * S(46.0, 33.0, z + 0.23 * (x - 22.0))
        fade(front + "Lower", elbow)
        fade(front + "Hock", lead * S(16.5, 9.85, z - 0.08 * (x - 23.0)))
        fade(front + "Paw", lead * S(7.87, 4.76, z - 0.2 * np.maximum(-1.0, x - pawdef(True, s)[0])))
        rear = S(-7.0, -26.0, x) * S(0.1, 6.0, lat) * (1.0 - alpha)
        fade(back + "Socket", rear * S(77.0, 59.0, z) * 0.36)
        fade(back + "Pivot", rear * S(72.0, 52.0, z) * 0.62)
        fade(back + "Upper", rear * S(67.0, 46.0, z + 0.17 * (x + 31.0)))
        lead = S(0.12, 1.98, lat) * S(-4.1, -17.0, x) * (1.0 - alpha)
        fade(back + "Lower", lead * S(51.0, 37.0, z - 0.29 * (x + 25.2)))
        fade(back + "Hock", lead * S(27.5, 17.23, z + 0.26 * (x + 45.0)))
        fade(back + "Paw", lead * S(8.06, 4.68, z - 0.27 * np.maximum(-1.0, x - pawdef(False, s)[0])))
    # Head rotation carries the fur on the face as a unit. Free the throat at
    # the mandibular hinge. Never blend from the maxilla across the air gap.
    q = F(p)
    h, a, b = q.T
    fade("Neck", S(18.7, 39.8, x - 0.09 * (z - 61.0)) * S(40.0, 59.0, z))
    fade("Skull", S(-11.0, 5.0, h + 0.27 * np.minimum(0.0, b)) * S(52.0, 66.0, z))
    for s in [-1, 1]:
        fade(
            "Ruff" + side(s),
            0.38 * S(5.1, 10.0, a * s) * S(-1.0, 7.1, h) * S(15.0, 10.0, h) * S(4.2, -0.6, b),
        )
        base, d, out, up = earframe(s)
        qlocal = (q - base) @ up
        fade(
            "Ear" + side(s),
            S(1.8, 5.5, s * a) * S(2.75, -1.51, abs(h - 5.56) - 4.2) * S(-0.96, 3.7, qlocal),
        )
    lower = S(0.093, -0.44, b - lip(h))
    lower = np.where(h > 13.33, (b - lip(h) < -0.158).astype("f"), lower)
    fade("Jaw", lower * S(4.53, 14.05, h))
    A = adj(p, f)
    count = np.asarray(A.sum(axis=1)).clip(min=1)
    alpha = 0.59 * (1.0 - S(6.0, 13.2, h)) + 0.171 * S(6.0, 13.2, h)
    for j in range(9):
        for k in range(0, len(bones), 8):
            view = W[:, k : k + 8]
            view += alpha[:, None] * ((A @ view) / count - view)
    W[W < 0.0015] = 0.0
    W = W / W.sum(1, keepdims=True)
    assert np.isfinite(W).all() and np.abs(W.sum(1) - 1.0).max() < 1.0e-5
    return W, labels


if __name__ == "__main__":
    with np.load(CACHE / "body.npz") as data:
        p, f = data["p"], data["f"]
    W, labels = weights(p, f)
    print("Skin weights", W.shape, "worst sum", np.abs(W.sum(1) - 1.0).max(), flush=True)
    print("Vertex counts", [(l, int(np.sum(W[:, i] > 0.1))) for i, l in enumerate(labels)], flush=True)
    top = np.argpartition(-W, 5, axis=1)[:, :5]
    val = np.take_along_axis(W, top, axis=1)
    val = val / val.sum(axis=1, keepdims=True)
    np.savez(CACHE / "bind.npz", labels=labels, ids=top.astype("i"), w=val)
