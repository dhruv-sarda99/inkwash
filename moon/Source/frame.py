"""Geometry in centimetres. Head coordinates start at the nape. X forward, Z up."""
from pathlib import Path
import numpy as np, os, sys, math
from math import pi, cos, sin, sqrt, exp
BASE=Path(__file__).resolve().parent
CACHE=BASE/'cache'
EDITION=os.getenv('MOON_EDITION','')
if EDITION in ('lite','full'):
    CACHE=CACHE/EDITION
QC=BASE/'qc'
OUT=BASE/'release'
for q in (CACHE,QC,OUT):q.mkdir(parents=True,exist_ok=True)
def V(*a):return np.asarray(a,dtype=np.float32)
X,Y,Z=np.eye(3,dtype='f')
O=V(0,0,0)
def norm(d):return np.linalg.norm(d,axis=-1)
def unit(d):return d/np.maximum(1.e-7,norm(d)[...,None])
def dot(a,b):return np.sum(a*b,axis=-1)
def mix(a,b,t):return a+(b-a)*t
def sat(x):return np.clip(x,0.,1.)
def S(a,b,x):
    v=sat((x-a)/(b-a))
    return v*v*(3.-2.*v)
def bell(x):return np.exp(-x*x)
def ry(d):
    a=d*pi/180.
    return V([cos(a),0,sin(a)],[0,1,0],[-sin(a),0,cos(a)])
def rz(d):
    a=d*pi/180.
    return V([cos(a),-sin(a),0],[sin(a),cos(a),0],[0,0,1])
def rx(d):
    a=d*pi/180.
    return V([1,0,0],[0,cos(a),-sin(a)],[0,sin(a),cos(a)])
# The facial frame sits high on the atlas. Units here are centimetres.
angle=4.
headR=ry(angle)
root=V(14.337,0,25.973)
def H(u):return np.asarray(u,'f')@headR.T+root
def F(p):return (np.asarray(p,'f')-root)@headR
def R(p):return np.asarray(p,'f')@headR
def xyz(x,y,z):
    return np.stack(np.broadcast_arrays(x,y,z),axis=-1).astype('f')
def HP(x,y,z):return H(xyz(x,y,z))
def lateral(s):return V(1,s,1)
def side(s):return '.L' if s>0 else '.R'
def eyeAxes(s):
    n=unit(V(.943,.331*s,.065))
    b=unit(np.cross(Z,n))*s
    u=unit(np.cross(n,b))*s
    return n,b,u
def optical(s):
    n=unit(V(.991,.109*s,.036))
    b=unit(np.cross(Z,n))
    u=unit(np.cross(n,b))
    return n,b,u
eye=V(3.421,1.992,.39)
radius=1.139
jawPivot=V(.05,0,-1.15)
def lip(x):
    return -2.491+.301*bell((x-2.23)/1.57)-.129*bell((x-4.937)/.73)+.173*bell((x-6.123)/.47)
def earframe(s):
    base=V(.39,2.888*s,2.295)
    up=unit(V(-.148,s*.566,1.))
    n=unit(V(.892,.452*s,0.))
    out=unit(np.cross(up,n))*s
    normal=unit(np.cross(out,up))*s
    return base,normal,out,up
def ear_width(t):
    return 2.249*np.sqrt(np.maximum(0.,1.-t**4.24))*(1.-.738*t**1.413)
def pinna(t):
    return .11+.61*t-.801*t*t,.135*np.sin(4.*t)-.128*t,5.041*t
def pawdef(front,s):
    return (10.24 if front else -13.81)+(1.46 if front else -1.53)*s,(3.019 if front else 3.085)*s
def legs(front,s):
    foot,a=pawdef(front,s)
    if front:
        return [(6.33,s*2.536,23.42),(11.088+.34*s,s*3.001,18.55),(8.124+.519*s,s*3.526,12.684),
                (9.97+1.278*s,s*3.061,4.897),(foot,a,1.616),(foot+2.27,a,.809)]
    return [(-13.49,s*2.868,21.134),(-8.974-.517*s,s*3.523,13.729),
             (-15.921-1.391*s,s*3.043,6.935),(foot,a,1.696),(foot+2.04,a,.764)]
