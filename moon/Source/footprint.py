"""Check every toe pad and planted leg against its requested transform, in mm."""
import bpy, sys, json
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from validate import prop
from frame import *
from poses import apply
from rig import RIG,CONTROLS, setPose
NAMES=['Front.R','Front.L','Back.R','Back.L']
def rear_angles(arm,leg):
    """Signed bend of each rear joint as seen in profile, plus its internal angle."""
    def joint(bone):
        ob=arm.pose.bones[leg+'.'+bone]
        return np.array(ob.head,dtype=float),np.array(ob.tail,dtype=float)
    hip,knee=joint('Upper')
    _,hock=joint('Lower')
    _,heel=joint('Hock')
    def measure(a,p,b):
        v,w=a-p,b-p
        angle=np.degrees(np.arctan2(np.linalg.norm(np.cross(v,w)),np.dot(v,w)))
        chord=b-a
        offset=(v[0]*chord[2]-v[2]*chord[0])/np.hypot(chord[0],chord[2])
        return {"angle_degrees":round(float(angle),3),"forward_offset_mm":round(float(offset*1000),4)}
    return {"knee":measure(hip,knee,hock),"hock":measure(knee,hock,heel)}
def test(path,names):
    bpy.ops.wm.open_mainfile(filepath=str(path.resolve()),load_ui=False,use_scripts=False)
    ctrl=bpy.data.objects[CONTROLS]
    rig=bpy.data.objects[RIG]
    setPose(ctrl,**{'Solid preview':False})
    act=bpy.context.evaluated_depsgraph_get()
    def update():bpy.context.view_layer.update();act.update()
    def coords(key):
        ob=bpy.data.objects[key].evaluated_get(act)
        return prop(ob.data.vertices,'co',3)
    def key(k):return k.replace('Front','Fore').replace('Back','Hind')
    def pad(k):return coords('Pads '+key(k))
    def target(k):return bpy.data.objects['Paw  •  '+k]
    def matrix(k):return np.asarray(target(k).matrix_world.copy())
    def restore():
        for k,mat in goals.items():target(k).matrix_basis=mat.copy()
        for bone,m in bones.items():rig.pose.bones[bone].matrix_basis=m.copy()
        setPose(ctrl,**baseline)
        update()
    update()
    baseline={k:ctrl[k] for k in ctrl.keys()}
    bones={bone.name:bone.matrix_basis.copy() for bone in rig.pose.bones}
    goals={k:target(k).matrix_basis.copy() for k in NAMES}
    initial={k:np.c_[pad(k),np.ones(len(pad(k)))]@np.linalg.inv(matrix(k)).T for k in NAMES}
    update()
    neutral=coords('Body')
    below=neutral[:,2]<.038
    setPose(ctrl,**{'Turn':-47.,'Pitch':-13.,'Jaw':.87,'Snarl':.91,'Carriage':-.61,'Ears':.91,'Tail curl':.62,'Tail height':.213,'Tail swing':-.33})
    update()
    skin=coords('Body')
    cross=float(np.linalg.norm((skin[below]-neutral[below])*1000,axis=1).max())
    print('Isolated paw skin, motion from head and tail controls',round(cross,5),'mm',flush=True)
    assert cross<.02, 'Unwanted bone influence on foot mesh'
    result={}
    for name in names:
        restore()
        apply(name)
        update()
        parts={}
        for k in NAMES:
            current=pad(k)
            expected=(initial[k]@matrix(k).T)[:,:3]
            skin_delta=np.linalg.norm(current-expected,axis=1).max()*1000
            parts[k]=dict(floor_mm=round(float(current[:,2].min()*1000),4),
                          max_error_mm=round(float(skin_delta),5))
        arm=rig.evaluated_get(act)
        bone_diff=max(abs(x.length-rig.data.bones[x.name].length) for x in arm.pose.bones)
        body=coords('Body')
        result[name]=dict(feet=parts,paw_skin_crosstalk_mm=round(cross,6),max_stretch_mm=round(bone_diff*1000,5),body_above_floor_mm=round(float(body[:,2].min()*1000),4))
        result[name]['bend']={leg:rear_angles(arm,leg) for leg in NAMES[-2:]}
        print(name,'pads',list(p['floor_mm'] for p in parts.values()),'errors',list(p['max_error_mm'] for p in parts.values()),'bone',result[name]['max_stretch_mm'],flush=True)
    return result
if __name__=='__main__':
    args=sys.argv[sys.argv.index('--')+1:]
    source=Path(args[0])
    names=args[1:] or ['standing','stride','reach','step','transfer','transfer_left']
    data=test(source,names)
    (QC/(source.stem+'-paws.json')).write_text(json.dumps(data,indent=2)+'\n',encoding='utf-8')
    for name,row in data.items():
        assert row['max_stretch_mm']<.012,(name,row)
        assert row['body_above_floor_mm']>-.119,(name,row)
        for label,p in row['feet'].items():
            assert p['max_error_mm']<.35,(name,label,p)
        assert sum(abs(p['floor_mm'])<.09 for p in row['feet'].values()) >=3,(name,row)
        if name in ('transfer','transfer_left'):
            up='Back.R' if name=='transfer' else 'Back.L'
            assert row['feet'][up]['floor_mm']>5,(name,row)
        for leg,joint in row['bend'].items():
            assert joint['knee']['forward_offset_mm']>0,(name,leg,joint)
            assert joint['hock']['forward_offset_mm']<0,(name,leg,joint)
    print('Foot placement verified')
