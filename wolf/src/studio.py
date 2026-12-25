"""Native Blender materials, editable photographic light stage and camera bookmarks."""

import sys
from pathlib import Path

import bpy
from mathutils import Vector

sys.path.insert(0, str(Path(__file__).resolve().parent))
from math import cos

import numpy as np

from frame import CACHE, HP, QC, V, X, cast, ry, rz, unit

U = 0.01


def stage():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    s = bpy.context.scene
    s.name = "Canis lupus  •  Winter"
    s.unit_settings.system = "METRIC"
    s.unit_settings.length_unit = "CENTIMETERS"
    s.render.engine = "CYCLES"
    s.cycles.device = "CPU"
    s.cycles.samples = 32
    s.cycles.preview_samples = 10
    s.cycles.use_denoising = True
    s.cycles.use_preview_denoising = True
    s.cycles.use_adaptive_sampling = True
    s.cycles.adaptive_threshold = 0.026
    s.cycles.adaptive_min_samples = 8
    s.cycles.max_bounces = 5
    s.cycles.diffuse_bounces = 2
    s.cycles.glossy_bounces = 3
    s.cycles.transmission_bounces = 4
    s.cycles.transparent_max_bounces = 8
    s.cycles.sample_clamp_indirect = 6.0
    s.cycles_curves.shape = "RIBBONS"
    s.cycles_curves.subdivisions = 1
    s.cycles.use_light_tree = True
    s.render.resolution_x = 1800
    s.render.resolution_y = 1800
    s.render.resolution_percentage = 100
    s.render.image_settings.file_format = "PNG"
    s.render.image_settings.color_mode = "RGB"
    s.render.image_settings.color_depth = "8"
    s.render.film_transparent = False
    s.render.filepath = "//Study.png"
    s.view_settings.view_transform = "AgX"
    s.view_settings.look = "AgX - Medium High Contrast"
    s.view_settings.exposure = -0.38
    bpy.context.preferences.filepaths.save_version = 0
    return s


def collection(label, master=None):
    c = bpy.data.collections.new(label)
    (master or bpy.context.scene.collection).children.link(c)
    return c


def node(name, data, parent):
    a = bpy.data.objects.new(name, data)
    parent.objects.link(a)
    return a


def block(n, typ, x, y, label=""):
    a = n.new(typ)
    a.location = (x, y)
    if label:
        a.label = label
    return a


def propertyColor(n, key, x=-650, y=100):
    t = block(n, "ShaderNodeAttribute", x, y, key)
    t.attribute_name = key
    return t


def grade(n, links, start, ramp, x=0, y=0, title=""):
    a = block(n, "ShaderNodeValToRGB", x, y, title)
    cr = a.color_ramp
    cr.elements.remove(cr.elements[1])
    for i, (t, c) in enumerate(ramp):
        e = cr.elements.new(t) if i else cr.elements[0]
        e.position = t
        e.color = (*(c if type(c) in (list, tuple) else [c, c, c]), 1.0)
    cr.interpolation = "EASE"
    links.new(start, a.inputs[0])
    return a


def mat(name):
    a = bpy.data.materials.new(name)
    a.use_nodes = True
    tree = a.node_tree
    n = tree.nodes
    l = tree.links
    n.clear()
    out = block(n, "ShaderNodeOutputMaterial", 360, 0)
    return a, n, l, out


