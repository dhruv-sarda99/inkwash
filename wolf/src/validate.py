"""Load the finished native model with scripts disabled. Verify skin, controls and groom."""

import json
import sys
from pathlib import Path

import bpy
import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
from frame import QC, norm
from rig import CONTROLS, RIG, setPose


def prop(data, item, count, kind="f"):
    a = np.empty((len(data), count), kind)
    data.foreach_get(item, a.ravel())
    return a


def gauge(s, ctrl, rig, states):
    obj = bpy.data.objects["Body"]
    m = obj.data
    raw = prop(m.vertices, "co", 3)
    edges = prop(m.edges, "vertices", 2, "i")
    labels = rig.pose.bones
    rest = np.array([b.length for b in rig.data.bones])
    result = {
        "mesh_quads": len(m.polygons),
        "mesh_vertices": len(m.vertices),
        "euler": len(m.vertices) + len(m.polygons) - len(m.edges),
        "rig_bones": len(labels),
        "native_hair_curves": sum(len(o.data.curves) for o in s.objects if o.type == "CURVES"),
        "cameras": [a.name for a in s.objects if a.type == "CAMERA"],
        "has_linked_files": bool(len(bpy.data.libraries)),
        "unpacked_images": [
            i.name for i in bpy.data.images if i.source == "FILE" and not i.packed_file and i.filepath
        ],
        "tests": {},
    }
    assert np.isfinite(raw).all() and result["euler"] == 2
    use = np.bincount(prop(m.loops, "edge_index", 1, "i").reshape(-1), minlength=len(edges))
    result["boundary_or_nonmanifold_edges"] = int((use != 2).sum())
    assert result["boundary_or_nonmanifold_edges"] == 0
    assert np.all(prop(m.polygons, "loop_total", 1, "i") == 4)
    assert result["rig_bones"] == 49 and result["native_hair_curves"] > 120000
    assert len(bpy.data.texts) == 1 and not bpy.data.texts[0].use_module
    assert not bpy.utils.blend_paths(absolute=False, packed=False), "Unexpected external dependencies"
    assert s.render.engine == "CYCLES" and s.camera.name.endswith("portrait")
    assert s["Edition"] in ("lite", "full")
    assert s["Author"] == "dhruv-sarda99"
    result["edition"] = s["Edition"]
    result["version"] = s["Version"]
    print("Skin", len(raw), len(edges), "fibres", result["native_hair_curves"], flush=True)
    sizes = norm(raw[edges[:, 0]] - raw[edges[:, 1]])
    baseline = {k: v for k, v in ctrl.items() if not k.startswith("_")}
    for st, setting in states.items():
        for key, val in baseline.items():
            ctrl[key] = val
        setPose(ctrl, **setting)
        graph = bpy.context.evaluated_depsgraph_get()
        graph.update()
        arm = rig.evaluated_get(graph)
        posed = np.array([b.length for b in arm.pose.bones])
        position = prop(obj.evaluated_get(graph).data.vertices, "co", 3)
        sizes2 = norm(position[edges[:, 0]] - position[edges[:, 1]])
        ratio = sizes2 / np.maximum(sizes, 1.0e-6)
        delta = sizes2 - sizes
        record = {
            "max_bone_delta_mm": round(np.max(abs(posed - rest)) * 1000, 6),
            "skin_above_ground_mm": round(float(position[:, 2].min() * 1000), 4),
            "skin_max_extension_mm": round(float(delta.max() * 1000), 4),
            "skin_p999_ratio": round(float(np.percentile(ratio, 99.9)), 4),
            "fibres": {},
        }
        print(
            st,
            record,
            "max edge",
            np.round(raw[edges[delta.argmax()][0]] * 100, 3),
            "snout",
            np.round(np.asarray(arm.pose.bones["Skull"].tail) * 100, 2),
            flush=True,
        )
        assert np.isfinite(position).all() and record["max_bone_delta_mm"] < 0.01
        for h in s.objects:
            if h.type != "CURVES":
                continue
            data = h.evaluated_get(graph).data
            skin = h.data.surface.evaluated_get(graph)
            if skin.name == "Body":
                P = position
            else:
                P = prop(skin.data.vertices, "co", 3)
            f = prop(skin.data.loops, "vertex_index", 1, "i").reshape(-1, 4)
            N = len(h.data.curves)
            assert len(data.curves) == N, (len(data.curves), N)
            obUV = prop(h.data.attributes["surface_uv_coordinate"].data, "vector", 2) * 1000.0
            tile = obUV.astype("i")
            u, v = ((obUV - tile - 0.08) / 0.84).T
            ids = tile[:, 0] + 1000 * tile[:, 1]
            uvmin = np.minimum(u, v)
            w = np.stack([1.0 - np.maximum(u, v), u - uvmin, uvmin, v - uvmin], axis=1)
            base = (P[f[ids]] * w[:, :, None]).sum(axis=1)
            points = prop(data.position_data, "vector", 3)
            assert np.isfinite(points).all()
            first = points.reshape(N, -1, 3)[:, 0]
            err = norm(base - first) * 1000
            capture = dict(
                number=N,
                p99_attachment_mm=round(float(np.percentile(err, 99)), 5),
                max_attachment_mm=round(float(err.max()), 5),
                over_half_mm=int((err > 0.5).sum()),
            )
            assert capture["max_attachment_mm"] < 1.0, (h.name, capture)
            record["fibres"][h.name] = capture
            print(h.name, capture, flush=True)
        result["tests"][st] = record
    for key, val in baseline.items():
        ctrl[key] = val
    setPose(ctrl)
    result["contact_tests"] = contact(ctrl, rig)
    count = 0
    for objects in (bpy.data.objects, bpy.data.node_groups, bpy.data.shape_keys):
        for ob in objects:
            if ob.animation_data:
                for fc in ob.animation_data.drivers:
                    assert fc.driver.is_valid and fc.driver.is_simple_expression, (
                        ob.name,
                        fc.data_path,
                    )
                    count += 1
    result["simple_drivers"] = count
    assert count > 30
    assert not result["has_linked_files"] and not result["unpacked_images"]
    return result


