"""A continuous, relaxed quad surface from neck to toes and tail. One animal at real scale."""
from surface import *
import time
def feet(m,front,s):
    x,y=pawdef(front,s);size=1 if front else .925
    m.ell((x+.422,y,1.347),(1.77*size,1.406*size,1.194),.54,ry(13.8))
    m.ell((x+.814,y,.934),(1.32*size,1.48*size,.756),.346,ry(6.6))
    for i in range(4):
        p,a,k=toe(front,s,i)
        m.ell(p,(.912*k,.475*k,.577),.128,rz(a))
        m.chain((x+.403,y+s*(i-1.53)*.488*size,1.62),p+V(-.221,0,.462),.403*size,.429*size,.241)
        m.ell(p+V(-.154,0,.382),(.746*k,.493*k,.532),.173,rz(a)@ry(23.))
        m.ell(p+V(-.012,0,-.122),(.642*k,.431*k,.394),.117,rz(a))
    if front:m.ell((x-.319,y-s*.957,3.607),(.404,.432,.748),.227,ry(-15))
    sl=tuple(np.searchsorted(g,a)for g,a in zip(m.g,[x-4,y-2.61,-.735]))
    hi=tuple(np.searchsorted(g,a)for g,a in zip(m.g,[x+4.74,y+2.61,.726]))
    region=tuple(slice(a,b) for a,b in zip(sl,hi))
    m.v[region]=np.maximum(m.v[region],(.071-m.g[2][region[2]])[None,None,:])
