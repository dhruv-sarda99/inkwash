"""Feline landmarks in centimetres. The jaw and corneas have their own pivots."""
from frame import *
def skeleton():
    bones={}
    def add(key,parent,p,q,layer):
        bones[key]=(parent,cast(p),cast(q),layer)
    add('Pelvis',None,(-14.151,0,21.882),(-9.141,0,21.944),'Trunk')
    add('Lumbar','Pelvis',(-9.141,0,21.944),(-4.16,0,21.139),'Trunk')
    add('Waist','Lumbar',(-4.16,0,21.139),(.694,0,21.026),'Trunk')
    add('Thorax','Waist',(.694,0,21.026),(5.27,0,21.15),'Trunk')
    add('Chest','Thorax',(5.27,0,21.15),(9.137,0,21.154),'Trunk')
    add('Neck','Chest',(9.137,0,21.154),(12.153,0,24.96),'Trunk')
    add('Atlas','Neck',(12.153,0,24.96),root,'Trunk')
    add('Skull','Atlas',root,HP(4.667,0,0.),'Face')
    add('Jaw','Skull',H(jawPivot),HP(5.287,0,-3.11),'Face')
    pp=tail(np.linspace(0,1,20))
    for i in range(19):add('Tail.%02d'%(i+1),'Tail.%02d'%i if i else 'Pelvis',pp[i],pp[i+1],'Brush')
    for front in (False,True):
        for s in (-1,1):
            label=('Front' if front else 'Back')+side(s)
            group='Forelegs' if front else 'Hindlegs'
            chain=legs(front,s)
            shoulder,knee,ankle,heel,toe=chain[-5:]
            main='Chest' if front else 'Pelvis'
            if front:
                origin=V(3.872,s*1.429,21.92)
                pivot=chain[0]
            else:
                origin=V(-11.,0,21.723)
                pivot=V(-12.999,s*1.918,21.28)
            for key,p,q in zip(['Socket','Pivot','Upper','Lower','Hock','Paw'],[origin,pivot,shoulder,knee,ankle,heel],[pivot,shoulder,knee,ankle,heel,toe]):
                add(label+'.'+key,main,p,q,group)
                main=label+'.'+key
    for s in (1,-1):
        z=side(s)
        ori,n,out,up=earframe(s)
        add('Ear'+z,'Skull',H(ori),H(ori+up*4.272),'Face')
        add('Ruff'+z,'Skull',HP(1.97,3.362*s,-.252),HP(1.17,4.217*s,-1.639),'Face')
        e=eye*lateral(s)
        add('Gaze'+z,'Skull',H(e),H(e+V(1.117,.12*s,.079)),'Face')
    return bones
def owner(label):
    if label.startswith(('Iris','Cornea','Sclera')):return 'Gaze'+label[-2:]
    if label.startswith('Lower') or label=='Tongue':return 'Jaw'
    if label.startswith(('Dewclaw','Carpal pad')):return 'Front'+label[-2:]+'.Hock'
    if label.startswith(('Pads','Claws')):return ('Front' if 'Fore' in label else 'Back')+label[-2:]+'.Paw'
    return 'Skull'


def snarlDelta(world,component='Body'):
    p=F(world)
    x,y,z=p.T
    pad=.359*S(4.12,5.879,x)*S(-.46,-1.639,z)
    top=S(-.162,-.009,z-lip(x+pad)) if component=='Body' else 1.
    brow=bell((x-4.92)/.765)*S(-.63,-.117,z)*S(1.27,.134,z)*S(.834,.197,abs(y))
    wrinkles=brow*(.119+.093*np.sin(18.5*x-2.1*abs(y)))
    hinge=S(2.829,4.817,x)*top*S(.394,-2.161,z)
    lift=hinge*(.388+.359*bell((x-4.747)/.614)*S(.556,1.6,abs(y)))
    back=hinge*.252
    if component=='Rhinarium':lift=.236+.064*(x-6.2);back=.177;wrinkles=0.
    if component=='Upper lip':lift+=.106*hinge
    return xyz(-back-wrinkles*.27,np.sign(y)*hinge*.167,lift+wrinkles)@headR.T
