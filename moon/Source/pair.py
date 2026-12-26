"""Append both assets into one photographic set. No keyframes or dependencies."""
from pathlib import Path
import sys, argparse
sys.path.insert(0,str(Path(__file__).resolve().parent))
from studio import stage, lightstage, QC, BASE, collection, node, point
from math import radians
from mathutils import Vector
from viewport import layout, solid
import bpy

def append(asset, prefix):
    with bpy.data.libraries.load(str(asset.resolve()),link=True,assets_only=True) as (data, imported):
        assert len(data.collections)==1, data.collections
        imported.collections=[data.collections[0]]
    animal=imported.collections[0]
    bpy.context.scene.collection.children.link(animal)
    bpy.context.view_layer.update()
    bpy.ops.object.make_local(type='ALL')
    animal=next(group for group in bpy.context.scene.collection.children if any(o.type=='ARMATURE' and o.name.startswith(prefix) for o in group.all_objects))
    # Each animal keeps its own transforms, root UVs, materials and drivers.
    assert not any(a.type in {"CAMERA","LIGHT"} for a in animal.all_objects)
    root=next(a for a in animal.all_objects if a.name.startswith(prefix) and 'Controls' in a.name)
    rig=next(a for a in animal.all_objects if a.type=="ARMATURE")
    assert rig.parent==root
    return animal,root,rig

def style(root,xyz,yaw,**properties):
    root.location=xyz
    root.rotation_euler[2]=radians(yaw)
    for key,value in properties.items():
        assert key in root, key
        root[key]=float(value) if isinstance(root[key],float) else value
    root.update_tag()
    bpy.context.view_layer.update()

def check(animal,ctrl,rig):
    graph=bpy.context.evaluated_depsgraph_get()
    meshes=[o for o in animal.all_objects if o.type=="MESH" and not o.hide_render]
    hairs=[o for o in animal.all_objects if o.type=="CURVES"]
    assert all(m.modifiers.get('Anatomy') and m.modifiers['Anatomy'].object==rig for m in meshes)
    assert all(h.data.surface in meshes for h in hairs)
    assert all(len(h.evaluated_get(graph).data.curves)==len(h.data.curves) for h in hairs)
    body=max(meshes,key=lambda ob:len(ob.data.vertices))
    points=[body.matrix_world@Vector(p) for p in body.evaluated_get(graph).bound_box]
    assert abs(min(p.z for p in points))<.004
    assert all(abs(s-1.)<1e-5 for s in ctrl.scale)
    print(ctrl.name,'body height cm',round(100*max(p.z for p in points),2),'bones',len(rig.data.bones),
        'curves',sum(len(h.data.curves) for h in hairs),flush=True)
    for a in (rig, *meshes):
        if not a.animation_data:continue
        for d in a.animation_data.drivers:
            assert d.driver.is_valid
            for v in d.driver.variables:
                assert v.targets[0].id==ctrl
    return body

