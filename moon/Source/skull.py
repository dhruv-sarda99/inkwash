"""Feline facial planes and cupped ears in the head's own coordinates."""
from surface import *
from scipy.ndimage import map_coordinates
def pinnae(m):
    for s in (-1,1):
        o,n,d,u=earframe(s)
        def field(x,y,z):
            proj=lambda v:(x-o[0])*v[0]+(y-o[1])*v[1]+(z-o[2])*v[2]
            height=proj(u)
            t=sat(height/5.041)
            across=proj(d);normal=proj(n)
            bow,offset,_=pinna(t)
            w=ear_width(t)
            a=(across-offset)/(.029+w)
            edge=np.maximum(0.,1.-a*a)**.54
            dish=bow-.72*(1.-t)-.353*edge**2*(1.-t)+np.minimum(1.,a*a)*(.878-.61*t)
            thickness=.137+.131*(1.-t)**2+.057*bell((abs(a)-.865)/.17)+.039*edge
            back=np.abs(normal-dish)-thickness*(.53+.66*edge)
            rim=abs(across-offset)-w
            return np.maximum(np.maximum(np.maximum(rim,back)+.12*np.maximum(.09-np.abs(rim-back),0.),height-5.037),-height-.976)
        m.apply(V(-3.,-7.47,.07),V(4.79,7.47,8.19),.347,field)
        m.ell(o+u*.253-n*.598,(1.88,1.507,1.37),.36)
        m.ell(o+n*.271+d*1.514+u*.624,(.726,.448,1.068),.228,rz(37.*s))
        m.chain(o+d*1.573+u*.743,o+d*1.424+u*1.878,.433,.23,.222)
        m.chain(o-d*1.361+u*.527+n*.04,o-d*1.124+u*2.455-n*.104,.327,.093,.197)
        m.ell(o+u*.761+n*.713,(1.014,1.074,1.232),.147,rz(37*s),True)
        m.ell(o+u*.755+d*1.068+n*.087,(.444,.34,.618),.111,rz(31.*s))
