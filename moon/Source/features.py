"""Independent optical, dental and keratin surfaces mounted on the head and paws.
All coordinates use the same centimetre specimen as form.py."""
from surface import *
from scipy.spatial import cKDTree
from scipy.ndimage import gaussian_filter1d
from scipy.interpolate import CubicSpline
from collections import defaultdict
def curve(points,r,sign):
    p=np.asarray(points,'f')
    knots=np.r_[0,np.cumsum(norm(p[1:]-p[:-1]))]
    return CubicSpline(knots,p,axis=0)(np.linspace(0,knots[-1],r,endpoint=sign))
def meshgrid(v,wrap=False,flip=False,col=None):
    a,b=v.shape[:2]
    idx=np.arange(a*b,dtype='i').reshape((a,b))
    if wrap:idx=np.concatenate((idx,idx[:,:1]),axis=1)
    f=np.stack([idx[:-1,:-1],idx[:-1,1:],idx[1:,1:],idx[1:,:-1]],-1).reshape(-1,4)
    if flip:f=f[:,::-1]
    return (cast(v.reshape(-1,3)),f)
def tube(path,r,axis=Y,taper=1.,w=14,count=None):
    path=cast(path)
    if count is not None:path=curve(path,count,True)
    n=unit(np.gradient(path,axis=0))
    ax=unit(np.cross(n,axis))
    dn=np.cross(n,ax)
    theta=np.linspace(0.,2*pi,w,endpoint=False)[None,:,None]
    R=np.interp(np.linspace(0,1,len(path)),np.linspace(0,1,np.size(r)),np.ravel(r))[:,None,None]
    vol=path[:,None,:]+R*(ax[:,None,:]*np.cos(theta)+dn[:,None,:]*(np.sin(theta)*taper))
    return meshgrid(vol,True)
def oval(o,r,rot=np.eye(3),w=26,h=15,shape=1.):
    p=np.linspace(-pi/2+.0001,pi/2-.0001,h)[:,None]
    t=np.linspace(0,2*pi,w,endpoint=False)[None,:]
    v=xyz(np.cos(t)*np.cos(p),np.sin(t)*np.cos(p),np.sin(p))
    if shape!=1:v=np.sign(v)*np.abs(v)**shape
    return meshgrid(o+(v*r)@rot.T,True)
