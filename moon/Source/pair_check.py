"""Reopen the paired file without allowing script execution and move one animal at a time."""
import json
from pathlib import Path
import sys
import bpy
import numpy as np
sys.path.insert(0,str(Path(__file__).resolve().parent))
from frame import QC
from validate import prop

def test(path):
    bpy.ops.wm.open_mainfile(filepath=str(path.resolve()),load_ui=True,use_scripts=False)
    s=bpy.context.scene
    assert s.camera and s.camera.name.endswith('Both')
    assert not bpy.data.libraries and not bpy.utils.blend_paths(absolute=False,packed=False)
    assert not bpy.data.actions
    arms={ob.name.split()[0]:ob for ob in s.objects if ob.type=='ARMATURE'}
    assert set(arms)=={'Moon','Wolf'}
    ctrl={name:arm.parent for name,arm in arms.items()}
    graph=bpy.context.evaluated_depsgraph_get()
    bodies={}
    report={}
    for name,arm in arms.items():
        meshes=[o for o in s.objects if o.type=='MESH' and o.modifiers.get('Anatomy') and o.modifiers['Anatomy'].object==arm]
        bodies[name]=max(meshes,key=lambda o:len(o.data.vertices))
        assert all(abs(float(v)-1.)<1e-6 for v in ctrl[name].scale)
        hair=[o for o in s.objects if o.type=='CURVES' and o.data.surface in meshes]
        assert hair and set(h.data.surface for h in hair).issubset(set(meshes))
        report[name]={'bones':len(arm.data.bones),'curves':sum(len(h.data.curves) for h in hair)}
    assert report['Moon']['bones']==58 and report['Wolf']['bones']==49
    assert report['Moon']['curves']==245086 and report['Wolf']['curves']==177794
    def sample(name):
        evaluated=bodies[name].evaluated_get(graph)
        vertices=prop(evaluated.data.vertices,'co',3)
        world=np.asarray(evaluated.matrix_world)
        return vertices@world[:3,:3].T+world[:3,3]
    def movement(a,b):
        return round(float(np.linalg.norm(a-b,axis=1).max()*1000),6)
    def turn(ob,degrees):
        ob['Turn']=degrees
        ob.update_tag()
        bpy.context.view_layer.update()
        graph.update()
    for key,other in [('Moon','Wolf'),('Wolf','Moon')]:
        start=sample(key)
        still=sample(other)
        yaw=float(ctrl[key]['Turn'])
        turn(ctrl[key],yaw+(-20. if yaw>0 else 20.))
        own=movement(start,sample(key))
        untouched=movement(still,sample(other))
        turn(ctrl[key],yaw)
        back=movement(start,sample(key))
        assert own>5 and untouched<.01 and back<.01,(own,untouched,back)
        report[key].update(turn_displacement_mm=own,partner_movement_mm=untouched,
                           return_error_mm=back,body_height_cm=round(float(start[:,2].max())*100,2))
        print(key,report[key],flush=True)
    return report

if __name__=='__main__':
    r=test(Path(sys.argv[sys.argv.index('--')+1]))
    (QC/'pair.json').write_text(json.dumps(r,indent=2)+'\n',encoding='utf8')
    print("Both animals can be posed independently after reopening the scene.")
