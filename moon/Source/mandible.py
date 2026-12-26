"""Check movement of the chin against the lower teeth in several head poses.

Only the rigid tip is measured. The mouths of the cheeks have compliant skin.
"""
from pathlib import Path
import sys, json
import bpy
import numpy as np

sys.path.insert(0,str(Path(__file__).resolve().parent))
from frame import F,QC
from validate import prop
from rig import RIG,CONTROLS,setPose

def test(path):
    bpy.ops.wm.open_mainfile(filepath=str(path.resolve()),load_ui=False,use_scripts=False)
    ctrl=bpy.data.objects[CONTROLS]
    setPose(ctrl,**{'Solid preview':True,'Snarl':0.})
    arm=bpy.data.objects[RIG]
    body=bpy.data.objects['Body']
    rest=prop(body.data.vertices,'co',3)
    x,y,z=F(rest*100).T
    # Interior of the chin behind the outer lip, away from the flexible corners.
    select=(x>4.32)&(np.abs(y)<1.52)&(z<-3.84)
    assert select.sum()>100
    basis=np.c_[rest[select],np.ones(select.sum())]
    graph=bpy.context.evaluated_depsgraph_get()
    report={'chin_sites':int(select.sum()),'poses':{}}
    for tag,height,yaw,opening in [('closed',.19,1.,0.),('parted',-.9,-37.,.28),
                                   ('warning',-.436,-11.8,.591),('open',.17,33.,1.)]:
        setPose(ctrl,**{'Jaw':opening,'Turn':yaw,'Carriage':height})
        graph.update()
        pb=arm.evaluated_get(graph).pose.bones['Jaw']
        target=np.asarray(pb.matrix @ pb.bone.matrix_local.inverted())
        actual=prop(body.evaluated_get(graph).data.vertices,'co',3)[select]
        displacement=np.linalg.norm(actual-(basis@target.T)[:,:3],axis=1)*1000.
        assert np.isfinite(displacement).all()
        row={name:round(float(val),5) for name,val in zip(
             ('median_delta_mm','p99_delta_mm','max_delta_mm'),np.percentile(displacement,[50,99,100]))}
        report['poses'][tag]=row
        print(tag,row,flush=True)
    return report

if __name__=='__main__':
    args=sys.argv[sys.argv.index('--')+1:]
    r=test(Path(args[0]))
    (QC/(args[1]+'-jaw.json')).write_text(json.dumps(r,indent=2)+'\n',encoding='utf8')
    assert all(p['p99_delta_mm']<.1 for p in r['poses'].values()),r
    print('The tip of the chin follows the mandible')
