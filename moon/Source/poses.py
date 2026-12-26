"""Reusable, non-destructive pose studies. Start each pose from the resting file."""
from rig import *
from mathutils import Vector
from math import radians
STUDIES=('portrait','listen','curious','relax','blink','warning','turn','step','stalk','gather','lift','reach','stride','standing','transfer','transfer_left')
def apply(name):
    ctrl=bpy.data.objects[CONTROLS];rig=bpy.data.objects[RIG]
    def pose(**kw):setPose(ctrl,**kw)
    def weight(p):
        hip=rig.pose.bones['Pelvis']
        mat=hip.matrix.copy();mat.translation+=Vector(p)
        hip.matrix=mat
    def foot(part,d,pivot=0.):
        ob=bpy.data.objects["Paw  •  "+part]
        ob.location+=Vector(d)
        ob.rotation_euler[1]=radians(pivot)
    if name=='portrait':pass
    elif name=='listen':
        pose(**{'Turn':-19.6,'Tilt':-4.8,'Pitch':1.43,'Blink':.052,'Look sideways':-9.6,'Look up':4.1,
            'Pupils':.513,'Carriage':.591,'Twist ears':.377,'Ears':.056,'Ear offset':.173,'Tail swing':-.091})
    elif name=='curious':
        pose(**{'Turn':6.99,'Tilt':-7.99,'Pitch':-.08,'Blink':.035,'Look sideways':-6.93,'Look up':3.2,
            'Pupils':.651,'Carriage':.326,'Twist ears':-.061,'Ears':.041,'Ear offset':-.092})
    elif name=='relax':
        pose(**{'Blink':.57,'Pitch':-5.31,'Tilt':3.72,'Pupils':.411,'Twist ears':.216})
    elif name=='blink':
        pose(**{'Blink':1.,'Pitch':-2.86,'Tilt':1.53,'Ears':.135})
    elif name=='warning':
        pose(**{'Carriage':-.436,'Pitch':-3.1,'Turn':-11.8,'Look sideways':-11.4,'Look up':5.41,'Tilt':.71,
            'Pupils':.185,'Blink':.234,'Ear offset':.109,'Twist ears':-.135,'Ears':.714,'Snarl':.879,'Jaw':.591,'Claws':1.})
    elif name=='turn':
        pose(**{'Carriage':.1,'Pitch':-2.76,'Tilt':1.266,'Turn':-51.41,'Look sideways':-8.14,'Look up':4.86,
            'Pupils':.392,'Blink':.081,'Ear offset':.139,'Twist ears':.329,'Tail swing':.466})
    elif name in ('step','stalk','gather','lift','reach','stride','standing','transfer','transfer_left'):
        pose(**{'Plant paws':True})
        if name in ('transfer','transfer_left'):
            # Place the pelvis over the supporting hind leg. The other foot
            # folds forwards under the thigh with the heel leading the toes.
            d=1 if name=='transfer' else -1
            swing,support=('R','L') if d==1 else ('L','R')
            pose(**{'Turn':-22.6*d,'Pitch':3.88,'Tilt':-1.78*d,'Carriage':-.475,
                'Look sideways':-6.6*d,'Look up':.85,'Pupils':.37,'Blink':.116,
                'Twist ears':.156,'Ear offset':-.165*d,'Tail height':.085,
                'Tail curl':.066,'Tail swing':-.421*d})
            weight((.003,.004*d,-.004))
            # The rest feet are staggered. Compensate for that when the left
            # paw comes forward and choose a later point, closer to landing.
            foot('Front.'+swing,(-.024 if d>0 else -.046,-.003*d,0.))
            foot('Front.'+support,(.047 if d>0 else .064,.001*d,0.))
            foot('Back.'+support,(-.022 if d>0 else -.05,-.003*d,0.))
            if d>0:
                foot('Back.'+swing,(.018,-.005,.029),25.)
            else:
                foot('Back.'+swing,(.06,.005,.016),7.8)
        if name=='step':
            pose(**{'Turn':-39.4,'Pitch':-2.776,'Tilt':-1.697,'Carriage':.224,'Look sideways':-11.71,
                'Look up':4.87,'Pupils':.324,'Blink':.111,'Ear offset':.115,'Twist ears':.246,
                'Tail height':.158,'Tail swing':-.308,'Tail curl':-.133})
            weight((.006,-.001,-.0041))
            foot('Front.R',(-.024,-.004,0.))
            foot('Front.L',(.054,.003,.019),14.6)
            foot('Back.R',(.023,-.002,0.))
            foot('Back.L',(-.028,.003,0.))
        if name=='standing':
            pose(**{'Turn':-14.8,'Pitch':-1.57,'Tilt':-.337,'Carriage':.182,
                'Look sideways':-2.108,'Look up':3.42,'Pupils':.255,'Blink':.092,
                'Twist ears':.13,'Ear offset':.189,'Tail height':-.12,'Tail swing':.18,'Tail curl':.264})
            weight((-.003,0.,-.002))
            foot('Front.R',(-.011,-.001,0.))
            foot('Front.L',(.011,.002,0.))
            foot('Back.R',(.013,-.003,0.))
            foot('Back.L',(-.029,.002,0.))
        if name=='reach':
            pose(**{'Turn':-42.3,'Pitch':-1.758,'Tilt':-1.565,'Carriage':-.214,'Look sideways':-11.87,
                'Look up':5.91,'Pupils':.319,'Blink':.127,'Ear offset':.126,'Twist ears':.201,
                'Tail height':.158,'Tail swing':-.27,'Tail curl':-.091})
            weight((.006,-.001,-.0027))
            foot('Front.R',(-.021,-.001,0.))
            foot('Front.L',(.068,-.007,.0138),-7.6)
            foot('Back.R',(.034,-.002,0.))
            foot('Back.L',(-.034,.003,0.))
            bpy.data.objects["Paw  •  Front.L"].rotation_euler[0]=radians(-5.)
        if name=='stride':
            pose(**{'Turn':-43.96,'Pitch':-.381,'Tilt':1.789,'Carriage':-.15,'Look sideways':-10.155,
                'Look up':3.628,'Pupils':.429,'Blink':.114,'Ear offset':-.09,'Twist ears':.123,
                'Tail height':.217,'Tail swing':-.24,'Tail curl':.187})
            weight((.007,.001,-.003))
            foot('Front.R',(.087,.009,.0147),-5.8)
            foot('Front.L',(-.046,.001,0.))
            foot('Back.R',(-.058,-.001,0.))
            foot('Back.L',(.049,.003,0.))
            bpy.data.objects["Paw  •  Front.R"].rotation_euler[0]=radians(4.)
        if name=='stalk':
            pose(**{'Turn':-12.61,'Pitch':-3.25,'Look sideways':-11.073,'Look up':6.3,'Pupils':.467,
                'Carriage':-.944,'Ears':.292,'Ear offset':.204,'Blink':.213,'Tail height':-.283,
                'Tail swing':.127,'Tail curl':-.715,'Claws':.234})
            weight((.012,.0,-.033))
            rig.pose.bones['Thorax'].rotation_euler[0]=radians(-7.21)
            rig.pose.bones['Chest'].rotation_euler[0]=radians(-3.)
            foot('Front.L',(-.033,.011,0.))
            foot('Front.R',(.09,-.003,.012),8.)
            foot('Back.L',(-.078,.006,0.))
            foot('Back.R',(.006,-.005,0.))
        if name=='gather':
            pose(**{'Turn':-24.,'Pitch':2.3,'Look sideways':-8.96,'Look up':4.76,'Pupils':.219,'Carriage':-.739,
                'Blink':.215,'Ears':.619,'Jaw':.173,'Snarl':.6,'Claws':.946,'Tail height':-.109,'Tail curl':-.26,
                'Tail swing':-.383})
            weight((-.018,.0,-.051))
            rig.pose.bones['Lumbar'].rotation_euler[0]=radians(9.)
            rig.pose.bones['Waist'].rotation_euler[0]=radians(5.3)
            rig.pose.bones['Thorax'].rotation_euler[0]=radians(-15.9)
            rig.pose.bones['Chest'].rotation_euler[0]=radians(-6.4)
            foot('Front.L',(.012,.031,0.))
            foot('Front.R',(-.013,-.027,0.))
            foot('Back.L',(.014,.025,0.))
            foot('Back.R',(.022,-.012,0.))
        if name=='lift':
            pose(**{'Turn':-31.,'Pitch':2.3,'Look sideways':-8.47,'Pupils':.303,'Carriage':.57,'Claws':1.})
            weight((-.013,.0,-.012))
            foot('Front.R',(.067,-.004,.054),17.)
    else:raise ValueError(name)
    bpy.context.view_layer.update()
