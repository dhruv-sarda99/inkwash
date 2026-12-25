"""Opposing dental arches, gingival margin and dentin pigmentation."""

import math
from math import pi

import numpy as np

from frame import S, V, Z, bell, cast, lateral, mix, xyz
from surface import pchip


def dental(m):
    from features import meshgrid, oval, tube

    for s in (1, -1):
        for lower in (False, True):
            tag = "Lower" if lower else "Upper"
            sign = 1 if lower else -1.0
            # Position of gingival margin and shape of the exposed crown.
            if lower:
                arc = [
                    (26.55, 0.212, -5.93, 0.226, 0.811),
                    (26.44, 0.694, -5.956, 0.246, 0.863),
                    (26.27, 1.213, -6.04, 0.317, 1.028),
                    (25.366, 1.872, -6.179, 0.521, 2.43),
                    (22.51, 2.22, -5.947, 0.34, 0.808),
                    (20.87, 2.29, -5.9, 0.412, 0.888),
                    (19.08, 2.56, -5.72, 0.426, 0.939),
                    (17.56, 2.89, -5.67, 0.539, 0.987),
                    (15.87, 3.09, -5.48, 0.63, 1.09),
                    (14.38, 3.47, -5.29, 0.435, 0.726),
                    (13.18, 3.74, -4.97, 0.378, 0.6),
                ]
                gumline = [
                    [12.31, 3.88, -4.86],
                    [15.79, 3.11, -5.71],
                    [20.33, 2.31, -5.93],
                    [24.01, 2.08, -6.1],
                    [25.66, 1.69, -6.13],
                    [26.43, 0.829, -6.01],
                    [26.64, 0, -5.94],
                ]
            else:
                arc = [
                    (27.051, 0.276, -3.684, 0.267, 1.107),
                    (26.94, 0.85, -3.704, 0.307, 1.244),
                    (26.601, 1.512, -3.724, 0.359, 1.411),
                    (24.34, 2.596, -3.482, 0.664, 3.248),
                    (22.13, 2.41, -4.021, 0.29, 0.935),
                    (20.71, 2.721, -4.022, 0.476, 1.064),
                    (18.981, 3.01, -4.18, 0.521, 1.17),
                    (17.15, 3.233, -4.01, 0.626, 1.418),
                    (15.34, 3.54, -4.01, 0.46, 1.08),
                    (13.83, 3.899, -3.977, 0.49, 0.97),
                ]
                gumline = [
                    [12.55, 4.07, -3.64],
                    [15.83, 3.36, -3.76],
                    [20.25, 2.79, -3.86],
                    [22.71, 2.52, -3.63],
                    [24.16, 2.62, -3.29],
                    [25.64, 2.22, -3.44],
                    [26.98, 1.0, -3.35],
                    [27.17, 0, -3.36],
                ]
            gums = cast(gumline) * lateral(s)
            # Rolls extend into the lip so no detached tooth roots appear on lift.
            gum = tube(
                gums,
                [0.58, 0.563, 0.551, 0.453, 0.465, 0.384, 0.326, 0.331],
                axis=Z,
                w=25,
                count=70,
                taper=1.37,
            )
            m.add(tag + " gum", gum, (0.129, 0.032, 0.026))
            m.add(
                tag + " gum",
                tube(
                    gums - Z * sign * 0.46,
                    [0.69, 0.65, 0.634, 0.62, 0.567, 0.368],
                    axis=Z,
                    w=23,
                    count=65,
                ),
                (0.102, 0.027, 0.027),
            )
            for i, (x, y, z, r, l) in enumerate(arc):
                root = V(x, s * y, z)
                tm = np.linspace(0.0, 1.0, 24)
                theta = np.arange(28)[None, :] * (2 * pi / 28.0)
                t = tm[:, None]
                canine = i == 3
                incisor = i < 3
                X0 = x + 0.05 * tm
                Y0 = s * y * np.ones_like(tm)
                Z0 = z + l * sign * (tm - 0.063) * 1.063
                if incisor:
                    X0 += tm * 0.124 + 0.071 * bell((tm - 0.51) / 0.345)
                    Y0 += s * i * tm * 0.029
                    R = (
                        r
                        * pchip(
                            tm,
                            [
                                (0.0, 0.7),
                                (0.21, 0.907),
                                (0.529, 1.027),
                                (0.715, 0.865),
                                (0.926, 0.373),
                                (1.0, 0.003),
                            ],
                        )[:, 0]
                    )
                    rx0 = 0.862 * R
                    ry0 = R
                    Y0 += s * (i * 0.077 + 0.017 * np.cos(i * 4.21)) * tm**2
                    X0 -= 0.083 * tm**2
                    Z0 += 0.049 * math.sin((i + 2) * 4.11 + s * 0.591)
                elif canine:
                    X0 += r * (0.259 * np.sin(tm * pi) - tm * tm * (1.19 if not lower else 0.51))
                    Y0 += s * r * (tm * (0.19 if lower else 0.12) - tm * tm * 0.26)
                    R = (
                        r
                        * pchip(
                            tm,
                            [
                                (0.0, 0.81),
                                (0.18, 1.0),
                                (0.53, 0.67),
                                (0.829, 0.31),
                                (0.971, 0.131),
                                (1.0, 0.018),
                            ],
                        )[:, 0]
                    )
                    rx0 = R
                    ry0 = 0.829 * R
                else:
                    X0 += 0.051 - 0.21 * tm * tm
                    R = (
                        r
                        * pchip(
                            tm, [(0.0, 0.75), (0.22, 1.0), (0.591, 0.86), (0.902, 0.243), (1.0, 0.01)]
                        )[:, 0]
                    )
                    rx0 = 1.38 * R
                    ry0 = 0.734 * R
                pos = xyz(
                    X0[:, None] + rx0[:, None] * np.cos(theta),
                    Y0[:, None] + ry0[:, None] * np.sin(theta),
                    Z0[:, None] + 0 * theta,
                )
                if incisor:
                    pos[:, :, 2] += 0.058 * np.sin(3.0 * theta + 0.61 * i) * t**2
                elif not canine:
                    # Unequal carnassial cusps and a smaller trailing heel.
                    ridge = np.maximum(-np.cos(theta), 0.0) ** 4
                    peak = bell((t - 0.51) / 0.287) * ridge
                    pos[:, :, 0] -= (0.67 if i >= 6 else 0.33) * r * peak
                    pos[:, :, 2] += sign * (0.239 if i >= 6 else 0.126) * l * peak
                    pos[:, :, 2] += (
                        sign * 0.062 * l * np.sin(2.0 * theta + 0.93 * i) * bell((t - 0.76) / 0.26)
                    )
                low = V(0.196, 0.092, 0.043)
                high = V(0.656, 0.531, 0.374)
                color = mix(low, high, (0.096 + 0.817 * S(0.125, 0.678, t))[:, :, None])
                color = np.broadcast_to(color, pos.shape).reshape(-1, 3)
                m.add(tag + (" canines" if canine else " teeth"), meshgrid(pos, True, sign < 0), color)
                sleeve = oval(root - Z * sign * 0.067, V(0.902 * r, 0.91 * r, 0.498 * r), w=24, h=14)
                m.add(tag + " gum", sleeve, (0.218, 0.071, 0.067))
