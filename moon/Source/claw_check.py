"""Geometric checks for each visible claw in the neutral load pose."""
from pathlib import Path
import sys, json
import bpy
from mathutils import Vector
from mathutils.bvhtree import BVHTree
sys.path.insert(0,str(Path(__file__).resolve().parent))
from frame import *
from rig import CONTROLS,setPose
from validate import prop

def inspect(path,tag):
    bpy.ops.wm.open_mainfile(filepath=str(path.resolve()),load_ui=False,use_scripts=False)
    ctrl=bpy.data.objects[CONTROLS]
    setPose(ctrl,**{'Solid preview':False})
    graph=bpy.context.evaluated_depsgraph_get()
    graph.update()
    skin=BVHTree.FromObject(bpy.data.objects['Body'],graph)
    def distance(q):
        v=Vector(q)
        point,normal,index,delta=skin.find_nearest(v)
        return delta*1000.*(-1. if (v-point).dot(normal)<0. else 1.)
    report={}
    for deployed in (0.,1.):
        setPose(ctrl,Claws=deployed)
        graph.update()
        state='extended' if deployed else 'sheathed'
        report[state]={}
        for front in (True,False):
            for sign in (-1,1):
                leg=('Fore' if front else 'Hind')+side(sign)
                part=bpy.data.objects['Claws '+leg].evaluated_get(graph)
                data=prop(part.data.vertices,'co',3).reshape(4,21,17,3)
                centerline=data.mean(axis=2)
                values=[]
                for digit in range(4):
                    p,axis,l=toe(front,sign,digit)
                    point=centerline[digit]
                    heading=np.degrees(np.arctan2(*(point[-1]-point[0])[1::-1]))
                    dist=[distance(v) for v in data[digit].reshape(-1,3)]
                    values.append(dict(error_deg=round(float(heading-axis),3),
                        tip_mm=round(distance(point[-1]),4),
                        root_mm=round(distance(point[0]),4),
                        max_outside_mm=round(max(dist),4),
                        low_mm=round(float(data[digit,:,:,2].min()*1000.),4)))
                report[state][leg]=values
                print(state,leg,'tip',[v['tip_mm'] for v in values], 'axis',[v['error_deg'] for v in values],
                      'worst protrusion',max(v['max_outside_mm'] for v in values),flush=True)
    (QC/(tag+'-claws.json')).write_text(json.dumps(report,indent=2)+'\n',encoding='utf8')
    for leg,values in report['extended'].items():
        assert all(v['root_mm']<0. and v['tip_mm']>0. and abs(v['error_deg'])<.35 and v['low_mm']>0. for v in values), (leg,values)
    for leg,values in report['sheathed'].items():
        assert all(v['max_outside_mm']<=0. for v in values), (leg,values)
    print('Claw roots, axes, sheaths and floor passed')
if __name__=='__main__':
    args=sys.argv[sys.argv.index('--')+1:]
    inspect(Path(args[0]),args[1])
