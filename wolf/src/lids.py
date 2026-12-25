"""Two sampled displacements guide each lid over the spherical cornea."""

from math import pi

import numpy as np

from frame import F, S, cast, eye, eyeAxes, headR, lateral, radius


def fold(world, name, progress):
    # Angular order is shared by the wet margin and the fine orbital skin.
    # The final trim of the tear duct stays seated at the inner corner.
    wet = name.startswith("Waterline")
    rows = 8 if wet else 15
    count = 124 * rows
    sign = 1.0 if name.endswith(".L") else -1.0
    normal, width, up = eyeAxes(sign)
    v = F(world[:count]).reshape(rows, 124, 3) - eye * lateral(sign)
    t = np.arange(124) * (2 * pi / 124)
    st, ct = np.sin(t), np.cos(t)
    lateral_position = v @ width
    height = v @ up
    original = st * np.where(st > 0, 0.816, 0.674) * (0.85 + 0.15 * np.abs(st))
    # The upper lid travels farther than the lower. Both meet in a soft arc.
    close = -original - 0.204 * st**2 - 0.039 * st
    falloff = np.ones((rows, 1)) if wet else 1 - S(0.06, 1.0, np.linspace(0, 1, rows)[:, None])
    dy = close * falloff * progress

    def proj(z):
        return np.sqrt(np.maximum(0.08, (radius + 0.014) ** 2 - lateral_position**2 - z**2))

    if wet:
        # The whole wet rim moves together at each longitude.
        z0 = original + 0.168 * ct - 0.032
        outer = 1.284 * ct

        def cap(height):
            return np.sqrt(np.maximum(0.08, (radius + 0.014) ** 2 - outer**2 - height**2))

        forward = cap(z0 + dy) - cap(z0)
    else:
        # Feather the displacement into the fixed orbital bone.
        forward = (proj(height + dy) - proj(height)) * falloff
    forward += 0.039 * progress * st**2 * falloff
    delta = np.zeros_like(world)
    delta[:count] = (dy[..., None] * up + forward[..., None] * normal).reshape(-1, 3) @ headR.T
    return cast(delta)


def closure(world, name):
    complete = fold(world, name, 1.0)
    midpoint = fold(world, name, 0.5)
    return complete, midpoint - 0.5 * complete
