"""Two sampled displacements guide each lid over the spherical cornea."""
from frame import *

def fold(world, name, progress):
    # Angular order is shared by the wet margin and the fine orbital skin.
    # The final trim of the tear duct stays seated at the inner corner.
    wet = name.startswith("Waterline")
    rows = 8 if wet else 18
    count = 152 * rows
    sign = 1.0 if name.endswith(".L") else -1.0
    normal, width, up = eyeAxes(sign)
    v = F(world[:count]).reshape(rows, 152, 3) - eye*lateral(sign)
    t = np.arange(152) * (2*pi/152)
    st, ct = np.sin(t), np.cos(t)
    lateral_position = v @ width
    height = v @ up
    original = st*np.where(st>0, .618, .741)*(.888+.112*np.abs(st))
    # The upper lid travels farther than the lower. Both meet in a soft arc.
    close = -original - .157*st**2 - .022*st
    falloff = np.ones((rows, 1)) if wet else 1-S(.06, 1., np.linspace(0, 1, rows)[:, None])
    dy = close * falloff * progress
    def proj(z):
        return np.sqrt(np.maximum(.08, (radius+.013)**2 - lateral_position**2 - z**2))
    if wet:
        # The whole wet rim moves together at each longitude.
        z0 = original + .108*ct - .032
        outer = .918*ct
        def cap(height):
            return np.sqrt(np.maximum(.08,(radius+.013)**2-outer**2-height**2))
        forward = cap(z0+dy)-cap(z0)
    else:
        # Feather the displacement into the fixed orbital bone.
        forward = (proj(height+dy)-proj(height))*falloff
    forward += .075*progress*st**2*falloff
    delta = np.zeros_like(world)
    delta[:count] = (dy[...,None]*up+forward[...,None]*normal).reshape(-1,3)@headR.T
    return cast(delta)

def closure(world, name):
    complete = fold(world, name, 1.)
    midpoint = fold(world, name, .5)
    return complete, midpoint-.5*complete
