"""One poseable skeleton and a small set of non-scripted expression controls.
All drivers use native simple expressions so the file works with auto-run off.
"""
from skeleton import *
import bpy
from mathutils import Vector,Matrix
from studio import U,collection,node
CONTROLS='Moon    •    Controls'
RIG='Moon    •    Armature'
values=[
('Carriage',.198,-1.,1.41,'Raise the neck while keeping the gaze level.'),
('Turn',1.472,-52.,52.,'Head turn in degrees. Positive faces the animal’s left.'),
('Pitch',-5.343,-22.,24.,'Raise the nose in degrees.'),
('Tilt',-.631,-16.,16.,'Tilt the head in degrees.'),
('Ears',.036,0.,1.,'Sweep both ears toward the back.'),
('Jaw',0.,0.,1.,'Open the mandible from a closed mouth to a warning gape.'),
('Snarl',0.,0.,1.,'Raise the upper lip and wrinkle the bridge. Best with the jaw open.'),
('Look sideways',-1.59,-14.,14.,'Horizontal eye movement in degrees.'),
('Look up',9.32,-11.,17.,'Vertical eye movement in degrees.'),
('Blink',.103,0.,1.,'Close both eyelids over the cornea.'),
('Ear offset',.042,-.46,.46,'Fold one ear farther back for an asymmetric expression.'),
('Twist ears',0.,-1.,1.,'Turn the ears toward different sounds.'),
('Pupils',.164,0.,1.,'Dilate the pupils in dim surroundings.'),
('Claws',0.,0.,1.,'Extend the hooked claws without moving the pads.'),
('Tail swing',0.,-1.,1.,'Sweep the tail sideways from its root.'),
('Tail height',0.,-1.,1.,'Raise or lower the base of the tail.'),
('Tail curl',0.,-1.,1.,'Change the curl of the tip.')]
def drive(ctrl,ob,prop,which,formula,params):
    f=ob.driver_add(prop,which) if which is not None else ob.driver_add(prop)
    d=f.driver;d.type='SCRIPTED'
    for symbol,key in zip('abcdefghijk',params):
        v=d.variables.new();v.name=symbol;v.type='SINGLE_PROP'
        target=v.targets[0];target.id=ctrl;target.data_path='["'+key+'"]'
    d.expression=formula
    return f
def shared(master,ob):
    ob.parent=master
    ob.matrix_parent_inverse=Matrix.Identity(4)
def install(parent):
    ctrl=node(CONTROLS,None,parent)
    ctrl.empty_display_type='CIRCLE';ctrl.empty_display_size=.215
    ctrl.show_in_front=True
    for k,start,lo,hi,help0 in values:
        ctrl[k]=start
        ctrl.id_properties_ui(k).update(min=lo,max=hi,default=start,soft_min=lo,soft_max=hi,precision=3,description=help0)
    data=bpy.data.armatures.new('Moon    •    Felis catus')
    rig=node(RIG,data,parent)
    shared(ctrl,rig)
    rig.show_in_front=True
    data.display_type='OCTAHEDRAL'
    data.show_names=False;data.show_axes=False
    bpy.context.view_layer.objects.active=rig;rig.select_set(True)
    layers={label:data.collections.new(label) for label in ['Trunk','Face','Forelegs','Hindlegs','Brush']}
    bpy.ops.object.mode_set(mode='EDIT')
    ed={}
    for name,(mother,head,tip,group)in skeleton().items():
        b=ed[name]=data.edit_bones.new(name)
        b.head=Vector(head)*U;b.tail=Vector(tip)*U
        if mother:
            b.parent=ed[mother]
            b.use_connect=(b.head-b.parent.tail).length<1.e-6
            b.inherit_scale='NONE'
        norm=(b.tail-b.head).normalized()
        b.align_roll(Vector((0,0,1) if abs(norm.z)<.94 or group=='Face' else (0,1,0)))
        if name.startswith('Ear'):b.align_roll(Vector((1,0,0)))
        if group=='Brush':b.align_roll(Vector((0,1,0)).cross(norm))
        layers[group].assign(b)
    bpy.ops.object.mode_set(mode='OBJECT')
    palette={'Trunk':'THEME04','Face':'THEME09','Forelegs':'THEME03','Hindlegs':'THEME05','Brush':'THEME13'}
    for name,(_,a,b,group)in skeleton().items():
        data.bones[name].color.palette=palette[group]
        p=rig.pose.bones[name]
        p.rotation_mode='XYZ';p.lock_scale=(True,True,True);p.lock_location=(name!='Pelvis',)*3
    def rotate(name,axis,expr,*attrs):
        drive(ctrl,rig.pose.bones[name],'rotation_euler',axis,'('+expr+')*0.01745329252',attrs)
    rotate('Neck',0,'a*16.','Carriage')
    rotate('Neck',2,'.192*a','Turn')
    rotate('Atlas',2,'.219*a','Turn')
    rotate('Atlas',0,'a*3.','Carriage')
    rotate('Atlas',1,'.21*a','Tilt')
    rotate('Skull',0,'-19.*a+b','Carriage','Pitch')
    rotate('Skull',2,'.589*a','Turn')
    rotate('Skull',1,'.79*a','Tilt')
    rotate('Jaw',0,'-a*31.','Jaw')
    for s in [-1,1]:
        k=side(s)
        rotate('Gaze'+k,0,'a','Look up')
        rotate('Gaze'+k,2,'a','Look sideways')
        ear='min(1.,max(0.,a+'+str(s)+'.*b))'
        rotate('Ear'+k,0,'-60.*'+ear,'Ears','Ear offset')
        rotate('Ear'+k,2,str(-s*24.)+'*'+ear+'+27*c','Ears','Ear offset','Twist ears')
        rotate('Ruff'+k,0,str(-s*4.5)+'*a','Snarl')
    for i in range(1,20):
        name='Tail.%02d'%i
        swing=7.4*math.exp(-((i-5.3)/4.14)**2)+.54
        up=11.98*math.exp(-((i-2.6)/2.83)**2)
        curl=16.5*math.exp(-((i-16.)/3.223)**2)
        rotate(name,2,'a*'+str(round(swing,5)),'Tail swing')
        rotate(name,0,'a*'+str(round(up,5))+'+b*'+str(round(curl,5)),'Tail height','Tail curl')
    rig.select_set(False);ctrl.select_set(True);bpy.context.view_layer.objects.active=ctrl
    return ctrl,rig
