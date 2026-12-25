"""Solid viewport proxy. Cycles F12 always receives the original groom."""

import bpy
import numpy as np
from mathutils import Vector

from frame import HP
from rig import CONTROLS, drive
from studio import U, attr, block, node


def presentation(tree, ctrl, x, y):
    n, l = tree.nodes, tree.links
    flag = block(n, "GeometryNodeIsViewport", x, y)
    value = block(n, "ShaderNodeValue", x, y - 143, "Solid preview")
    value.outputs[0].default_value = 1.0
    drive(ctrl, value.outputs[0], "default_value", None, "a", ["Solid preview"])
    both = block(n, "FunctionNodeBooleanMath", x + 226, y)
    both.operation = "AND"
    l.new(flag.outputs[0], both.inputs[0])
    l.new(value.outputs[0], both.inputs[1])
    return both.outputs[0]


def solid(s):
    s.light = "STUDIO"
    s.studio_light = "paint.sl"
    s.color_type = "VERTEX"
    s.show_cavity = False
    s.show_specular_highlight = False
    s.show_shadows = False
    s.background_type = "WORLD"


def prepare(s):
    s.display.render_aa = "8"
    s.world.color = (0.037, 0.038, 0.04)
    solid(s.display.shading)
    # Keep the corneas transparent to Workbench, which lacks optical shaders.
    # They reappear for Cycles, or when the user turns the preview off.
    ctrl = bpy.data.objects[CONTROLS]
    ctrl["Solid preview"] = True
    ctrl.id_properties_ui("Solid preview").update(
        default=True,
        description="A coloured proxy for Solid mode. Turn off for the live Cycles viewport. F12 always renders all strands.",
    )
    glass = bpy.data.node_groups.new("Optical film  •  Cycles only", "GeometryNodeTree")
    glass.interface.new_socket(name="Geometry", in_out="INPUT", socket_type="NodeSocketGeometry")
    glass.interface.new_socket(name="Geometry", in_out="OUTPUT", socket_type="NodeSocketGeometry")
    left = block(glass.nodes, "NodeGroupInput", -311, 48)
    right = block(glass.nodes, "NodeGroupOutput", 384, 93)
    gate = block(glass.nodes, "GeometryNodeSwitch", 124, 88, "Skip the lens in Solid")
    gate.input_type = "GEOMETRY"
    glass.links.new(presentation(glass, ctrl, -322, 374), gate.inputs[0])
    glass.links.new(left.outputs[0], gate.inputs[1])
    glass.links.new(gate.outputs[0], right.inputs[0])
    for o in s.objects:
        if o.name.startswith("Cornea"):
            o.modifiers.new("Optical preview", "NODES").node_group = glass
    for screen in bpy.data.screens:
        for area in screen.areas:
            # A factory Shading workspace can remember the local Documents
            # directory. Store only a path relative to the shared project.
            for pane in area.spaces:
                if pane.type == "FILE_BROWSER" and pane.params:
                    pane.params.directory = b"/" * 1023
                    pane.params.directory = b"//"
            sp = area.spaces.active
            if area.type == "VIEW_3D" and screen == bpy.context.screen:
                sp.shading.type = "SOLID"
                solid(sp.shading)
                sp.overlay.show_overlays = False
                region = sp.region_3d
                region.view_rotation = s.camera.rotation_euler.to_quaternion()
                region.view_distance = 1.59
                region.view_location = Vector(HP(10, 0, 3.97) * U)
                region.view_perspective = "CAMERA"
                region.view_camera_zoom = 12.5
                sp.clip_start = 0.002
                sp.clip_end = 100.0
                sp.camera = s.camera
            elif area.type == "PROPERTIES" and screen == bpy.context.screen:
                sp.context = "OBJECT"