def trunk(m):
    E=m.ell;L=m.chain
    # Barrel, tucked abdomen, rounded iliac crest and a raised wither.
    m.blend(0,[
      (-19.43,0.,20.22,.116,.224),(-18.31,0.,20.07,2.24,2.46),(-16.72,0.,19.68,3.69,4.128),
      (-14.18,0.,19.37,4.382,5.61),(-12.4,0.,19.16,4.516,5.93),(-10.,0.,18.96,4.437,5.959),
      (-7.1,0.,18.622,4.573,5.591),(-4.86,0.,18.26,4.773,5.771),(-1.67,0.,18.21,5.104,5.894),
      (2.41,0.,18.079,5.143,5.956),(5.22,0.,18.17,4.715,5.943),(8.13,0.,18.54,4.024,5.434),
      (10.67,0.,18.88,3.784,4.72),(12.57,0.,19.47,2.535,3.441),(13.41,0.,19.84,.481,1.91)],.7,2.18)
    # Back and belly planes and the small ventral fold of an adult shorthair.
    E((-8.,0,14.36),(4.725,2.658,1.985),.749,ry(3.5))
    E((8.569,0.,19.69),(4.229,3.414,4.886),.78,ry(5.58))
    L((5.86,0.,21.334),(12.409,0.,25.573),3.181,3.196,1.674,scale=(1.,1.,1.162))
    L((9.934,0,18.529),(13.497,0.,25.131),3.176,3.567,1.29)
    E((10.916,0,21.615),(3.241,3.627,4.129),.814,ry(-27.4))
    E((10.184,0.,17.791),(2.937,2.931,3.283),.723,ry(-18.3))
    for s in (-1,1):
        # The scapula moves independently over a narrow collar.
        crest,pt,el,ank,sole,_=map(cast,legs(True,s))
        x,y=pawdef(True,s)
        L(crest,pt,1.64,1.427,.748,(1.37,.823,1))
        E((9.236+.359*s,s*3.594,20.158),(2.304,1.599,4.295),.726,ry(-28.4))
        E((10.292+.256*s,s*3.268,17.817),(2.139,1.784,3.44),.717,ry(18.6))
        L(pt,el,1.758,1.092,.499,(1.125,.866,1))
        E((8.736+.48*s,3.693*s,14.814),(1.759,1.474,2.687),.473,ry(19.7))
        L(el,ank,1.246,.881,.43,(1.111,.988,1.))
        E(el+V(.541,.059*s,-2.114),(1.161,1.125,2.34),.397,ry(-11.))
        E(ank,(1.039,.891,1.01),.358,ry(-8.))
        L(ank,sole,.887,.896,.293,(1.05,1.092,1))
        E(sole+V(-.379,0,.471),(.76,.904,1.069),.411)
        feet(m,True,s)
        # Haunches, a distinct knee pocket, gastrocnemius and the long pastern.
        hip,knee,joint,base,_=map(cast,legs(False,s))
        # The caudal thigh carries the flank down over the stifle. Keep a
        # broad plane of muscle over the tibia, tapering to the heel.
        E(hip+V(-.107,.071*s,-.871),(3.913,2.197,4.267),.906,ry(-5.1))
        L(hip,knee,2.957,2.084,.715,(1.26,.824,1.))
        E((hip+knee)*.5+V(-.422,.221*s,-.647),(3.449,2.163,5.279),.761,ry(-34.8))
        E(hip+V(-1.31,-.197*s,-3.32),(3.104,2.127,5.233),.84,ry(-19.8))
        E(knee+V(-.419,-.103*s,.233),(2.301,1.671,2.478),.614)
        m.blend(2,[
            (5.937,joint[0]+.266,3.014*s,.621,.58),
            (6.54,joint[0]+.209,3.092*s,1.127,.907),
            (7.224,joint[0]+.232,3.083*s,1.448,1.071),
            (8.329,-14.819-1.248*s,3.11*s,2.087,1.297),
            (9.443,-13.641-1.033*s,3.197*s,2.981,1.462),
            (10.934,-12.929-.819*s,3.227*s,3.984,1.641),
            (12.433,-12.548-.591*s,3.298*s,4.747,1.812),
            (14.739,-12.517-.337*s,3.241*s,5.311,2.009),
            (16.781,-12.932-.199*s,3.014*s,5.361,2.104),
            (19.674,-13.463,2.927*s,4.342,1.937),
            (21.419,-13.631,2.886*s,3.739,1.681),
            (23.857,-13.739,2.311*s,1.194,.876)],.618,2.11)
        L(knee+V(-.434,0,.197),joint,1.837,1.003,.361,(1.,.849,1.))
        E((knee+joint)*.5+V(-.379,-.101*s,.368),(1.933,1.49,4.083),.338,ry(44.763))
        L((knee+joint)*.5+V(-1.373,-.064*s,1.122),joint+V(-.6,0,.356),.958,.484,.328)
        E(joint+V(-.159,0,.186),(1.128,1.071,1.376),.36,ry(12.3))
        L(joint,base,.942,.898,.437,(1.157,.99,1))
        E(base+V(-.198,0,.193),(1.014,.972,1.136),.326)
        feet(m,False,s)
    previous=tail(0.)
    old=1.534
    for t in np.linspace(0.,1.,46)[1:]:
        p=tail(t)
        r=1.051-.283*t-.153*S(.868,.99,t)+.376*S(.173,0.,t)
        L(previous,p,old,r,.127 if t>.087 else .368)
        previous=p;old=r
def lattice(quality):
    return Clay([[(-47.6,-21.2,.216),(-21.2,-7.1,.137),(-7.1,5.,.222),(5.,13.8,.129),(13.8,15.366,.083),(15.366,22.331,.054)],
                 [(-8.11,-4.26,.112),(-4.26,4.26,.055),(4.26,8.11,.112)],
                 [(-1.1,2.84,.061),(2.84,12.,.139),(12.,20.8,.187),(20.8,25.1,.074),(25.1,30.14,.045),(30.14,35.3,.082)]],quality)
def build(quality):
    from skull import head
    m=lattice(quality)
    trunk(m)
    head(m)
    p,f=m.extract(4)
    del m
    n=unit_normals(p,f)
    print('Surface',len(p),len(f),'bounds',p.min(0),p.max(0),'topology',manifold(p,f),flush=True)
    np.savez(CACHE/'body.npz',p=p,f=f,n=n)
if __name__=='__main__':build(float(sys.argv[1]) if len(sys.argv)>1 else .66)
