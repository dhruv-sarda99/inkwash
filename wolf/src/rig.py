"""One poseable skeleton and a small set of non-scripted expression controls.
All drivers use native simple expressions so the file works with auto-run off.
"""

import math

import bpy
import numpy as np
from mathutils import Matrix, Vector

from frame import CACHE, cast, side
from skeleton import owner, skeleton, snarlDelta
from studio import U, collection, node

CONTROLS = "Wolf    •    Controls"
RIG = "Wolf    •    Armature"
values = [
    ("Carriage", 0.864, -0.28, 1.5, "Raise the neck while keeping the gaze level."),
    ("Turn", 0.0, -52.0, 52.0, "Head turn in degrees. Positive faces the animal’s left."),
    ("Pitch", 0.0, -22.0, 24.0, "Raise the nose in degrees."),
    ("Tilt", 0.0, -16.0, 16.0, "Tilt the head in degrees."),
    ("Ears", 0.034, 0.0, 1.0, "Sweep both ears toward the back."),
    ("Jaw", 0.0, 0.0, 1.0, "Open the mandible from a closed mouth to a warning gape."),
    ("Snarl", 0.0, 0.0, 1.0, "Raise the upper lip and wrinkle the bridge. Best with the jaw open."),
    ("Look sideways", 0.0, -14.0, 14.0, "Horizontal eye movement in degrees."),
    ("Look up", 0.0, -8.0, 12.0, "Vertical eye movement in degrees."),
    ("Blink", 0.0, 0.0, 1.0, "Close both eyelids over the cornea."),
    ("Ear offset", 0.0, -0.46, 0.46, "Fold one ear farther back for an asymmetric expression."),
    ("Brush", 0.0, -1.0, 1.0, "Move the tip of the tail sideways."),
]


def drive(ctrl, ob, prop, which, formula, params):
    f = ob.driver_add(prop, which) if which is not None else ob.driver_add(prop)
    d = f.driver
    d.type = "SCRIPTED"
    for symbol, key in zip("abcdefghijk", params):
        v = d.variables.new()
        v.name = symbol
        v.type = "SINGLE_PROP"
        target = v.targets[0]
        target.id = ctrl
        target.data_path = '["' + key + '"]'
    d.expression = formula
    return f


def shared(master, ob):
    ob.parent = master
    ob.matrix_parent_inverse = Matrix.Identity(4)


def install(parent):
    ctrl = node(CONTROLS, None, parent)
    ctrl.empty_display_type = "CIRCLE"
    ctrl.empty_display_size = 0.522
    ctrl.show_in_front = True
    for k, start, lo, hi, help0 in values:
        ctrl[k] = start
        ctrl.id_properties_ui(k).update(
            min=lo, max=hi, default=start, soft_min=lo, soft_max=hi, precision=3, description=help0
        )
    data = bpy.data.armatures.new("Canis lupus    •    winter")
    rig = node(RIG, data, parent)
    shared(ctrl, rig)
    rig.show_in_front = True
    data.display_type = "OCTAHEDRAL"
    data.show_names = False
    data.show_axes = False
    bpy.context.view_layer.objects.active = rig
    rig.select_set(True)
    layers = {
        label: data.collections.new(label)
        for label in ["Trunk", "Face", "Forelegs", "Hindlegs", "Brush"]
    }
    bpy.ops.object.mode_set(mode="EDIT")
    ed = {}
    for name, (mother, head, tip, group) in skeleton().items():
        b = ed[name] = data.edit_bones.new(name)
        b.head = Vector(head) * U
        b.tail = Vector(tip) * U
        if mother:
            b.parent = ed[mother]
            b.use_connect = (b.head - b.parent.tail).length < 1.0e-6
            b.inherit_scale = "NONE"
        norm = (b.tail - b.head).normalized()
        b.align_roll(Vector((0, 0, 1) if abs(norm.z) < 0.94 or group == "Face" else (0, 1, 0)))
        if name.startswith("Ear"):
            b.align_roll(Vector((1, 0, 0)))
        layers[group].assign(b)
    bpy.ops.object.mode_set(mode="OBJECT")
    palette = {
        "Trunk": "THEME04",
        "Face": "THEME09",
        "Forelegs": "THEME03",
        "Hindlegs": "THEME05",
        "Brush": "THEME13",
    }
    for name, (_, a, b, group) in skeleton().items():
        data.bones[name].color.palette = palette[group]
        p = rig.pose.bones[name]
        p.rotation_mode = "XYZ"
        p.lock_scale = (True, True, True)
        p.lock_location = (name != "Pelvis",) * 3

    def rotate(name, axis, expr, *attrs):
        drive(ctrl, rig.pose.bones[name], "rotation_euler", axis, "(" + expr + ")*0.01745329252", attrs)

    rotate("Neck", 0, "a*14.", "Carriage")
    rotate("Neck", 2, ".31*a", "Turn")
    rotate("Skull", 0, "-14.*a+b", "Carriage", "Pitch")
    rotate("Skull", 2, ".69*a", "Turn")
    rotate("Skull", 1, "a", "Tilt")
    rotate("Jaw", 0, "-a*27.", "Jaw")
    for s in [-1, 1]:
        k = side(s)
        rotate("Gaze" + k, 0, "a", "Look up")
        rotate("Gaze" + k, 2, "a", "Look sideways")
        ear = "min(1.,max(0.,a+" + str(s) + ".*b))"
        rotate("Ear" + k, 0, "-58.*" + ear, "Ears", "Ear offset")
        rotate("Ear" + k, 2, str(-s * 21.0) + "*" + ear, "Ears", "Ear offset")
        rotate("Ruff" + k, 0, str(-s * 4.5) + "*a", "Snarl")
    for i in range(1, 14):
        rotate("Tail.%02d" % i, 2, "a*" + str(round(1.75 + 3.39 * math.sin(i * 0.36), 4)), "Brush")
    rig.select_set(False)
    ctrl.select_set(True)
    bpy.context.view_layer.objects.active = ctrl
    return ctrl, rig