def groups(ob,labels,ids,w):
    # Fixed 12-bit weights keep the Blender scene responsive and deterministic.
    vs,js=np.where(w>.0001)
    count=np.rint(w[vs,js]*4096).astype('i')
    code=ids[vs,js]*8192+np.maximum(1,count)
    order=code.argsort();codes=code[order]
    joints=[ob.vertex_groups.new(name=k) for k in labels]
    at=np.r_[0,np.where(np.diff(codes)!=0)[0]+1,len(code)]
    vert=vs[order].tolist()
    for a,b in zip(at[:-1],at[1:]):
        tag=codes[a]
        joints[tag//8192].add(vert[a:b],(tag%8192)/4096.,'REPLACE')
def expr(ob,title,delta,ctrl,key,formula='a'):
    if not ob.data.shape_keys:ob.shape_key_add(name='Basis',from_mix=False)
    add=ob.shape_key_add(name=title,from_mix=False)
    a=np.zeros((len(add.data),3),'f')
    add.data.foreach_get('co',a.ravel())
    add.data.foreach_set('co',cast(a+delta*U).ravel())
    drive(ctrl,add,'value',None,formula,[key])
def bind(obj,arm,ctrl):
    data=dict(np.load(CACHE/'bind.npz'))
    for name,ob in obj.items():
        shared(ctrl,ob)
        n=len(ob.data.vertices)
        if name=='Body':
            groups(ob,data['labels'].tolist(),data['ids'],data['w'])
            q=np.empty((n,3),'f')
            ob.data.vertices.foreach_get('co',q.ravel())
            base=np.load(CACHE/'body.npz')['p']
            expr(ob,'Raise muzzle',snarlDelta(base),ctrl,'Snarl')
        elif name.startswith(('Eyelid','Waterline')):
            from lids import closure
            q=np.empty((n,3),'f')
            ob.data.vertices.foreach_get('co',q.ravel())
            blink,bend=closure(q/U,name)
            expr(ob,'Close lid',blink,ctrl,'Blink')
            expr(ob,'Glide over cornea',bend,ctrl,'Blink','4.*a*(1.-a)')
            ob.vertex_groups.new(name='Skull').add(list(range(n)),1.,'REPLACE')
        elif name.startswith('Iris'):
            suffix=name[-2:]
            expr(ob,'Night aperture',np.load(CACHE/('dilate'+suffix+'.npy')),ctrl,'Pupils')
            expr(ob,'Corneal arc',np.load(CACHE/('half'+suffix+'.npy')),ctrl,'Pupils','4.*a*(1.-a)')
            ob.vertex_groups.new(name=owner(name)).add(list(range(n)),1.,'REPLACE')
        elif name.startswith('Claws '):
            # Each claw rotates into its individual sheath around its own root.
            q=np.empty((n,3),'f')
            ob.data.vertices.foreach_get('co',q.ravel())
            q=q.reshape(4,21,17,3)/U
            key=q[:,0,:,:].mean(1)[:,None,None,:]
            tucked=np.empty_like(q)
            for index in range(4):
                _,a,scale=toe('Fore' in name,1 if name.endswith('.L') else -1,index)
                osi=rz(a)
                local=(q[index]-key[index])@osi
                local=local@ry(-20.).T+V(-1.021*scale,0,-.061)
                tucked[index]=local@osi.T+key[index]
            expr(ob,'Retract',cast((tucked-q).reshape(-1,3)),ctrl,'Claws','1.-a')
            ob.vertex_groups.new(name=owner(name)).add(list(range(n)),1.,'REPLACE')
        elif name=='Cheek pocket':
            beta=np.tile(np.linspace(0.,1.,13).repeat(27),2)
            values=np.stack([1.-beta,beta],axis=1)
            groups(ob,['Skull','Jaw'],np.tile([[0,1]],(n,1)),values)
        elif name in ('Upper lip','Rhinarium','Nasal cleft'):
            q=np.empty((n,3),'f')
            ob.data.vertices.foreach_get('co',q.ravel())
            expr(ob,'Curl muzzle',snarlDelta(q/U,name),ctrl,'Snarl')
            ob.vertex_groups.new(name='Skull').add(list(range(n)),1.,'REPLACE')
        else:ob.vertex_groups.new(name=owner(name)).add(list(range(n)),1.,'REPLACE')
        mod=ob.modifiers.new('Anatomy','ARMATURE')
        mod.object=arm;mod.use_deform_preserve_volume=True
        mod.use_vertex_groups=True;mod.use_bone_envelopes=False
def pose(parent,obj):
    box=collection('00    Pose',parent)
    from contact import paws
    ctrl,arm=install(box)
    paws(box,ctrl,arm)
    bind(obj,arm,ctrl)
    return arm
def setPose(ctrl,**kw):
    for name,value in kw.items():
        if name not in ctrl:raise KeyError(name)
        ctrl[name]=bool(float(value)) if isinstance(ctrl[name],bool) else float(value)
    ctrl.update_tag()
    bpy.context.view_layer.update()