def contact(ctrl, rig):
    from mathutils import Vector

    graph = bpy.context.evaluated_depsgraph_get()
    labels = ["Front.R", "Front.L", "Back.R", "Back.L"]

    def pads():
        graph.update()
        arm = rig.evaluated_get(graph)
        values = []
        for label in labels:
            part = label.replace("Front", "Fore").replace("Back", "Hind")
            foot = arm.pose.bones[label + ".Paw"]
            mat = bpy.data.objects["Pads " + part].evaluated_get(graph).data
            values.append(np.vstack([foot.head[:], foot.tail[:], prop(mat.vertices, "co", 3)]))
        return values

    def diff():
        return [p - q for p, q in zip(pads(), base)]

    def limit(d):
        return float(np.max(np.abs(d)) * 1000)

    base = pads()
    setPose(ctrl, **{"Plant paws": 1})
    bind = limit(np.vstack(diff()))
    hip = rig.pose.bones["Pelvis"]
    matrix = hip.matrix.copy()
    matrix.translation += Vector((0.031, 0.0, -0.047))
    hip.matrix = matrix
    bpy.context.view_layer.update()
    planted = limit(np.vstack(diff()))
    target = bpy.data.objects["Paw  •  Front.R"]
    displacement = np.array([0.078, 0.0, 0.077])
    target.location += Vector(displacement)
    bpy.context.view_layer.update()
    delta = diff()
    lifted = limit(delta[0] - displacement)
    others = limit(np.vstack(delta[1:]))
    results = {
        key: round(error, 6)
        for key, error in (
            ("engage_max_mm", bind),
            ("weight_shift_max_mm", planted),
            ("lift_tracking_max_mm", lifted),
            ("three_fixed_max_mm", others),
        )
    }
    print("Contact errors", results, flush=True)
    assert bind < 0.01 and planted < 0.01 and lifted < 0.25 and others < 0.01, results
    return results


if __name__ == "__main__":
    args = sys.argv[sys.argv.index("--") + 1 :]
    bpy.ops.wm.open_mainfile(filepath=str(Path(args[0]).resolve()), load_ui=True, use_scripts=False)
    s = bpy.context.scene
    ctrl = bpy.data.objects[CONTROLS]
    assert bpy.context.active_object == ctrl and ctrl["Solid preview"]
    graph = bpy.context.evaluated_depsgraph_get()
    lens = bpy.data.objects["Cornea.L"]
    assert len(lens.evaluated_get(graph).data.vertices) == 0
    setPose(ctrl, **{"Solid preview": 0})
    assert len(lens.evaluated_get(graph).data.vertices) == len(lens.data.vertices) > 0
    states = {
        "neutral": {},
        "turned": {
            "Turn": 32.0,
            "Carriage": 1.128,
            "Jaw": 0.32,
            "Snarl": 0.751,
            "Ears": 0.633,
            "Brush": -0.58,
            "Tilt": 6.8,
        },
        "open": {
            "Turn": -24.0,
            "Carriage": 0.1,
            "Jaw": 0.927,
            "Snarl": 1.0,
            "Ears": 0.954,
            "Brush": 0.924,
            "Pitch": -5.92,
            "Tilt": -5.49,
        },
        "blink": {"Blink": 1.0, "Turn": -52.0, "Ears": 0.11, "Ear offset": 0.2, "Look sideways": -9.1},
    }
    rep = gauge(s, ctrl, bpy.data.objects[RIG], states)
    (QC / (args[1] + ".json")).write_text(json.dumps(rep, indent=2), encoding="utf8")
    print("PASS", rep["edition"], rep["simple_drivers"], "simple drivers", flush=True)
