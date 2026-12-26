"""Distribution tests in a new factory scene using Blender's own append."""
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parent))
from studio import *
from rig import RIG,CONTROLS,setPose
import time
args=sys.argv[sys.argv.index('--')+1:]
source=Path(args[0]).resolve()
s=stage()
with bpy.data.libraries.load(str(source),link=False,assets_only=True) as (lib,objs):
    print("Assets",lib.collections,flush=True)
    assert len(lib.collections)==1
    objs.collections=[lib.collections[0]]
c=objs.collections[0]
s.collection.children.link(c)
bpy.context.view_layer.update()
print("Model",len(c.all_objects),"objects. Preview",tuple(c.preview.image_size) if c.preview else None,flush=True)
assert len(c.all_objects)>49
assert not [o.name for o in c.all_objects if o.type in ('LIGHT','CAMERA')]
ctrl=bpy.data.objects[CONTROLS]
for turn in (-19.,39.,0.):
    t=time.perf_counter()
    setPose(ctrl,Turn=turn)
    print("Repose",turn,round(time.perf_counter()-t,3),flush=True)
setPose(ctrl,**{'Solid preview':0,'Jaw':.39,'Snarl':.834,'Blink':.51,'Plant paws':True})
graph=bpy.context.evaluated_depsgraph_get()
for o in c.all_objects:
    if o.type=='CURVES':
        assert len(o.evaluated_get(graph).data.curves)==len(o.data.curves)
        assert o.data.surface.name in ('Body','Eyelid.L','Eyelid.R')
for dat in (bpy.data.objects,bpy.data.node_groups,bpy.data.shape_keys):
    for ob in dat:
        if ob.animation_data:
            for d in ob.animation_data.drivers:assert d.driver.is_valid
print("Library users",[(l.name,l.users) for l in bpy.data.libraries],flush=True)
assert not any(o.library for o in c.all_objects)
testfile=str(CACHE/('check_'+args[1]+'.blend'))
bpy.ops.wm.save_as_mainfile(filepath=testfile,compress=True)
bpy.ops.wm.open_mainfile(filepath=testfile,load_ui=False,use_scripts=False)
print("Persisted library users",[(l.name,l.users) for l in bpy.data.libraries],flush=True)
print("Internal file names",list(set(bpy.utils.blend_paths(absolute=False,packed=False)))[:5],flush=True)
assert not len(bpy.data.libraries)
assert not any(a.library or a.override_library for a in bpy.context.scene.objects)
assert not [a for a in bpy.data.images if a.source=='FILE' and a.filepath and not a.packed_file]
assert {o.name for o in bpy.context.scene.objects}>={RIG,CONTROLS,'Banded mantle','Body'}
setPose(bpy.data.objects[CONTROLS],Turn=-19.)
print("APPEND PASSED",flush=True)
bpy.ops.wm.open_mainfile(filepath=str(source),load_ui=True,use_scripts=False)
s=bpy.context.scene
print("UI",bpy.context.workspace.name)
for area in bpy.context.screen.areas:
    if area.type=='VIEW_3D':
        sp=area.spaces.active
        print('Opens',sp.shading.type,sp.shading.color_type,sp.region_3d.view_perspective,sp.camera.name)
        assert sp.shading.color_type=='VERTEX' and sp.region_3d.view_perspective=='CAMERA'
for tree in bpy.data.node_groups:
    for n in tree.nodes:
        if n.bl_idname=='GeometryNodeIsViewport':
            for edge in list(n.outputs[0].links):
                socket=edge.to_socket
                tree.links.remove(edge)
                socket.default_value=True
s.render.engine='BLENDER_WORKBENCH'
s.view_settings.view_transform='Standard'
s.view_settings.look='None'
s.view_settings.exposure=0.
look(s,'portrait',640)
s.render.filepath=str(QC/(args[1]+'.png'))
bpy.ops.render.render(write_still=True)