class Detail:
    def __init__(self,body):
        self.all=defaultdict(list)
        self.p=F(body[body[:,0]>12.6])
    def add(self,k,part,col=V(.01,.009,.009),head=True):
        p,f=part
        p=H(p) if head else p
        n=unit_normals(p,f)
        c=cast(np.broadcast_to(col,p.shape))
        self.all[k].append((p,f,n,c))
    def finish(self):
        data={}
        groups=[];parts=[];faces=[];cols=[];normals=[];base=0
        for name,chunks in self.all.items():
            start=base
            for p,f,n,c in chunks:
                parts.append(p);faces.append(f+base);cols.append(c);normals.append(n);base+=len(p)
            groups.append((name,start,base))
        data.update(p=cast(np.concatenate(parts)),f=np.vstack(faces).astype('i'),
            n=cast(np.concatenate(normals)),c=cast(np.concatenate(cols)),group=np.array(groups))
        for k in ('p','n','c'):assert np.isfinite(data[k]).all()
        np.savez(CACHE/'parts.npz',**data)
        print(len(groups),'parts',base,'vertices')
    def nose(self):
        m=Clay([[(4.85,6.85,.018)],[(-1.3,1.3,.016)],[(-2.11,-.51,.015)]],.819 if EDITION!='full' else 1.)
        m.blend(2,[(-1.929,5.84,0,.082,.174),(-1.804,5.81,0,.246,.31),(-1.652,5.815,0,.311,.448),
          (-1.49,5.799,0,.429,.682),(-1.358,5.737,0,.513,.811),(-1.131,5.68,0,.49,.847),
          (-.989,5.599,0,.431,.739),(-.874,5.544,0,.284,.443),(-.831,5.489,0,.172,.233)],.061,2.47)
        for s in (-1,1):
            m.ell((5.842,s*.648,-1.21),(.352,.254,.253),.106,rz(14*s))
            m.ell((6.111,s*.488,-1.363),(.418,.216,.129),.046,rz(17.*s)@rx(s*19.)@ry(11.),True,2.29)
            m.ell((6.096,s*.604,-1.32),(.268,.158,.137),.082,rz(s*26.)@rx(s*21.),True)
            m.chain((6.098,s*.514,-1.411),(5.938,s*.789,-1.478),.118,.044,.021,cut=True)
            m.ell((6.096,s*.422,-1.578),(.104,.236,.111),.064,rx(22.*s))
        m.chain((6.044,0,-1.972),(6.261,0,-1.38),.054,.017,.037,cut=True)
        p,f=m.extract(3)
        x,y,z=p.T
        z-=.016*bell(y/.362)*S(-1.19,-.859,z)
        # Flatten the nasal table and turn the lateral alae up and out.
        z-=.099*bell(y/.602)*S(-1.452,-.892,z)
        z+=.041*S(.328,.805,np.abs(y))*S(-1.579,-1.199,z)
        y*=1.+.023*S(-1.49,-1.136,z)-.13*S(-1.251,-1.811,z)
        # The bridge of the leather sits just under the nasal fur.
        z-=.034*(y/.827)**2*S(-1.351,-.914,z)
        from coat import noise
        v=1.+.21*noise(p,.034,10.1)+.153*noise(p,.019,3.17)
        p+=unit_normals(p,f)*(.0069*(v-1.))[:,None]
        wall=S(5.824,6.122,x+.571*(abs(y)-.492)**2+.786*(z+1.345)**2)
        pink=.15+.85*S(-1.77,-.987,z)
        inset=S(1.013,.785,np.hypot(y/.941,(z+1.29)/.736))*S(-1.837,-1.57,z)
        inset*=S(-1.004,-1.112,z-.048*np.abs(y))
        leather=mix(V(.023,.012,.009),V(.169,.062,.036),inset[:,None])
        rgb=leather*(.071+.929*wall*v*(.69+.296*pink))[:,None]
        self.add('Rhinarium',(p,f),rgb)
        for sign in (-1,1):
            self.add('Rhinarium',oval(V(5.944,sign*.504,-1.361),[.077,.222,.139],rz(sign*13)@rx(sign*19),27,14),(.0054,.0023,.0019))
        self.add('Nasal cleft',tube([[5.931,0,-1.78],[5.941,0,-1.91],[5.894,0,-2.098],[5.81,0,-2.297],[5.789,0,-2.376]],
                 [.046,.037,.029,.023,.019],count=19),(.029,.016,.017))
    def eyes(self,s):
        k=side(s);e=eye*lateral(s)
        n,b,u=eyeAxes(s)
        g,h,v=optical(s)
        basis=np.stack((g,h,v),1)
        self.add('Sclera'+k,oval(e,[radius-.053]*3,basis,w=74,h=41),(.017,.016,.009))
        t=np.linspace(0.,2*pi,236,endpoint=False)[None,:]
        r=np.linspace(.00029,1.,78)[:,None]
        span=.864
        def ring(w,z):
            q=np.sqrt((radius-.012)**2-w**2-z**2)-.036*(1.-(w*w+z*z)/(span*span))
            return e+g*q[...,None]+h*w[...,None]+v*z[...,None]
        def state(a):
            # Three curves share a topology. Pupil dilation changes aperture without
            # stretching the circumference or changing the head or corneal radius.
            t0=np.arctan2(np.sin(t),np.cos(t))
            eye_w=.047+.599*a
            eye_h=.339+.435*a
            z1=eye_h*np.sin(t)
            w1=eye_w*np.cos(t)*(.726+.274*a+.274*(1.-a)*abs(np.cos(t)))
            half=.308
            der=sat((r-half)/(1.-half))
            inside=sat(r/half)
            w=inside*w1+(span*np.cos(t)-w1)*der
            z=inside*z1+(span*np.sin(t)-z1)*der
            return ring(w,z)
        iris=state(.0)
        np.save(CACHE/('dilate'+k+'.npy'),cast((state(1.)-iris).reshape(-1,3)@headR.T))
        np.save(CACHE/('half'+k+'.npy'),cast((state(.5)-.5*(state(0.)+state(1.))).reshape(-1,3)@headR.T))
        rng=np.random.default_rng(1704+s)
        rays=gaussian_filter1d(rng.standard_normal(236),.596,mode='wrap')
        spikes=.117*rays+.09*np.sin(69.*t+1.9*np.cos(10*t)+3.7*r)+.074*np.sin(117*t+1.46*np.sin(t*17.)+r*6.88)
        fire=bell((r-.417-.045*np.cos(16*t)-.035*np.sin(22*t))/.089)
        green=V(.149,.191,.117)
        gold=V(.292,.192,.082)
        stone=V(.103,.158,.117)
        m=.462+.213*np.cos(3.16*t)+.186*np.sin(11*t+r*4.76)+.09*rays
        tint=mix(green,gold,(m*.84*bell((r-.639)/.42)+.402*fire)[...,None])
        tint=mix(tint,stone,(.546*S(.711,.956,r))[...,None])
        light=(.94-.34*np.sin(t)+spikes)*(.467+.413*bell((r-.698)/.341)+.207*fire)
        color=tint*light[...,None]*S(.303,.331,r)[...,None]*S(.992,.876,r)[...,None]+V(.002,.0019,.0012)
        color*=np.clip(.914-.127*np.sin(t)+.039*rng.standard_normal(color.shape[:2]),.418,1.13)[...,None]
        # Iris crypts, a translucent inner rim and pigment on the raised fibres.
        ripple=np.cos(58.*t+3.073*np.sin(t*23.+r*3.81)+r*9.7)
        goldRays=(.166+.554*rays)*bell((r-.48)/.162)*.44
        color*=np.clip(1.+.12*ripple+.127*np.cos(t*116.+.72*np.cos(13*t)+r*21.)+.177*spikes,.38,1.32)[...,None]
        color+=np.maximum(0.,goldRays)[...,None]*V(.243,.119,.043)*S(.363,.421,r)[...,None]
        color*=np.clip(.774-.419*np.sin(t)*r+.172*rng.standard_normal(color.shape[:2]),.118,1.17)[...,None]
        pigment=.274+.337*np.cos(9.68*t)+.148*np.sin(t*26.+r*3.731)
        color+=V(.076,.054,.038)*(np.maximum(0.,pigment)*S(.395,.582,r)*S(.847,.684,r))[...,None]
        flecks=gaussian_filter1d(rng.standard_normal(color.shape[:2]),1.116,axis=0)
        striae=np.sin(36*t+1.3*np.sin(14*t+17*r)+.918*np.cos(9*t+21*r))
        color*=np.clip(1.+.127*striae+.219*flecks,.556,1.43)[...,None]
        color+=V(.041,.045,.015)*(S(.42,.647,r)*S(.979,.761,r)*bell((np.sin(t)+.38)/.699))[...,None]
        self.add('Iris'+k,meshgrid(iris,True,True),color.reshape(-1,3))
        a=r*span*1.036
        q=np.sqrt((radius+.007)**2-a*a)+.064*(1.-r*r)**2
        shell=e+g*q[...,None]+h*(np.cos(t)*a)[...,None]+v*(np.sin(t)*a)[...,None]
        self.add('Cornea'+k,meshgrid(shell,True,True),(.014,.011,.007))
        # Lids transition from the wet edge to the cheek at a measured depth.
        theta=np.linspace(0.,2*pi,152,endpoint=False)
        c=np.cos(theta);sn=np.sin(theta)
        w=.918*c
        arc=sn*np.where(sn>0.,.618,.741)*(.888+.112*np.abs(sn))+.108*c-.032
        def proj(w,h,p):return e+b*w[:,None]+u*h[:,None]+n*p[:,None]
        d=self.p-e
        P=d@n
        ok=(np.abs(P)<1.991)&(np.abs(d@b)<2.043)&(np.abs(d@u)<2.326)
        tree=cKDTree(np.stack([d[ok]@b,d[ok]@u],axis=1))
        def at(w,h):
            indices=tree.query(np.stack([w,h],axis=1),k=6)[1]
            return gaussian_filter1d(P[ok][indices].max(1),2.58,mode='wrap')
        orig=np.sqrt(np.maximum(.042,(radius+.009)**2-w*w-arc*arc))
        outer_w=w+.627*c
        outer_h=arc+.638*sn+.073*c
        outer_l=at(outer_w,outer_h)
        wet=[];surround=[]
        for offset,depth in ((-.019,-.14),(-.012,-.04),(.0,.027),(.018,.037),(.035,.041),(.049,.042),(.066,.019),(.086,.004)):
            wet.append(proj(w+offset*c,arc+offset*sn,orig+depth+np.maximum(0.,-c)*offset*.866))
        self.add('Waterline'+k,meshgrid(np.stack(wet),True,s>0),(.009,.005,.006))
        for v0 in np.linspace(0.,1.,18):
            alpha=S(0.,1.,v0)
            l2=mix(orig+.041+.082*np.maximum(0.,-c),outer_l-.156,alpha)
            l2+=.028*np.sin(v0*pi)+.072*bell((v0-.26)/.265)*np.maximum(sn,0.)
            surround.append(proj(mix(w+.062*c,outer_w,v0),mix(arc+.061*sn,outer_h,v0),l2))
        shade=mix(V(.011,.006,.004),V(.386,.319,.207),S(.016,.302,np.linspace(0,1,len(surround)))[:,None,None])
        self.add('Eyelid'+k,meshgrid(np.stack(surround),True,s>0),np.broadcast_to(shade,np.array(surround).shape).reshape(-1,3))
        self.add('Waterline'+k,tube([wet[3][76],e-b*1.064-u*.328+n*.691,e-b*1.259-u*.457+n*.824],[.09,.067,.006],axis=n,count=14),(.014,.007,.007))
    def mouth(self):
        add=self.add
        x=np.linspace(2.04,5.834,122)
        about=pchip(x,[(2.02,3.618,-.011,.218,.098),(2.61,3.286,-.047,.273,.13),
             (3.08,2.763,-.027,.241,.161),(3.77,2.196,-.063,.246,.149),(4.325,1.921,-.043,.246,.125),
             (4.877,1.716,-.025,.227,.129),(5.32,1.51,-.041,.216,.131),(5.663,1.028,-.017,.198,.113),
             (5.813,.465,-.024,.193,.095),(5.834,.0,.004,.191,.08)])
        y,dz,dy,r=about.T
        t=np.linspace(0.,2*pi,20,endpoint=False)[None,:]
        for s in (-1,1):
            for upper in (True,False):
                if upper:
                    x0=x;y0=y*.984;z0=lip(x+.197)+dz-.021
                else:
                    y0=y*.889
                    front=4.589+.966*np.sqrt(np.maximum(.01,1.-(y0/1.801)**2))
                    x0=mix(x-.026,front,S(4.797,5.641,x))
                    z0=lip(x+.19)+dz-.147
                vy,vx=np.gradient(x0),-np.gradient(y0)
                vy[-1]=0.
                gg=np.hypot(vx,vy)
                # A delicate cupid's bow between the two whisker pads.
                sn=S(4.17,5.347,x)
                crease=-2.454-.097*bell((y-.824)/.62)+.06*S(1.32,1.754,y)
                z0=mix(z0,crease-(0. if upper else .118),sn)
                x0-=sn*(.168 if upper else .183)
                span=dy*(.659 if upper else .61)
                lipR=r*(1.-.507*sn)
                c=xyz(x0[:,None]+(span*vx/gg)[:,None]*np.cos(t),
                     s*(y0[:,None]+(span*vy/gg)[:,None]*np.cos(t)),z0[:,None]+lipR[:,None]*np.sin(t))
                add('Upper lip' if upper else 'Lower lip',meshgrid(c,True,s<0),(.007,.004,.004))
            u=np.linspace(0.,1.,27)[None,:]
            v=np.linspace(0.,1.,13)[:,None]
            xx=1.91+2.28*u-.31*np.sin(np.pi*v)*u
            yy=s*(2.943-1.534*u-.098*np.sin(np.pi*v)+.028*np.cos(u*pi*4.))
            zz=lip(xx)+.38-.847*v
            c=np.broadcast_to(V(.062,.012,.016)*(1.-np.sin(pi*v)[:,None,:]*.45),(13,27,3)).reshape(-1,3)
            add('Cheek pocket',meshgrid(xyz(xx,yy,zz),False,s<0),c)
        add('Throat',oval(V(2.357,0,-1.994),[1.184,2.51,.997],ry(-7.)),(.033,.004,.008))
        add('Palate',oval(V(3.59,0.,-1.934),[1.88,1.468,.48],ry(5.3),w=49,h=22),(.121,.021,.024))
        tongue,faces=oval(V(3.619,0.,-2.729),[1.638,1.069,.327],ry(7.),w=77,h=45,shape=.864)
        tx,ty,tz=tongue.T
        groove=bell(ty/.082)*S(3.51,4.364,tx)*S(-2.95,-2.493,tz);tz-=.068*groove
        add('Tongue',(tongue,faces),V(.241,.061,.076)*(1.-.423*groove[:,None]))
    def teeth(self):
        # Adult dental arcade, tapered canine pairs and a small lower premolar row.
        for upper in (True,False):
            label='Upper' if upper else 'Lower'
            direction=-1. if upper else 1.
            def tooth(x,y,z,d,r,kind,lean):
                pts=[[x+lean*(v-.172)-.122*v*v*r/.157,y*(1.-.064*v),z+direction*d*v]for v in [0,.136,.353,.581,.793,1.]]
                rad=np.array([.78,1.,.839,.602,.358,.039])*r
                if kind!='canines':rad=np.array([.741,1.,.968,.864,.456,.043])*r
                g,f=tube(pts,rad,axis=Y,w=19,count=26,taper=.847)
                stain=S(.26,.93,((g[:,2]-z)/d)*direction)
                c=mix(V(.426,.315,.192),V(.821,.747,.588),stain[:,None])
                self.add(label+' '+kind,(g,f),c)
            for s in (1,-1):
                pts=[[2.21,2.054*s,-2.092],[3.016,1.878*s,-2.164],[3.85,1.577*s,-2.292],[4.688,1.284*s,-2.287],[5.038,.919*s,-2.292],[5.309,0,-2.291]]
                if not upper:pts=[[x-.163,y*.887,z-.511] for x,y,z in pts]
                self.add(label+' gum',tube(pts,[.204,.209,.182,.171,.183,.145],axis=Z,w=20,count=55),(.124,.016,.019))
                tooth(5.047 if upper else 4.794,s*(1.071 if upper else .903),-2.245 if upper else -2.894,.963 if upper else .821,.205 if upper else .173,'canines',-.072 if upper else .214)
                for i in range(3):
                    y=(.116+.218*i)*s
                    tooth((5.383 if upper else 5.109)-.051*i*i*.6,y,-2.326 if upper else -2.826,.261 if upper else .243,.114,'teeth',.088 if upper else .087)
                for i in range(4 if upper else 3):
                    x=(4.436 if upper else 4.161)-i*.483
                    y=s*(1.31+.175*i)*(.901 if not upper else 1.)
                    tooth(x,y,lip(x)+(.269 if upper else -.379),[.375,.514,.559,.367][i],.201,'teeth',-.042)
                    tooth(x-.181,y,lip(x)+(.211 if upper else -.361),.345,.132,'teeth',-.032)
    def paws(self):
        for s in (-1,1):
            for front in (True,False):
                k=('Fore' if front else 'Hind')+side(s)
                x,y=pawdef(front,s)
                for i in range(4):
                    p,theta,l=toe(front,s,i)
                    # The toe already encodes its side. Keep the claw on that toe's axis.
                    rot=rz(theta)
                    # Curved retractile claws. Their roots stay inside the terminal phalanges.
                    curve0=V([.458,0,.416],[.719,0,.408],[.987,0,.302],[1.223,0,.121],[1.36,0,-.129],[1.422,0,-.392])
                    claw=tube(p+(curve0*V(l,l,1))@rot.T,[.121,.177,.153,.111,.068,.012],axis=Y,count=21,w=17,taper=.756)
                    self.add('Claws '+k,claw,(.283,.231,.172),False)
                    self.add('Pads '+k,oval(p*V(1.,1.,0.)+V(.102,0,.229),[.53*l,.346*l,.231],rot,w=23,h=15,shape=.839),(.044,.025,.028),False)
                self.add('Pads '+k,oval(V(x+.494,y,.266),[1.027*l,.887*l,.266],w=32,h=19,shape=.818),(.052,.031,.036),False)
                if front:
                    self.add('Carpal pad'+side(s),oval(V(x-1.106,y,4.38),[.358,.544,.458],ry(14.1)),(.032,.023,.022),False)
                    self.add('Dewclaw'+side(s),tube([[x-.289,y-s*1.083,3.824],[x+.019,y-s*1.164,3.443],[x+.072,y-s*1.193,3.092]],[.139,.105,.012],axis=Y,count=13),(.135,.117,.091),False)
def run():
    d=Detail(np.load(CACHE/'body.npz')['p'])
    d.nose()
    for sign in (-1,1):d.eyes(sign)
    d.mouth();d.teeth();d.paws()
    d.finish()
if __name__=='__main__':run()