def groups(ob, labels, ids, w):
    # Fixed 12-bit weights keep the Blender scene responsive and deterministic.
    vs, js = np.where(w > 0.0001)
    count = np.rint(w[vs, js] * 4096).astype("i")
    code = ids[vs, js] * 8192 + np.maximum(1, count)
    order = code.argsort()
    codes = code[order]
    joints = [ob.vertex_groups.new(name=k) for k in labels]
    at = np.r_[0, np.where(np.diff(codes) != 0)[0] + 1, len(code)]
    vert = vs[order].tolist()
    for a, b in zip(at[:-1], at[1:]):
        tag = codes[a]
        joints[tag // 8192].add(vert[a:b], (tag % 8192) / 4096.0, "REPLACE")


def expr(ob, title, delta, ctrl, key, formula="a"):
    if not ob.data.shape_keys:
        ob.shape_key_add(name="Basis", from_mix=False)
    add = ob.shape_key_add(name=title, from_mix=False)
    a = np.zeros((len(add.data), 3), "f")
    add.data.foreach_get("co", a.ravel())
    add.data.foreach_set("co", cast(a + delta * U).ravel())
    drive(ctrl, add, "value", None, formula, [key])


def bind(obj, arm, ctrl):
    data = dict(np.load(CACHE / "bind.npz"))
    for name, ob in obj.items():
        shared(ctrl, ob)
        n = len(ob.data.vertices)
        if name == "Body":
            groups(ob, data["labels"].tolist(), data["ids"], data["w"])
            q = np.empty((n, 3), "f")
            ob.data.vertices.foreach_get("co", q.ravel())
            expr(ob, "Raise muzzle", snarlDelta(q / U), ctrl, "Snarl")
        elif name.startswith(("Eyelid", "Waterline")):
            from lids import closure

            q = np.empty((n, 3), "f")
            ob.data.vertices.foreach_get("co", q.ravel())
            blink, bend = closure(q / U, name)
            expr(ob, "Close lid", blink, ctrl, "Blink")
            expr(ob, "Glide over cornea", bend, ctrl, "Blink", "4.*a*(1.-a)")
            ob.vertex_groups.new(name="Skull").add(list(range(n)), 1.0, "REPLACE")
        elif name == "Cheek pocket":
            beta = np.tile(np.linspace(0.0, 1.0, 13).repeat(27), 2)
            values = np.stack([1.0 - beta, beta], axis=1)
            groups(ob, ["Skull", "Jaw"], np.tile([[0, 1]], (n, 1)), values)
        elif name in ("Upper lip", "Rhinarium", "Nasal cleft"):
            q = np.empty((n, 3), "f")
            ob.data.vertices.foreach_get("co", q.ravel())
            expr(ob, "Curl muzzle", snarlDelta(q / U, name), ctrl, "Snarl")
            ob.vertex_groups.new(name="Skull").add(list(range(n)), 1.0, "REPLACE")
        else:
            ob.vertex_groups.new(name=owner(name)).add(list(range(n)), 1.0, "REPLACE")
        mod = ob.modifiers.new("Anatomy", "ARMATURE")
        mod.object = arm
        mod.use_deform_preserve_volume = True
        mod.use_vertex_groups = True
        mod.use_bone_envelopes = False


def pose(parent, obj):
    box = collection("00    Pose", parent)
    from contact import paws

    ctrl, arm = install(box)
    paws(box, ctrl, arm)
    bind(obj, arm, ctrl)
    return arm


def setPose(ctrl, **kw):
    for name, value in kw.items():
        if name not in ctrl:
            raise KeyError(name)
        ctrl[name] = bool(float(value)) if isinstance(ctrl[name], bool) else float(value)
    ctrl.update_tag()
    bpy.context.view_layer.update()
