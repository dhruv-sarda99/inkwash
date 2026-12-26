"""Evaluate isolated hind-paw placements in a freshly opened rig.

Each trial starts with the three other paws held on the ground. The targets
sample a bounded set of positions in the local frame of the rest foot.
Nothing is saved to the model, and no action or keyframe is created.
"""
from pathlib import Path
import sys, json, math
import bpy
import numpy as np
from mathutils import Vector
sys.path.insert(0,str(Path(__file__).resolve().parent))
from rig import CONTROLS, RIG, setPose
from validate import prop
from footprint import rear_angles, NAMES
from frame import QC

def evaluate(path):
    bpy.ops.wm.open_mainfile(filepath=str(path.resolve()),load_ui=True,use_scripts=False)
    scene=bpy.context.scene
    assert scene.camera and scene.camera.name.endswith('portrait')
    assert not bpy.data.libraries and not bpy.utils.blend_paths(absolute=False,packed=False)
    assert not bpy.data.actions
    ctrl=bpy.data.objects[CONTROLS]
    rig=bpy.data.objects[RIG]
    # The evaluated skin and pads are the same with the hair hidden.
    for ob in scene.objects:
        if ob.type=='CURVES':
            ob.hide_viewport=True
    setPose(ctrl,**{'Plant paws':True})
    graph=bpy.context.evaluated_depsgraph_get()
    def coords(name):
        return prop(bpy.data.objects[name].evaluated_get(graph).data.vertices,'co',3).astype(np.float64)
    def pads(label):
        return coords('Pads '+label.replace('Front','Fore').replace('Back','Hind'))
    def target(label):
        return bpy.data.objects['Paw  •  '+label]
    def update():
        bpy.context.view_layer.update()
        graph.update()
    update()
    fixed={k:pads(k) for k in NAMES}
    skin=coords('Body')
    edge_ids=prop(bpy.data.objects['Body'].data.edges,'vertices',2,'i')
    length=np.array([b.length for b in rig.data.bones])
    result={'edition':scene['Edition'],'trials':[]}
    for label in ('Back.R','Back.L'):
        t=target(label)
        rest=t.matrix_basis.copy()
        local=np.c_[fixed[label],np.ones(len(fixed[label]))]@np.linalg.inv(np.array(t.matrix_world)).T
        side=-1 if label.endswith('R') else 1
        # Track the visible skin around the thigh, stifle and hock, excluding the tail and paws.
        x,y,z=skin.T
        region=(x<-.052)&(x>-.179)&(side*y>.021)&(z>.048)&(z<.209)
        edges=edge_ids[region[edge_ids].all(axis=1)]
        def lengths(P):
            return np.linalg.norm(P[edges[:,0]]-P[edges[:,1]],axis=1)
        baseline=lengths(skin)
        assert len(edges)>500 and baseline.min()>1e-9
        for dx in (-35.,-10.,15.,40.):
            for dz,angle in ((0.,0.),(14.,8.),(26.,18.)):
                t.matrix_basis=rest.copy()
                t.location+=Vector((dx*.001,0.,dz*.001))
                t.rotation_euler[1]=math.radians(angle)
                update()
                arm=rig.evaluated_get(graph)
                maximum_stretch=float(np.max(np.abs(length-np.asarray([b.length for b in arm.pose.bones])))*1000.)
                actual=pads(label)
                target_points=(local@np.array(t.matrix_world).T)[:,:3]
                def error_mm(v,w):
                    return float(np.linalg.norm(v-w,axis=1).max()*1000.)
                slip=max(error_mm(pads(k),fixed[k]) for k in NAMES if k!=label)
                target_error=error_mm(actual,target_points)
                flex=rear_angles(arm,label)
                clearance=float(np.min(actual[:,2])*1000.)
                body=coords('Body')
                ratio=lengths(body)/baseline
                assert np.isfinite(ratio).all()
                row=dict(leg=label,forward_mm=dx,lift_mm=dz,angle_degrees=angle,
                         max_bone_stretch_mm=round(maximum_stretch,6),
                         max_support_pad_drift_mm=round(slip,6),max_tracking_error_mm=round(target_error,6),
                         sole_clearance_mm=round(clearance,4),knee_offset_mm=flex['knee']['forward_offset_mm'],
                         hock_offset_mm=flex['hock']['forward_offset_mm'],
                         skin_edge_ratio_p01_p99=[round(float(v),4) for v in np.percentile(ratio,[1,99])])
                result['trials'].append(row)
        t.matrix_basis=rest.copy()
        update()
    assert not bpy.data.actions
    return result

if __name__=='__main__':
    args=sys.argv[sys.argv.index('--')+1:]
    r=evaluate(Path(args[0]))
    rows=r['trials']
    for key in ['max_bone_stretch_mm','max_support_pad_drift_mm','max_tracking_error_mm','sole_clearance_mm','knee_offset_mm','hock_offset_mm']:
        values=[k[key] for k in rows]
        print(key,min(values),max(values),flush=True)
    (QC/(r['edition']+'-rear.json')).write_text(json.dumps(r,indent=2)+'\n',encoding='utf8')
    assert len(rows)==24
    for row in rows:
        assert row['max_bone_stretch_mm']<.012 and row['max_support_pad_drift_mm']<.05,row
        assert row['max_tracking_error_mm']<.35,row
        assert row['knee_offset_mm']>0>row['hock_offset_mm'],row
        assert row['sole_clearance_mm']>3. if row['lift_mm'] else abs(row['sole_clearance_mm'])<.09,row
    print('All 24 isolated hind-paw placements passed',flush=True)