def skull():
    m=Clay([[(-5.48,-1.,.084),(-1.,2.34,.058),(2.34,7.39,.034)],
            [(-7.86,-4.,.061),(-4.,4.,.039),(4.,7.86,.061)],
            [(-5.6,-3.87,.071),(-3.87,2.59,.037),(2.59,8.21,.053)]])
    E=m.ell;C=m.chain
    m.blend(0,[(-4.21,0.,.025,.39,.267),(-3.16,0.,.473,2.662,2.432),(-1.561,0,.431,3.736,3.472),
        (.315,0,.178,4.17,3.994),(1.619,0,.033,4.145,3.786),(2.624,0,-.091,3.853,3.41),
        (3.365,0,-.23,3.284,2.996),(3.951,0,-.552,2.556,2.398),(4.626,0,-1.184,1.639,1.574),
        (5.488,0,-1.668,1.161,1.146),(6.009,0,-1.988,.756,.62),(6.19,0,-2.037,.272,.227)],.29,2.079)
    # A soft slope from brow into a short bridge. Keep the paired whisker pads distinct.
    E((3.82,0,.352),(1.905,.913,.771),.357,ry(52.2))
    E((4.876,0,-.651),(1.203,.787,.634),.302,ry(39.9))
    E((5.626,0.,-1.301),(.692,.688,.531),.186,ry(14.7))
    E((2.88,0.,2.797),(1.058,1.288,.545),.313,ry(36.3))
    for s in (-1,1):
        L=lambda x,y,z:V(x,y*s,z)
        # Zygomatic arch and masseter.
        E(L(.396,3.22,-.571),(2.331,1.28,2.131),.509,ry(11.59))
        E(L(1.446,3.187,-.857),(2.291,1.124,1.677),.42,rz(-18.86*s)@ry(13))
        E(L(2.05,2.361,-1.845),(1.646,1.515,1.339),.421,rz(-24.7*s)@ry(11.5))
        C(L(1.531,3.472,-.104),L(3.681,2.381,-.765),.68,.688,.181)
        E(L(2.77,1.871,1.785),(1.302,1.482,.695),.613,rz(-16.4*s)@ry(23.3))
        C(L(2.994,2.648,1.954),L(4.345,.734,.621),.684,.363,.258)
        C(L(3.469,2.184,-.757),L(4.71,1.059,-1.467),.846,.662,.292)
        E(L(4.875,1.022,-1.905),(1.428,1.176,.821),.263,rz(-12*s)@ry(10.))
        E(L(5.543,.892,-1.991),(.736,.931,.833),.158,rz(-17*s))
        C(L(5.301,1.589,-1.992),L(3.434,2.386,-1.933),.608,.601,.277)
        E(L(3.033,2.871,-1.591),(1.138,.713,.931),.314,rz(-25.*s))
    # Oral commissure, chin and supporting plane of the mandible.
    def corner(x,y,z):return np.maximum(np.maximum(z-lip(x),1.979-x),-5.4-z)
    m.apply(V(1.831,-5.74,-5.4),V(6.66,5.74,-1.825),.126,corner,cut=True)
    def lower(d,x,y,z):
        return -sm(-d,-(z-lip(x)+.166*S(1.91,3.57,x)+.035),.161)
    m.blend(0,[(-.32,0,-1.691,1.09,.871),(.61,0,-1.899,2.759,1.648),
        (1.753,0,-2.226,3.123,1.351),(2.773,0,-2.708,2.826,1.041),(3.759,0,-2.956,2.238,.815),
        (4.844,0,-3.043,1.755,.78),(5.507,0,-3.018,1.322,.691),(5.877,0,-2.974,.797,.514),(6.012,0,-2.886,.201,.347)],.139,2.24,lower)
    E((6.386,0.,-2.031),(.351,.063,.728),.036,ry(-2.3),True)
    for s in (-1,1):
        E((.856,s*2.359,-1.938),(2.013,1.331,1.698),.672,ry(18.))
        n,b,u=eyeAxes(s)
        e=eye*lateral(s)
        def socket(x,y,z):
            project=lambda v:(x-e[0])*v[0]+(y-e[1])*v[1]+(z-e[2])*v[2]
            q,l,h=map(project,(n,b,u))
            height=h-.169*l
            arch=np.where(height>0.,.935,.872)
            aperture=(np.abs(l/1.148)**1.78+(height/arch)**2-1.)*.43
            return sm(np.maximum(aperture,-q-.418),np.sqrt(q*q+l*l+h*h)-1.107,.056)
        m.apply(e-V(2,2,2),e+V(2,2,2),.044,socket,True)
    # Keep skin over the hinge but resolve a separate upper and lower lip.
    def opening(x,y,z):
        return np.maximum(2.643-x,np.abs(z-lip(x)+.084)-.119)
    m.apply(V(2.486,-5.817,-3.344),V(6.71,5.817,-1.546),.039,opening,cut=True)
    # Recess the nasal leather. The fur may not fill either nostril.
    E((5.957,0.,-1.351),(.683,.784,.326),.028,ry(3.7),True)
    pinnae(m)
    return m
def head(m):
    q=skull()
    xs,ys,zs=m.g
    for i in range(int(np.searchsorted(xs,8.57)),len(xs),14):
        ix=slice(i,min(i+14,len(xs)))
        iy=slice(np.searchsorted(ys,-7.84),np.searchsorted(ys,7.84))
        iz=slice(np.searchsorted(zs,19.467),np.searchsorted(zs,34.98))
        p=F(xyz(*np.ix_(xs[ix],ys[iy],zs[iz])))
        # Compress only the lower muzzle, keeping the eye sockets and soft stop.
        p[...,0]+=.359*S(4.12,5.879,p[...,0])*S(-.46,-1.639,p[...,2])
        p[...,2]-=.105*S(4.07,5.437,p[...,0])*S(-2.31,-3.455,p[...,2])
        loc=np.array([np.interp(d,g,np.arange(len(g)),left=-1.,right=-1.) for d,g in zip(np.moveaxis(p,-1,0),q.g)],'f')
        v=map_coordinates(q.v,loc,order=1,cval=1.e3,prefilter=False)
        r=m.v[ix,iy,iz]
        k=.032+1.38*S(1.7,-3.61,p[...,0])
        r[:]=np.minimum(r,v)-np.maximum(0.,k-np.abs(r-v))**2/(4.*k)