def adapt(s, split, radius):
    """Subsample before deformation. Store one preview colour per strand."""
    ctrl = bpy.data.objects[CONTROLS]
    for o in s.objects:
        if o.type == "CURVES":
            d = o.data
            # Name a display subset using the original order of groomed fibres.
            sel = np.arange(len(d.curves))
            if len(sel) > 10000:
                sel = sel % int(split)
            elif len(sel) < 150:
                sel = sel * 0
            else:
                sel = sel % 2
            attr(d, "Detail", "FLOAT", "CURVE", sel)
            if len(sel) < 10000:
                attr(d, "Fine", "FLOAT", "CURVE", np.ones(len(sel), "f"))
            colors = np.zeros((len(d.curves), 4), "f")
            d.attributes["Winter"].data.foreach_get("color", colors.ravel())
            skin = d.surface.data
            if "Pigment" in skin.attributes and len(d.curves) > 150:
                rgb = np.empty((len(skin.vertices), 4), "f")
                skin.attributes["Pigment"].data.foreach_get("color", rgb.ravel())
                uv = np.empty((len(d.curves), 2), "f")
                d.attributes["surface_uv_coordinate"].data.foreach_get("vector", uv.ravel())
                which = (uv * 1000).astype("i")
                ids = which[:, 0] + 1000 * which[:, 1]
                corners = np.empty(len(skin.loops), "i")
                skin.loops.foreach_get("vertex_index", corners)
                color = rgb[corners[4 * ids]]
                colors[:, :3] = 0.22 * colors[:, :3] + 0.78 * color[:, :3]
            colors[:, :3] = np.clip(np.power(colors[:, :3], 0.936) * 0.95, 0.002, 0.94)
            attr(d, "Preview", "BYTE_COLOR", "CURVE", colors)
    tree = bpy.data.node_groups.get("Root binding  •  deform with skin")
    n = tree.nodes
    l = tree.links
    to = next(a for a in n if a.type == "GROUP_OUTPUT")
    de = next(a for a in n if a.bl_idname == "GeometryNodeDeformCurvesOnSurface")
    to.location = (1783, 281)
    for line in list(to.inputs[0].links):
        l.remove(line)

    def prop(key, x, y, ty="FLOAT"):
        a = block(n, "GeometryNodeInputNamedAttribute", x, y)
        a.data_type = ty
        a.inputs["Name"].default_value = key
        return a.outputs[0]

    delete = block(n, "GeometryNodeDeleteGeometry", 321, -136, "Reduced density")
    delete.domain = "CURVE"
    input_node = next(a for a in n if a.type == "GROUP_INPUT")
    warp = block(n, "GeometryNodeDeformCurvesOnSurface", 503, -145, "Follow pose in Solid")
    l.new(input_node.outputs[0], delete.inputs[0])
    l.new(delete.outputs[0], warp.inputs[0])
    l.new(prop("Detail", 141, -354), delete.inputs["Selection"])
    rt = block(n, "GeometryNodeInputRadius", 277, -624)
    val = block(n, "ShaderNodeMath", 467, -568)
    size = block(n, "GeometryNodeSwitch", 260, -806, "Fine whiskers and lashes")
    size.input_type = "FLOAT"
    size.inputs[1].default_value = radius / 0.00011
    size.inputs[2].default_value = 1.511
    l.new(prop("Fine", 42, -843), size.inputs[0])
    val.operation = "MULTIPLY"
    l.new(size.outputs[0], val.inputs[1])
    l.new(rt.outputs[0], val.inputs[0])
    rs = block(n, "GeometryNodeCurveSplineType", 679, -161)
    rs.spline_type = "POLY"
    l.new(warp.outputs[0], rs.inputs[0])
    shape = block(n, "GeometryNodeCurvePrimitiveCircle", 677, -386)
    shape.inputs["Resolution"].default_value = 3
    shape.inputs["Radius"].default_value = 1.0
    conv = block(n, "GeometryNodeCurveToMesh", 878, -149)
    l.new(rs.outputs[0], conv.inputs[0])
    l.new(shape.outputs[0], conv.inputs[1])
    l.new(val.outputs[0], conv.inputs["Scale"])
    col = block(n, "GeometryNodeStoreNamedAttribute", 1131, -95)
    col.domain = "POINT"
    col.data_type = "FLOAT_COLOR"
    col.inputs["Name"].default_value = "Pigment"
    l.new(prop("Preview", 887, -389, "FLOAT_COLOR"), col.inputs["Value"])
    l.new(conv.outputs[0], col.inputs[0])
    # Join a colour-bearing seed to inherit an active workbench colour.
    seed = bpy.data.meshes.new("Solid colour swatch")
    seed.from_pydata([(0, 0, 0.5)], [], [])
    att = attr(seed, "Pigment", "FLOAT_COLOR", "POINT", np.ones((1, 4), "f"))
    seed.color_attributes.active_color = att
    target = node("Groom preview palette", seed, bpy.data.objects["Body"].users_collection[0])
    target.hide_render = True
    target.hide_set(True)
    src = block(n, "GeometryNodeObjectInfo", 1047, -586)
    src.inputs[0].default_value = target
    join = block(n, "GeometryNodeJoinGeometry", 1352, -131)
    l.new(col.outputs[0], join.inputs[0])
    l.new(src.outputs["Geometry"], join.inputs[0])
    flag = presentation(tree, ctrl, 791, 566)
    sw = block(n, "GeometryNodeSwitch", 1480, 329, "Preview or full groom")
    sw.input_type = "GEOMETRY"
    l.new(flag, sw.inputs[0])
    l.new(de.outputs[0], sw.inputs[1])
    l.new(join.outputs[0], sw.inputs[2])
    l.new(sw.outputs[0], to.inputs[0])
