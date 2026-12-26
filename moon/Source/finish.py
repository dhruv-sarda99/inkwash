"""Assemble the self-contained Blender asset from an edition's generated data."""
import os
import sys
from pathlib import Path
ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT))
args = sys.argv[sys.argv.index("--")+1:]
edition, dst = args[:2]
if edition not in ("lite","full"):
    raise ValueError(edition)
os.environ["MOON_EDITION"] = "" if "scratch" in args[2:] else edition

import bpy
from studio import (stage, materials, collection, sculpture, velvet, lightstage,
                    cameras, look, views)
from rig import pose
from viewport import prepare, adapt

def assemble():
    scene = stage()
    ma = materials()
    subject = collection("Moon    •    Felis catus")
    body = sculpture(subject,ma)
    arm = pose(subject,body)
    hair = velvet(subject,body,ma)
    assert len(hair) == 5
    for ob in hair.values():
        ob.parent = arm.parent
    lightstage(scene)
    cameras(scene)
    look(scene, "portrait", 1600 if edition=="full" else 1024)
    bpy.data.objects["Shadow floor"].visible_camera = True
    scene.cycles.samples = 40 if edition=="full" else 24
    scene.render.filepath = "//Moon.png"
    scene["Edition"] = edition
    scene["Author"] = "dhruv-sarda99"
    scene["Version"] = "1.0.0"
    prepare(scene)
    adapt(scene, 2 if edition=="lite" else 12,
          .000112 if edition=="lite" else .000186)
    manual = bpy.data.texts.new("READ ME  •  Moon")
    manual.write((ROOT / "handbook.txt").read_text(encoding="utf8"))
    manual.cursor_set(0)
    subject.asset_mark()
    meta = subject.asset_data
    meta.author = scene["Author"]
    meta.description = "Domestic shorthair with a mackerel tabby coat, expressive eyes, four paw targets and an articulated tail."
    meta.copyright = "© 2026 dhruv-sarda99"
    meta.license = "All rights reserved. Permission required."
    for label in ("Cat","Animal","Rigged","Hair",edition):
        meta.tags.new(label)
    preview = Path(args[2]) if len(args)>2 else ROOT/"qc"/"portrait.png"
    if not preview.is_file():
        preview=ROOT.parent/"Previews"/"Portrait.png"
    if preview.is_file():
        with bpy.context.temp_override(id=subject):
            bpy.ops.ed.lib_id_load_custom_preview(filepath=str(preview.resolve()))
    bpy.context.view_layer.update()
    path = Path(dst).resolve()
    path.parent.mkdir(exist_ok=True, parents=True)
    print("Saving",edition,"to",path,flush=True)
    if path.exists():
        raise FileExistsError("Choose a new file or move the existing one before rebuilding.")
    bpy.ops.wm.save_as_mainfile(filepath=str(path),compress=True)
    print("Saved",path.stat().st_size,"bytes",flush=True)

if __name__ == "__main__":
    assemble()