def pair(args):
    scene=stage()
    scene.name="Field studies    •    At scale"
    lightstage(scene)
    # The cat set is scaled here for the combined height of both animals.
    for o in scene.objects:
        if o.type!='LIGHT':continue
        o.location=(o.location-Vector((-.014,0.,-.006)))/.352+Vector((.18,0.,0.))
        o.data.size/=.352
        o.data.size_y/=.352
        o.data.energy/=.1152
    # Low return from the same window gives the floor-level character a rim.
    def window(title,xyz,target,size,energy,col):
        data=bpy.data.lights.new(title,'AREA')
        data.shape='RECTANGLE'
        data.size,data.size_y=size
        data.energy=energy
        data.color=col
        rim=node(title,data,bpy.data.objects['North window'].users_collection[0])
        rim.location=xyz
        point(rim,Vector(target))
    window('Floor return',(1.48,.567,.633),(.899,.341,.24),(.44,.658),3.4,(1.,.917,.812))
    window('Low silver',(.417,.56,.842),(.867,.282,.22),(.27,.858),3.162,(.794,.875,1.))
    floor=bpy.data.objects['Shadow floor']
    for n in floor.data.materials[0].node_tree.nodes:
        if n.bl_idname=='ShaderNodeMapRange':
            n.inputs['From Max'].default_value=2.38
            n.inputs['To Min'].default_value=.348
    cat=append(args.cat,"Moon")
    wolf=append(args.wolf,"Wolf")
    style(wolf[1],(-.074,-.284,0.),24.2,**{'Carriage':.72,'Turn':-23.8,'Look sideways':-1.4,'Look up':.9,
        'Tilt':.912,'Pitch':-5.362,'Ears':.109,'Ear offset':.093,'Brush':.266,'Blink':.046,'Solid preview':False})
    style(cat[1],(.806,.308,0.),-38.31,**{'Carriage':.438,'Turn':35.21,'Look sideways':-3.61,'Pitch':2.697,'Look up':7.67,
        'Tilt':-2.164,'Twist ears':.179,'Ear offset':-.121,'Pupils':.398,'Tail swing':-.026,'Tail height':.362,
        'Tail curl':-.291,'Solid preview':False})
    body1=check(cat[0],cat[1],cat[2])
    body2=check(wolf[0],wolf[1],wolf[2])
    print('Append handles',[(lib.name,lib.users) for lib in bpy.data.libraries])
    assert body1!=body2 and all(o.library is None for o in scene.objects)
    assert all(d.library is None for pool in (bpy.data.node_groups,bpy.data.materials,bpy.data.meshes,
        bpy.data.armatures,bpy.data.shape_keys,bpy.data.hair_curves) for d in pool)
    print('Independent poses and surface links verified',flush=True)
    camera=collection('Studio    •    Scale')
    cam=bpy.data.cameras.new('Both')
    cam.sensor_fit='HORIZONTAL'
    cam.sensor_width=36
    cam.lens=93.61
    cam.clip_start=.05
    cam.clip_end=30.
    cam.display_size=.2
    ob=node('View  •  Both',cam,camera)
    ob.location=(4.176,.038, .588)
    point(ob,Vector((.327,.036,.431)))
    scene.camera=ob
    scene.render.resolution_x=args.width
    scene.render.resolution_y=round(args.width/1.192)
    scene.render.filepath='//AtScale.png'
    scene.cycles.samples=36 if args.save else args.samples
    scene.cycles.use_adaptive_sampling=scene.cycles.samples>=12
    if args.save:
        if args.save.exists():raise FileExistsError(args.save)
        for ctrl in (cat[1],wolf[1]):
            ctrl['Solid preview']=True
            ctrl.update_tag()
        bpy.context.view_layer.update()
        bpy.context.view_layer.objects.active=cat[1]
        cat[1].select_set(True)
        scene.world.color=(.037,.038,.04)
        scene.display.render_aa='8'
        solid(scene.display.shading)
        layout(scene,Vector((.327,.036,.431)),3.7,10.5)
        scene["Author"]="dhruv-sarda99"
        scene["Study"]="Natural size. Two independent animal rigs at unit scale."
        text=bpy.data.texts.new('READ ME  •  At scale')
        text.write("MOON  /  WINTER WOLF     •     Studio study\n\n"+
            "Both animals stand at their model sizes on the same floor.\n"
            "They use the Lite grooms and each has its own Controls object.\n"
            "Select Moon or Wolf controls and open Object Properties to pose.\n"
            "Switch Solid preview off for each animal for a Cycles viewport.\n"
            "F12 renders every strand in this file.\n\n"
            "The full-size comparison PNG uses the two Full grooms.\n"
            "© 2026 dhruv-sarda99. All rights reserved. Permission required.\n")
        text.cursor_set(0)
        scene.render.resolution_x=2100
        scene.render.resolution_y=round(2100/1.192)
        args.save.parent.mkdir(parents=True,exist_ok=True)
        bpy.ops.wm.save_as_mainfile(filepath=str(args.save.resolve()),compress=True)
        bpy.ops.wm.open_mainfile(filepath=str(args.save.resolve()),load_ui=False,use_scripts=False)
        scene=bpy.context.scene
        assert not len(bpy.data.libraries)
        assert not bpy.utils.blend_paths(absolute=False,packed=False)
        assert not any(t.use_module for t in bpy.data.texts)
        for datablocks in (bpy.data.objects,bpy.data.shape_keys,bpy.data.node_groups):
            for block in datablocks:
                if block.animation_data:
                    assert all(fc.driver.is_valid and fc.driver.is_simple_expression for fc in block.animation_data.drivers)
        assert len([o for o in scene.objects if o.type=='ARMATURE'])==2
        print('Self-contained pair verified after reload',flush=True)
    if args.samples>0:
        scene.render.resolution_x=args.width
        scene.render.resolution_y=round(args.width/1.192)
        scene.cycles.samples=args.samples
        scene.render.filepath=str(QC/(args.out+'.png'))
        bpy.ops.render.render(write_still=True)

if __name__=='__main__':
    cli=argparse.ArgumentParser(description=__doc__)
    cli.add_argument('--cat',type=Path,default=BASE.parent/'Moon-Lite.blend')
    cli.add_argument('--wolf',type=Path,default=BASE.parent.parent/'Wolf'/'Winter-Wolf-Lite.blend')
    cli.add_argument('--width',type=int,default=1200)
    cli.add_argument('--samples',type=int,default=16)
    cli.add_argument('--out',default='AtScale')
    cli.add_argument('--save',type=Path)
    args=cli.parse_args(sys.argv[sys.argv.index('--')+1:])
    if not args.out or Path(args.out).name!=args.out:cli.error("Use a prefix without directories")
    if args.width<32 or args.samples<0:cli.error("Check the sample count and dimensions")
    pair(args)