def skin_shader(name, rough=0.57, spec=0.41, bump=None, glaze=0.0, fuzz=0.0, expose=0.0):
    a, n, l, out = mat(name)
    bs = block(n, "ShaderNodeBsdfPrincipled", 10, 95)
    bs.inputs["Roughness"].default_value = rough
    bs.inputs["Specular IOR Level"].default_value = spec
    bs.inputs["Coat Weight"].default_value = glaze
    bs.inputs["Coat Roughness"].default_value = 0.14
    bs.inputs["Sheen Weight"].default_value = fuzz
    bs.inputs["Emission Strength"].default_value = expose
    ink = propertyColor(n, "Pigment", -471, 230)
    l.new(ink.outputs["Color"], bs.inputs["Base Color"])
    if expose:
        l.new(ink.outputs["Color"], bs.inputs["Emission Color"])
    if bump:
        size, height, kind = bump
        # Pigment and fine relief follow rest coordinates through any pose.
        tex = propertyColor(n, "Detail space", -866, -96)
        if kind == "grain":
            noise = block(n, "ShaderNodeTexVoronoi", -632, -86, "Nasal leather")
            noise.feature = "DISTANCE_TO_EDGE"
            noise.inputs["Scale"].default_value = size
            l.new(tex.outputs["Vector"], noise.inputs["Vector"])
            relief = grade(
                n,
                l,
                noise.outputs["Distance"],
                [(0.0, 0.19), (0.08, 0.67), (0.256, 0.95)],
                -391,
                -72,
                "Raised islands",
            )
            val = relief.outputs[0]
        else:
            noise = block(n, "ShaderNodeTexNoise", -571, -114, "Fine skin grain")
            noise.inputs["Scale"].default_value = size
            noise.inputs["Detail"].default_value = 2.92
            l.new(tex.outputs["Vector"], noise.inputs["Vector"])
            val = noise.outputs[0]
        b = block(n, "ShaderNodeBump", -116, -201)
        b.inputs["Strength"].default_value = 0.58
        b.inputs["Distance"].default_value = height
        l.new(val, b.inputs["Height"])
        l.new(b.outputs["Normal"], bs.inputs["Normal"])
    l.new(bs.outputs[0], out.inputs[0])
    return a


def lens_shader():
    a, n, l, out = mat("06  Optical film  •  cornea")
    clear = block(n, "ShaderNodeBsdfTransparent", -396, 234)
    light = block(n, "ShaderNodeBsdfAnisotropic", -397, 72)
    light.inputs["Roughness"].default_value = 0.067
    light.inputs["Color"].default_value = (1.0, 1.0, 1.0, 1.0)
    fr = block(n, "ShaderNodeFresnel", -410, 389)
    fr.inputs["IOR"].default_value = 1.389
    blend = block(n, "ShaderNodeMixShader", -61, 212)
    l.new(fr.outputs[0], blend.inputs[0])
    l.new(clear.outputs[0], blend.inputs[1])
    l.new(light.outputs[0], blend.inputs[2])
    # Small bright patches and the larger dim skylight are evaluated on the
    # curved surface from its reflection ray. They travel with the viewing angle.
    refl = block(n, "ShaderNodeTexCoord", -1180, -263, "Reflected surroundings")

    def glint(dir, r, gain, pos):
        vec = block(n, "ShaderNodeVectorMath", -919, pos, "Glint direction")
        vec.operation = "DOT_PRODUCT"
        vec.inputs[1].default_value = tuple(unit(V(*dir)))
        l.new(refl.outputs["Reflection"], vec.inputs[0])
        roll = block(n, "ShaderNodeMapRange", -718, pos)
        roll.clamp = True
        roll.inputs["From Min"].default_value = cos(r)
        roll.inputs["From Max"].default_value = cos(r * 0.34)
        roll.inputs["To Max"].default_value = gain
        l.new(vec.outputs[1], roll.inputs[0])
        return roll.outputs[0]

    def plus(a, b, x, y):
        v = block(n, "ShaderNodeMath", x, y)
        v.operation = "ADD"
        l.new(a, v.inputs[0])
        l.new(b, v.inputs[1])
        return v.outputs[0]

    a1 = glint((0.921, -0.274, 0.287), 0.181, 6.74, -256)
    a2 = glint((0.984, -0.077, 0.364), 0.087, 2.297, -518)
    a3 = glint((0.428, -0.092, 0.74), 0.911, 0.187, -770)
    catch = plus(a1, a2, -479, -283)
    env = plus(catch, a3, -248, -410)
    emit = block(n, "ShaderNodeEmission", -24, -245)
    emit.inputs[0].default_value = (0.799, 0.899, 1.0, 1.0)
    l.new(env, emit.inputs[1])
    comb = block(n, "ShaderNodeAddShader", 178, 19)
    l.new(blend.outputs[0], comb.inputs[0])
    l.new(emit.outputs[0], comb.inputs[1])
    l.new(comb.outputs[0], out.inputs[0])
    a.cycles.emission_sampling = "NONE"
    return a