def tail(t):
    t=np.asarray(t)
    u=1.-t
    # Long, flexible arc with a gentle upturn. The last joints can unfurl it.
    return xyz(-17.431*u**3-3.*26.258*u*u*t-3.*41.136*u*t*t-44.129*t**3,
         1.476*np.sin(4.31*t)-2.251*t+.537*t**2,
         21.389*u**3+3.*14.176*u*u*t+3.*6.152*u*t*t+16.519*t**3)
def toe(front,s,i):
    x,y=pawdef(front,s)
    l=1. if front else .925
    dx=[1.571,2.218,2.321,1.643][i]
    dy=[-1.254,-.42,.421,1.277][i]
    return V(x+dx*l,y+dy*l*s,.673), (i-1.5)*8.5*s,l
def cast(a):return np.ascontiguousarray(a,dtype='f')
def relaxed(p):
    """Final soft-tissue pass. Same map for the skin, rooted coat and nasal pad."""
    q=F(p)
    x,y,z=np.moveaxis(q,-1,0)
    m=S(-2.632,3.947,x)*S(-7.2,-3.162,z)
    front=S(2.137,5.063,x)
    drop=.169*S(-.533,-1.313,z)*m+.253*front*S(-.721,-1.643,z)
    # Shape the underside of the cheeks and shorten the apical tuft.
    cheek=bell((z+1.227)/1.869)*S(1.76,3.696,abs(y))*S(-2.142,2.13,x)
    drop+=.117*cheek
    fold=S(1.031,2.911,abs(y))*S(2.35,5.085,z)*S(-4.198,-.961,x)
    drop+=.126*fold+.403*fold*S(4.619,6.852,z)
    # A lower crown and a deeper whisker pad give this adult her mature profile.
    drop+=.291*S(1.938,3.875,z)*S(-3.874,-.181,x)
    drop+=.367*S(-1.651,-2.684,z)*S(-1.522,4.664,x)
    drop+=.098*S(-2.297,-3.774,z)*m
    drop-=.065*S(4.31,5.574,x)*bell((z+1.109)/.401)
    # Meet the two lip contours at rest, with extra room at the jaw hinge.
    envelope=S(2.148,4.137,x)*S(-3.682,-2.746,z)*S(-1.895,-2.261,z)
    drop+=envelope*mix(-.089,.061,S(-.226,.014,z-lip(x+.146)))
    pads=bell((abs(y)-.737)/.542)
    front_lip=bell((z+2.453)/.846)*S(4.337,5.436,x)
    drop+=front_lip*(.071*pads-.064*bell(y/.332)-.028*S(1.037,1.693,abs(y)))
    drift=.233*cheek+.083*fold+.082*bell((z+1.863)/.736)*S(3.371,4.57,x)*S(.659,1.292,abs(y))
    # The nasal table descends into the whisker pads. Taper the leather
    # towards the philtrum without displacing the optical surfaces.
    vault=S(3.498,5.618,x)*S(1.862,.968,abs(y))*S(-.181,-.917,z)*S(-2.462,-.937,z)
    drop+=.583*vault+.105*bell(y/.337)*bell((z+1.827)/.466)*S(4.879,5.897,x)
    drift-=(.141*vault+.101*bell((z+1.69)/.23)*S(4.985,5.685,x)*S(.923,.301,abs(y)))*abs(y)
    orbit=S(1.107,1.439,np.hypot((abs(y)-1.99)*.889,z-.39))
    protect=mix(1.,orbit,S(1.766,2.841,x))*S(-8.73,-5.814,z)
    return p+(xyz(-.066*vault+.111*pads*front_lip*S(-2.628,-2.359,z),np.sign(y)*drift,-drop)*protect[...,None])@headR.T
