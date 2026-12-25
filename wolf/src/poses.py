"""Optional study poses for a freshly opened Winter Wolf asset. No keyframes."""

from math import radians

import bpy
from mathutils import Vector

from rig import CONTROLS, RIG, setPose

STUDIES = ("watch", "warning", "crossing", "rest")


def apply(name):
    ctrl = bpy.data.objects[CONTROLS]
    arm = bpy.data.objects[RIG]
    if name == "watch":
        setPose(
            ctrl,
            **{
                "Turn": -48.0,
                "Pitch": -6.0,
                "Look sideways": -7.0,
                "Tilt": 1.4,
                "Ears": 0.071,
                "Ear offset": 0.108,
                "Brush": 0.42,
            },
        )
    elif name == "warning":
        setPose(
            ctrl,
            **{
                "Jaw": 0.141,
                "Snarl": 0.92,
                "Ears": 0.828,
                "Pitch": -3.0,
                "Ear offset": -0.068,
                "Brush": -0.34,
                "Blink": 0.062,
            },
        )
    elif name == "rest":
        setPose(
            ctrl,
            **{
                "Blink": 1.0,
                "Pitch": -7.0,
                "Turn": 6.0,
                "Ears": 0.248,
                "Ear offset": 0.162,
                "Tilt": 1.6,
            },
        )
    elif name == "crossing":
        setPose(
            ctrl,
            **{
                "Turn": -52.0,
                "Pitch": -4.9,
                "Look sideways": -9.1,
                "Tilt": 0.28,
                "Carriage": 0.592,
                "Ears": 0.117,
                "Ear offset": 0.149,
                "Brush": 0.43,
                "Plant paws": True,
            },
        )
        pelvis = arm.pose.bones["Pelvis"]
        a = pelvis.matrix.copy()
        a.translation += Vector((0.027, -0.011, -0.022))
        pelvis.matrix = a

        def offset(limb, xyz, pitch=0.0):
            ob = bpy.data.objects["Paw  •  " + limb]
            ob.location += Vector(xyz)
            ob.rotation_euler[1] = radians(pitch)

        offset("Front.R", (0.036, -0.007, 0.0))
        offset("Front.L", (0.077, 0.005, 0.088), 29.0)
        offset("Back.L", (-0.121, -0.016, 0.0))
        offset("Back.R", (0.098, -0.007, 0.0))
        bpy.context.view_layer.update()
    else:
        raise ValueError(name)