def hair_shader():
    a, n, l, out = mat("02  Winter coat  •  banded guard hairs")
    bs = block(n, "ShaderNodeBsdfHairPrincipled", 33, 245, "Strand scattering")
    bs.parametrization = "COLOR"
    bs.inputs["Roughness"].default_value = 0.487
    bs.inputs["Radial Roughness"].default_value = 0.515
    bs.inputs["Coat"].default_value = 0.042
    bs.inputs["Random Roughness"].default_value = 0.147
    info = block(n, "ShaderNodeHairInfo", -982, -131)
    band = grade(
        n,
        l,
        info.outputs["Intercept"],
        [(0.0, 0.56), (0.19, 0.83), (0.58, 1.0), (0.795, 0.912), (0.915, 0.433), (1.0, 0.348)],
        -689,
        -124,
        "Agouti band",
    )
    pick = propertyColor(n, "Winter", -578, 193)
    mult = block(n, "ShaderNodeMixRGB", -225, 119)
    mult.blend_type = "MULTIPLY"
    mult.inputs[0].default_value = 0.77
    l.new(pick.outputs["Color"], mult.inputs[1])
    l.new(band.outputs[0], mult.inputs[2])
    l.new(mult.outputs[0], bs.inputs["Color"])
    l.new(bs.outputs[0], out.inputs[0])
    a.diffuse_color = (0.233, 0.201, 0.174, 1.0)
    return a


def materials():
    d = {
        "skin": skin_shader("01  Undercoat", 0.8, 0.175, (2984.0, 0.00018, "soft"), fuzz=0.12),
        "nose": skin_shader("03  Rhinarium", 0.318, 0.418, (849.0, 0.000398, "grain"), 0.155),
        "eye": skin_shader("04  Eye  •  umber", 0.21, 0.326),
        "iris": skin_shader("05  Iris  •  winter amber", 0.52, 0.1, expose=0.073),
        "lens": lens_shader(),
        "flesh": skin_shader("07  Waterline", 0.43, 0.26, (1231, 0.000147, "soft"), 0.065),
        "lip": skin_shader("07  Lip", 0.527, 0.175, (1193, 0.000208, "soft"), 0.008),
        "gum": skin_shader("08  Mouth", 0.384, 0.185, (861, 0.000213, "soft")),
        "tongue": skin_shader("08  Tongue", 0.46, 0.157, (1338, 0.000173, "soft")),
        "dentin": skin_shader("09  Worn ivory", 0.329, 0.347, (844, 0.000057, "soft")),
        "nail": skin_shader("10  Dark keratin", 0.46, 0.367, (617, 0.000172, "soft")),
        "pad": skin_shader("11  Pads", 0.69, 0.259, (1022, 0.000229, "grain")),
        "hair": hair_shader(),
    }
    return d


def role(name):
    if name == "Body" or name.startswith("Eyelid"):
        return "skin"
    if name == "Rhinarium":
        return "nose"
    if name.startswith("Iris"):
        return "iris"
    if name.startswith("Cornea"):
        return "lens"
    if name.startswith("Sclera"):
        return "eye"
    if "teeth" in name or "canines" in name:
        return "dentin"
    if name.endswith(" lip"):
        return "lip"
    if name == "Tongue":
        return "tongue"
    if "gum" in name or name in ("Throat", "Palate", "Tongue"):
        return "gum"
    if "claw" in name.lower():
        return "nail"
    if name.startswith(("Pads", "Carpal pad")):
        return "pad"
    return "flesh"


