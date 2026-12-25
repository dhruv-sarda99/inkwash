"""Centimetre rest specimen. The first 49 bone names follow the existing wolf.
Pose transfer must account for different bone lengths and bind matrices.
"""

import numpy as np

from frame import (
    HP,
    F,
    H,
    S,
    V,
    bell,
    cast,
    earframe,
    eye,
    headR,
    jawPivot,
    lateral,
    legs,
    lip,
    mix,
    root,
    side,
    tail,
    xyz,
)


def skeleton():
    bones = {}

    def add(key, parent, p, q, layer):
        bones[key] = (parent, cast(p), cast(q), layer)

    add("Pelvis", None, (-35.0, 0, 65.0), (-15.0, 0, 66.7), "Trunk")
    add("Lumbar", "Pelvis", (-15.0, 0, 66.7), (5.24, 0, 68.91), "Trunk")
    add("Chest", "Lumbar", (5.24, 0, 68.91), (26.635, 0, 66.56), "Trunk")
    add("Neck", "Chest", (26.635, 0, 66.56), root, "Trunk")
    add("Skull", "Neck", root, HP(20.6, 0, 0.0), "Face")
    add("Jaw", "Skull", H(jawPivot), HP(26.0, 0, -6.53), "Face")
    pp = tail(np.linspace(0, 1, 14))
    for i in range(13):
        add("Tail.%02d" % (i + 1), "Tail.%02d" % i if i else "Pelvis", pp[i], pp[i + 1], "Brush")
    for front in (False, True):
        for s in (-1, 1):
            label = ("Front" if front else "Back") + side(s)
            group = "Forelegs" if front else "Hindlegs"
            chain = legs(front, s)
            shoulder, knee, ankle, heel, toe = chain[-5:]
            main = "Chest" if front else "Pelvis"
            if front:
                origin = V(10.7, s * 4.28, 69.5)
                pivot = chain[0]
            else:
                origin = V(-27.0, 0, 66.5)
                pivot = V(-32.0, s * 3.71, 67.49)
            for key, p, q in zip(
                ["Socket", "Pivot", "Upper", "Lower", "Hock", "Paw"],
                [origin, pivot, shoulder, knee, ankle, heel],
                [pivot, shoulder, knee, ankle, heel, toe],
            ):
                add(label + "." + key, main, p, q, group)
                main = label + "." + key
    for s in (1, -1):
        z = side(s)
        ori, n, out, up = earframe(s)
        add("Ear" + z, "Skull", H(ori), H(ori + up * 8.68), "Face")
        add("Ruff" + z, "Skull", HP(9.0, 6.5 * s, -0.257), HP(5.3, 10.2 * s, -2.7), "Face")
        e = eye * lateral(s)
        add("Gaze" + z, "Skull", H(e), H(e + V(2.67, 0.23 * s, 0.22)), "Face")
    return bones


def owner(label):
    if label.startswith(("Iris", "Cornea", "Sclera")):
        return "Gaze" + label[-2:]
    if label.startswith("Lower") or label == "Tongue":
        return "Jaw"
    if label.startswith(("Dewclaw", "Carpal pad")):
        return "Front" + label[-2:] + ".Hock"
    if label.startswith(("Pads", "Claws")):
        return ("Front" if "Fore" in label else "Back") + label[-2:] + ".Paw"
    return "Skull"


def snarlDelta(world, component="Body"):
    p = F(world)
    x, y, z = p.T
    if component == "Body":
        upper = S(-0.157, 0.036, z - lip(x))
        upper = np.where(x > 13.33, (z - lip(x) >= -0.159).astype("f"), upper)
    else:
        upper = 1.0
    grimmace = S(13.16, 21.8, x) * upper
    u = S(1.76, -4.65, z)
    sideCurve = S(15.0, 20.0, x) * S(26.75, 23.34, x)
    # Shorten the muzzle and throw two transverse creases in the nasal bridge.
    wr = bell((x - 19.53) / 3.07) * S(-0.94, 1.64, z) * S(5.0, 2.71, z) * S(3.65, 1.36, abs(y))
    ridge = wr * (
        0.394 + 0.196 * np.sin(x * 3.68 + abs(y) * 0.93) + 0.137 * np.sin(x * 6.01 + abs(y) * 0.831)
    )
    lift = (
        grimmace
        * (0.62 + u * 1.21 + (1.076 * u + 0.128) * sideCurve)
        * mix(1.0, 0.63, S(25.25, 28.3, x))
    )
    draw = grimmace * (0.26 + 0.18 * u + 0.692 * sideCurve)
    push = grimmace * (0.04 + 0.14 * u + 0.42 * sideCurve * u)
    if component == "Rhinarium":
        lift = 0.501 + 0.098 * (x - 27.14)
        draw = 0.375 - 0.057 * z
        push = 0.012
        ridge = 0.0
    if component == "Upper lip":
        lift += grimmace * 0.171
    return (
        xyz(-draw - ridge * 0.31, np.sign(y) * push + ridge * 0.14 * np.sign(y), lift + ridge) @ headR.T
    )
