"""Assemble the self-contained Blender asset from an edition's generated data."""

import os
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT))
args = sys.argv[sys.argv.index("--") + 1 :]
edition, dst = args[:2]
if edition not in ("lite", "full"):
    raise ValueError(edition)
os.environ["WOLF_EDITION"] = edition

import bpy

from rig import pose
from studio import cameras, collection, lightstage, look, materials, sculpture, stage, winter
from viewport import adapt, prepare


def assemble():
    scene = stage()
    ma = materials()
    subject = collection("Winter wolf    •    Canis lupus")
    body = sculpture(subject, ma)
    arm = pose(subject, body)
    hair = winter(subject, body, ma)
    assert len(hair) == 5
    for ob in hair.values():
        ob.parent = arm.parent
    lightstage(scene)
    cameras(scene)
    look(scene, "portrait", 1600 if edition == "full" else 1024)
    bpy.data.objects["Shadow floor"].visible_camera = True
    scene.cycles.samples = 40 if edition == "full" else 24
    scene.render.filepath = "//Winter-Wolf.png"
    scene["Edition"] = edition
    scene["Author"] = "dhruv-sarda99"
    scene["Version"] = "1.0.0"
    prepare(scene)
    adapt(scene, 2 if edition == "lite" else 12, 0.000281 if edition == "lite" else 0.000486)
    manual = bpy.data.texts.new("READ ME  •  Winter Wolf")
    manual.write((ROOT / "handbook.txt").read_text(encoding="utf8"))
    manual.cursor_set(0)
    subject.asset_mark()
    meta = subject.asset_data
    meta.author = scene["Author"]
    meta.description = (
        "Grey wolf in winter coat. FK rig, paw targets, expression controls and native hair."
    )
    meta.copyright = "© 2026 dhruv-sarda99"
    meta.license = "All rights reserved. Permission required."
    for label in ("Wolf", "Animal", "Rigged", "Hair", edition):
        meta.tags.new(label)
    preview = Path(args[2]) if len(args) > 2 else ROOT.parent / "preview" / "portrait.jpg"
    if preview.is_file():
        with bpy.context.temp_override(id=subject):
            bpy.ops.ed.lib_id_load_custom_preview(filepath=str(preview.resolve()))
    bpy.context.view_layer.update()
    path = Path(dst).resolve()
    path.parent.mkdir(exist_ok=True, parents=True)
    print("Saving", edition, "to", path, flush=True)
    if path.exists():
        raise FileExistsError("Choose a new file or move the existing one before rebuilding.")
    bpy.ops.wm.save_as_mainfile(filepath=str(path), compress=True)
    print("Saved", path.stat().st_size, "bytes", flush=True)


if __name__ == "__main__":
    assemble()