def attr(data, name, typ, domain, val):
    t = data.attributes.new(name, typ, domain)
    key = {
        "FLOAT_VECTOR": "vector",
        "FLOAT2": "vector",
        "FLOAT_COLOR": "color",
        "BYTE_COLOR": "color",
        "INT": "value",
        "FLOAT": "value",
    }[typ]
    t.data.foreach_set(key, np.ascontiguousarray(val, dtype="i" if typ == "INT" else "f").reshape(-1))
    return t


def object_mesh(parent, name, p, f, c, matl, base=False):
    a = bpy.data.meshes.new(name)
    a.vertices.add(len(p))
    a.vertices.foreach_set("co", cast(p * U).ravel())
    a.loops.add(f.size)
    a.loops.foreach_set("vertex_index", np.ascontiguousarray(f, "i").ravel())
    a.polygons.add(len(f))
    a.polygons.foreach_set("loop_start", np.arange(0, f.size, f.shape[1], dtype="i"))
    a.polygons.foreach_set("use_smooth", np.ones(len(f), bool))
    a.update(calc_edges=True)
    if role(name) not in ("iris", "lens", "eye"):
        attr(a, "Detail space", "FLOAT_VECTOR", "POINT", cast(p * U))
    col = attr(a, "Pigment", "FLOAT_COLOR", "POINT", np.c_[c, np.ones(len(p), "f")])
    a.color_attributes.active_color = col
    a.materials.append(matl)
    ob = node(name, a, parent)
    ob.color = tuple(c.mean(0)) + (1.0,)
    if base:
        # Quad islands give each root a unique parametric location for Blender's
        # native Deform Curves on Surface node, including the undersides of toes.
        ids = np.arange(len(f), dtype="i")
        uv = (
            np.stack([ids % 1000, ids // 1000], 1)[:, None, :] * 0.001
            + np.array([[0.08, 0.08], [0.92, 0.08], [0.92, 0.92], [0.08, 0.92]], "f") * 0.001
        )
        layer = a.uv_layers.new(name="Root binding")
        layer.uv.foreach_set("vector", cast(uv).ravel())
        ob.add_rest_position_attribute = True
    return ob


def sculpture(parent, ma):
    pelt = collection("01    Form", parent)
    face = collection("02    Eyes and muzzle", parent)
    jaw = collection("03    Teeth and jaw", parent)
    toes = collection("04    Paw details", parent)
    base = np.load(CACHE / "body.npz")
    d = {}
    c = np.load(CACHE / "pelt.npy")
    d["Body"] = object_mesh(pelt, "Body", base["p"], base["f"], c, ma["skin"], True)
    detail = dict(np.load(CACHE / "parts.npz"))
    for name, left, right in detail["group"]:
        name = str(name)
        l = int(left)
        r = int(right)
        f = detail["f"]
        f = f[(f[:, 0] >= l) & (f[:, 0] < r)] - l
        fun = role(name)
        place = (
            toes
            if fun in ("nail", "pad")
            else jaw
            if name.startswith(("Upper", "Lower")) or fun in ("dentin", "gum", "tongue")
            else face
        )
        obj = object_mesh(
            place, name, detail["p"][l:r], f, detail["c"][l:r], ma[fun], name.startswith("Eyelid")
        )
        if fun == "lens":
            obj.visible_shadow = False
        d[name] = obj
    return d


def attach_group():
    t = bpy.data.node_groups.new("Root binding  •  deform with skin", "GeometryNodeTree")
    t.interface.new_socket(name="Geometry", in_out="INPUT", socket_type="NodeSocketGeometry")
    t.interface.new_socket(name="Geometry", in_out="OUTPUT", socket_type="NodeSocketGeometry")
    n = t.nodes
    l = t.links
    left = block(n, "NodeGroupInput", -357, 90)
    right = block(n, "NodeGroupOutput", 301, 90)
    de = block(n, "GeometryNodeDeformCurvesOnSurface", -19, 97, "Follow pose")
    l.new(left.outputs[0], de.inputs[0])
    l.new(de.outputs[0], right.inputs[0])
    return t


def fibres(parent, skin, m, group, label, data):
    p, rad, c, uv = data["p"], data["w"], data["tint"], data["uv"]
    coat = bpy.data.hair_curves.new(label)
    coat.add_curves([p.shape[1]] * len(p))
    coat.position_data.foreach_set("vector", cast(p * U).ravel())
    width = np.interp(
        np.linspace(0, 1, p.shape[1]), [0.0, 0.215, 0.494, 0.77, 1.0], [1.0, 0.98, 0.877, 0.586, 0.048]
    )
    attr(coat, "radius", "FLOAT", "POINT", U * rad[:, None] * width[None, :])
    attr(coat, "Winter", "FLOAT_COLOR", "CURVE", np.c_[c, np.ones(len(c), "f")])
    attr(coat, "surface_uv_coordinate", "FLOAT2", "CURVE", uv)
    coat.surface = skin
    coat.surface_uv_map = "Root binding"
    coat.materials.append(m)
    ob = node(label, coat, parent)
    mod = ob.modifiers.new("Follow the skin", "NODES")
    mod.node_group = group
    print(label, len(p), "fibres", flush=True)
    return ob


def winter(master, obj, ma, onlyhead=False):
    parent = collection("05    Groom", master)
    t = attach_group()
    hair = {}
    for title, filename in [
        ("Facial guard hairs", "mask"),
        ("Winter mantle", "mantle"),
        ("Vibrissae", "whiskers"),
    ]:
        a = CACHE / ("coat-" + filename + ".npz")
        if onlyhead and filename == "mantle":
            continue
        if a.exists():
            hair[title] = fibres(parent, obj["Body"], ma["hair"], t, title, dict(np.load(a)))
    for s0 in [".R", ".L"]:
        k = "Orbital hair" + s0
        a = CACHE / ("coat-brow" + s0 + ".npz")
        if a.exists():
            hair[k] = fibres(parent, obj["Eyelid" + s0], ma["hair"], t, k, dict(np.load(a)))
    return hair


def point(ob, target):
    ob.rotation_euler = (Vector(target) - ob.location).to_track_quat("-Z", "Y").to_euler()


def lightstage(s, bg=0.0):
    p = collection("Studio    •    Softboxes")
    world = bpy.data.worlds.new("Cloud cover")
    s.world = world
    world.use_nodes = True
    n = world.node_tree.nodes
    l = world.node_tree.links
    n.clear()
    out = block(n, "ShaderNodeOutputWorld", 346, 236)
    path = block(n, "ShaderNodeLightPath", -420, 398)
    sky = block(n, "ShaderNodeBackground", -406, 104)
    sky.inputs[0].default_value = (0.77, 0.864, 1.0, 1.0)
    sky.inputs[1].default_value = 0.306
    paper = block(n, "ShaderNodeBackground", -409, -30)
    paper.name = "Backdrop"
    paper.inputs[0].default_value = (0.021, 0.025, 0.028, 1.0)
    mix = block(n, "ShaderNodeMixShader", -73, 212)
    l.new(path.outputs[0], mix.inputs[0])
    l.new(sky.outputs[0], mix.inputs[1])
    l.new(paper.outputs[0], mix.inputs[2])
    l.new(mix.outputs[0], out.inputs[0])

    def lamp(name, c, loc, to, power, x, y):
        data = bpy.data.lights.new(name, "AREA")
        data.energy = power
        data.shape = "RECTANGLE"
        data.size = x
        data.size_y = y
        data.color = c
        ob = node(name, data, p)
        ob.location = loc
        point(ob, to)
        return ob

    lamp("North window", (1.0, 0.938, 0.836), (1.56, -1.09, 1.51), (0.48, 0, 0.61), 35.0, 1.37, 1.62)
    lamp("Snow bounce", (0.83, 0.926, 1.0), (1.54, 0.72, 1.01), (0.434, 0, 0.58), 11.0, 1.26, 1.47)
    lamp("Silver edge", (0.78, 0.866, 1.0), (-0.23, 0.59, 1.51), (0.23, 0, 0.61), 19.0, 1.64, 0.37)
    lamp("Spine", (1.0, 0.891, 0.746), (-1.08, -0.81, 1.41), (-0.31, 0, 0.5), 32.0, 1.45, 0.69)
    lamp("Catchlight", (0.98, 0.994, 1.0), (1.31, -0.46, 1.211), (0.63, 0, 0.74), 2.41, 0.14, 0.111)
    lamp(
        "Reflected sky",
        (0.729, 0.879, 1.0),
        (1.74, 0.057, 1.213),
        (0.615, 0, 0.76),
        0.849,
        0.172,
        0.037,
    )
    # A matte studio sweep catches contact shadows in whole-animal views.
    mesh = bpy.data.meshes.new("Ground")
    mesh.from_pydata(
        [
            (-33.0, -33.0, -0.00019),
            (33.0, -33.0, -0.00019),
            (33.0, 33.0, -0.00019),
            (-33.0, 33.0, -0.00019),
        ],
        [],
        [(0, 1, 2, 3)],
    )
    floor_tint = attr(
        mesh, "Pigment", "FLOAT_COLOR", "POINT", np.tile([0.036, 0.04, 0.044, 1.0], (4, 1))
    )
    mesh.color_attributes.active_color = floor_tint
    node("Shadow floor", mesh, p)
    matl = bpy.data.materials.new("Ground  •  soft shale")
    matl.diffuse_color = (0.185, 0.189, 0.196, 1.0)
    matl.use_nodes = True
    bs = matl.node_tree.nodes.get("Principled BSDF")
    bs.inputs["Base Color"].default_value = (0.221, 0.232, 0.236, 1.0)
    bs.inputs["Roughness"].default_value = 0.94
    # Blend a real contact shadow into the same neutral tone as the far wall.
    nt = matl.node_tree
    n = nt.nodes
    l = nt.links
    bs.location = (-316, 41)
    bg = block(n, "ShaderNodeEmission", -209, -264)
    bg.inputs[0].default_value = paper.inputs[0].default_value
    bg.inputs[1].default_value = 1.0
    matl.cycles.emission_sampling = "NONE"
    geo = block(n, "ShaderNodeNewGeometry", -1115, 432)
    length = block(n, "ShaderNodeVectorMath", -865, 388)
    length.operation = "LENGTH"
    l.new(geo.outputs["Position"], length.inputs[0])
    rg = block(n, "ShaderNodeMapRange", -626, 401)
    rg.clamp = True
    rg.interpolation_type = "SMOOTHERSTEP"
    rg.inputs["From Min"].default_value = 0.021
    rg.inputs["From Max"].default_value = 1.864
    rg.inputs["To Min"].default_value = 0.192
    l.new(length.outputs["Value"], rg.inputs[0])
    fade = block(n, "ShaderNodeMixShader", 69, 192)
    l.new(rg.outputs[0], fade.inputs[0])
    l.new(bs.outputs[0], fade.inputs[1])
    l.new(bg.outputs[0], fade.inputs[2])
    nt.nodes.get("Material Output").location = (355, 192)
    l.new(fade.outputs[0], nt.nodes.get("Material Output").inputs[0])
    mesh.materials.append(matl)
    return p


views = {
    "portrait": (0, 12.2, HP(10, 0, 3.97), 45.4, 1.596, 1.0),
    "face": (0, 5.25, HP(11, 0, 3.78), 46.8, 1.88, 1.0),
    "quarter": (-42, 5.6, HP(8.4, 0, 3.46), 60.8, 1.96, 1.222),
    "profile": (-90, 1, HP(5.6, 0, 3.03), 64.4, 1.85, 1.242),
    "whole": (-90, 3, V(-1, 0, 47.0), 190.0, 4.36, 1.568),
    "hero": (-49, 2.5, V(1.5, 0, 47.0), 159.5, 3.55, 1.32),
    "trail": (-55.2, 4.1, V(-0.8, 0, 45.86), 168.65, 4.77, 1.447),
    "stand": (0, 5.5, V(0, 0, 48.12), 101.0, 3.92, 0.822),
    "behind": (138, 9, V(-5, 0, 43.0), 163.0, 4.3, 1.34),
    "iris": (-18, 6.6, HP(15, 0, 6.06), 28.4, 1.38, 1.766),
    "muzzle": (-58, 2.1, HP(22, -1.1, -3.54), 24.0, 1.45, 1.7),
    "feet": (-44, 14, V(24.0, -2.6, 8.9), 43.3, 1.73, 1.68),
}


def cameras(s):
    group = collection("Studio    •    Cameras")
    for name, (theta, h, center, span, dist, aspect) in views.items():
        data = bpy.data.cameras.new(name)
        data.sensor_fit = "HORIZONTAL"
        data.sensor_width = 36.0
        data.lens = 36 * dist / (span * U)
        data.dof.use_dof = False
        data.passepartout_alpha = 1.0
        data.clip_start = 0.02
        data.clip_end = 100.0
        data.display_size = 0.112
        data.show_limits = False
        o = node("View  •  " + name, data, group)
        o.location = center * U + dist * ((rz(theta) @ ry(-h)) @ X)
        point(o, center * U)
    return group


def look(s, name, w):
    s.camera = bpy.data.objects["View  •  " + name]
    s.render.resolution_x = w
    s.render.resolution_y = int(w / views[name][-1] + 0.5)
    s.render.resolution_percentage = 100
    bpy.data.objects["Shadow floor"].visible_camera = name in (
        "whole",
        "hero",
        "stand",
        "behind",
        "feet",
        "trail",
    )
    return s.camera


def expose(s, labels, tag, w, samples, dest=QC):
    s.cycles.samples = samples
    s.cycles.use_adaptive_sampling = samples >= 12
    for k in labels.split(","):
        look(s, k, w)
        s.render.filepath = str(dest / (tag + "_" + k + ".png"))
        print("Plate", s.render.filepath, flush=True)
        bpy.ops.render.render(write_still=True)


if __name__ == "__main__":
    import argparse

    from frame import BASE
    from poses import STUDIES, apply
    from rig import CONTROLS, setPose

    cli = argparse.ArgumentParser(description="Render a study from a saved Winter Wolf model.")
    cli.add_argument("--out", default="study", help="File prefix in the qc directory")
    cli.add_argument("--shots", default="portrait", help="Camera names separated by commas")
    cli.add_argument("--width", default=1000, type=int)
    cli.add_argument("--samples", default=16, type=int)
    cli.add_argument("--pose", default="", help="Comma-separated values such as Turn=-12,Blink=0.2")
    cli.add_argument("--study", choices=STUDIES)
    cli.add_argument("--load", type=Path, default=BASE.parent / "Winter-Wolf-Lite.blend")
    opts = cli.parse_args(sys.argv[sys.argv.index("--") + 1 :] if "--" in sys.argv else [])
    if not opts.load.is_file():
        cli.error("Supply a .blend file with --load")
    if opts.width < 8 or opts.samples < 1:
        cli.error("Width must be at least 8 and samples at least 1.")
    if Path(opts.out).name != opts.out or not opts.out:
        cli.error("Use a file prefix without directories.")
    if not set(opts.shots.split(",")).issubset(views):
        cli.error("Use camera names from " + ", ".join(views))
    bpy.ops.wm.open_mainfile(filepath=str(opts.load.resolve()), load_ui=False, use_scripts=False)
    s = bpy.context.scene
    if opts.study:
        apply(opts.study)
    if opts.pose:
        changes = dict(pair.split("=", 1) for pair in opts.pose.split(","))
        setPose(bpy.data.objects[CONTROLS], **changes)
    expose(s, opts.shots, opts.out, opts.width, opts.samples)
