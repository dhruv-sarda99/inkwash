"""Surface groom with rooted guard hairs, kemp, fine underfur and long ear furnishings."""
from coat import *
from scipy.spatial import cKDTree
from time import perf_counter
def density(p):
    a,b,h=p.T
    x,y,z=F(p).T
    front=S(9.419,13.386,a)*S(18.98,23.,h)
    return 311.+front*(359.+507.*S(1.,4.,x))+207.*S(5.17,1.91,h)+146.*S(25.,29.,h)
def guide(pts,normal):
    a,b,h=pts.T
    q=F(pts)
    x,y,z=q.T
    side=abs(y)
    sign=np.sign(y)
    lats=abs(b)
    n=normal
    w=S(8.063,12.648,a)*S(18.784,22.352,h)
    back=S(19.,24.,h)
    d=xyz(-.892-.27*back,.327*b/5.,-.983+.987*back+.355*S(14.6,11.4,h))
    length=(2.084+.391*back+.258*S(4.,10.,a)+.1*noise(pts,.82))
    lift=.252+.163*S(17.,10.,h)
    # Sternum whorl and shoulder.
    bib=S(7.61,12.04,a)*S(11.1,16.01,h)*S(4.16,1.754,lats)
    d=mixc(d,xyz(-.016,.35*b,-1.459),bib)
    length+=.129*bib
    limb=S(16.,8.,h)+.476*S(19.26,14.,h)*S(2.1,4.,lats)
    d=mixc(d,xyz(.126*np.sin(h*.574),b*.029,-1.),limb)
    length=mix(length,.847+.542*S(3.,10.,h),sat(limb))
    lift=mix(lift,.215,sat(limb))
    toes=S(3.919,1.638,h)
    length=mix(length,.378+.19*S(.28,1.59,h),toes)
    d=mixc(d,xyz(.93,.286*np.sin(b*5.6),-.66),toes)
    # Follow the rest-space tangent around the distal bend.
    wh=a<-15.77
    if wh.any():
        t=np.linspace(0.,1.,1201)
        path=tail(t)
        D,I=cKDTree(path).query(pts[wh])
        f=S(-16.43,-19.027,a[wh])*S(2.94,1.8,D)
        d[wh]=mixc(d[wh],unit(np.gradient(path,axis=0)[I]),f)
        length[wh]=mix(length[wh],1.701+.139*np.cos(3*t[I]),f)
        lift[wh]=mix(lift[wh],.336+.257*S(.857,1.,t[I]),f)
    # Nose up to the poll, cheek fans down and back, soft muzzle down to the lip.
    fh=xyz(-.91,.477*sign,-.811+.846*S(-1.77,3.21,z))
    brow=S(-.348,1.122,z)*S(-.562,3.241,x)
    fh=mixc(fh,xyz(-.833,.214*y,.967),brow)
    face=S(.51,3.989,x)*S(4.08,1.14,side)
    fh=mixc(fh,xyz(-.452,.265*y,1.027),face*S(-1.147,.408,z))
    frac=bell((side-1.239)/1.933)*S(2.84,4.496,x)*S(-.619,-1.434,z)
    fh=mixc(fh,xyz(-.66,.698*sign,-.571),frac)
    tchin=S(-2.257,-2.928,z)*S(.721,4.3,x)
    fh=mixc(fh,xyz(-.78,.242*sign,-.786),tchin)
    # Follow the almond of the orbit so short facial hairs do not cross the eye.
    a0=side-eye[1]
    z0=z-eye[2]-.164*a0
    r=np.hypot(a0*.93,z0)
    orbital=S(1.932,1.211,r)*S(1.861,3.,x)
    fh=mixc(fh,xyz(-.329,a0*sign,z0),.883*orbital)
    L=1.051+.229*S(2.,4.397,side)*bell((z+.479)/2.064)
    L=mix(L,.677+.111*S(1.816,3.459,side),S(1.,3.108,x))
    L=mix(L,.224+.138*S(.58,1.988,side),face)
    L=mix(L,.302+.271*S(.352,1.587,side),frac)
    L=mix(L,.59,tchin)
    L=mix(L,.262,orbital)
    L=mix(L,.462+.243*S(1.,1.8,side),S(1.74,2.669,z)*S(1.397,2.73,x)*S(2.11,1.35,side))
    L=mix(L,.332,S(4.217,5.67,x))
    L+=.146*S(4.536,5.821,x)*S(.214,.746,side)*bell((z+2.233)/.411)
    L*=1.-.248*S(2.71,4.011,z)*S(2.474,1.117,side)
    flift=.413-.184*S(.866,3.446,x)+.147*frac+.056*orbital
    short=S(1.01,2.812,x)*S(2.233,3.11,side)*S(-2.725,-1.128,z)*S(2.486,1.012,z)
    L*=1.-.24*short
    fh=mixc(fh,xyz(-.791,.917*sign,-.297),short*.82)
    ear_zone,t,v,cap=ear(pts)
    aperture=ear_zone*S(.031,.359,cap)*S(.937,.591,abs(v))
    f=(ear_zone*S(.033,.207,t))
    tuft=S(.811,.95,abs(v))*S(.93,.6,t)
    fe=xyz(-.127,sign*(.524-v*.782),.769)
    fe=mixc(fe,xyz(.238,-v*sign*1.214+.179*sign,.463),tuft*.819+.783*aperture)
    fh=mixc(fh,fe,f)
    L=mix(L,.21-.054*t+.317*tuft+.984*aperture,f)
    L*=1.-.55*S(5.472,6.664,z)
    flift=mix(flift,.305+.391*aperture,f)
    d=mixc(d,fh@headR.T,w)
    length=mix(length,L,w)
    lift=mix(lift,flift,w)
    # Tangent projection and curl direction are fixed in rest coordinates.
    tangent=unit(d-dot(n,d)[:,None]*n)
    keep=S(.017,.587,h)
    keep*=1.-.349*w*aperture
    keep*=1.-w*S(1.251,.81,r)*S(1.98,2.97,x)
    keep*=1.-w*S(2.,3.579,x)*S(.116,.023,abs(z-lip(x)))*.798
    keep*=1.-w*S(5.246,5.693,x)*S(.939,.739,side)*S(-1.833,-1.659,z)*S(-.917,-1.097,z)
    return tangent,lift,np.clip(length,.142,3.4),sat(keep)
def sample_roots(raw,scale=1.,seed=4313,bust=False):
    p=raw['p'];f=raw['f'];n=raw['n']
    v0,v1,v2,v3=p[f].transpose(1,0,2)
    weight=.5*norm(np.cross(v2-v0,v3-v1))*density(v0)*scale
    if bust:weight*=S(11.,14.,v0[:,0])*S(18.,22.,v0[:,2])
    rng=np.random.default_rng(seed)
    ids=np.repeat(np.arange(len(f)),np.floor(weight+rng.random(len(weight))).astype('i'))
    rng.shuffle(ids)
    u,v=rng.uniform(.003,.997,(2,len(ids))).astype('f')
    # Root barycentrics use the same diagonal as Blender's quad interpolation.
    a=np.minimum(u,v);b=np.maximum(u,v)
    corner=f[ids]
    wgt=np.stack([1.-b,u-a,a,v-a],axis=-1)
    def transfer(values):return cast((values[corner]*wgt[:,:,None]).sum(axis=1))
    roots=transfer(p);N=unit(transfer(n))
    # Each surface patch has an independent island in a non-overlapping UV atlas.
    uv=np.stack((ids%1000+.08+.84*u,ids//1000+.08+.84*v),axis=1)*.001
    return roots,N,cast(uv),ids.astype('i')

def groom(p,n,uv,ids,rng,scale,part):
    tangent,lift,span,keep=guide(p,n)
    valid=(rng.random(len(p))<keep)&(norm(n)>.916)
    p,n,tangent,lift,span,uv,ids=[x[valid]for x in(p,n,tangent,lift,span,uv,ids)]
    total=len(p);count=min(total,max(int(total*.042*scale**-.686),38))
    rngN=lambda l:rng.standard_normal(l).astype('f')
    tr=cKDTree(p[:count])
    near,j=tr.query(p)
    same=cast(S(.47*span,.062*span,near)*S(.42,.857,dot(n,n[j])))
    vec=p[j]-p
    lock=rngN(count)[j]
    sway=unit(np.cross(n,tangent))
    side=noise(p,(.516,.172,.219),19.)
    tangent=unit(tangent+sway*(.092*side+.109*lock+rngN(total)*.083)[:,None])
    tangent=unit(mixc(tangent,tangent[j],.44*same))
    levels=rng.random(total)
    down=levels<.4
    fly=levels>.938
    lift=np.clip(lift*(1.+.116*lock+.18*rngN(total))+.124*down+.073*fly,.101,1.3)
    direction=unit(tangent+lift[:,None]*n)
    length=span*np.clip(.967+.088*lock+.18*rngN(total),.396,1.586)*np.where(down,.623,np.where(fly,1.249,1.))
    tilt=noise(p,(.216,.173,.267),27.49)
    curl=sway*(.075*rngN(total)+.087*tilt+.067*lock)[:,None]
    bend=-.279*n*lift[:,None]+curl-Z*(.131*S(.42,2.34,length))[:,None]
    attract=(vec-dot(vec,direction)[:,None]*direction)*(.467*same)[:,None]
    phase=rng.uniform(0.,2.*pi,total)
    spine=[]
    for v in (0.,.215,.494,.77,1.):
        kink=(np.sin(phase+v*7.59)-np.sin(phase))*(.007+.025*down)
        v0=p+(v*length)[:,None]*(direction+(v-.322)*bend+sway*kink[:,None])+attract*v**1.246
        v0[:,2]=np.maximum(v0[:,2],.003)
        spine.append(v0)
    width=(.0037+.00164*S(.326,1.76,span))*(.77+.38*rng.random(total))*(scale**(-.337))
    width*=np.where(down,.911,np.where(fly,.832,1.))
    dye=palette(p,n)
    # Local mixtures of banded agouti hair and pigment-rich guard hairs. The
    # rib and shoulder bars stay firmly attached through the skin's root UVs.
    q=F(p)
    x,y,z=q.T
    light=dye.mean(1)
    m=S(.28,.695,light)
    var=np.clip(.731+.361*lock+.548*rngN(total)+.265*side,.022,2.34)
    c=dye*mix(var,.968+.132*rngN(total),m)[:,None]
    fiber=rng.random(total)
    silver=S(.901,.993,fiber)*(.183+.449*fly+.039*down)*(1.-m)
    silver*=.534+.38*S(.025,.192,light)
    c=mixc(c,V(.657,.621,.554),silver)
    c=mixc(c,V(.0071,.0069,.0081),S(.323,.127,fiber)*.973*(1.-m*.853))
    c=mixc(c,V(.426,.263,.151),S(.812,.871,fiber)*S(.91,.873,fiber)*.242*S(.019,.064,light)*(1.-m))
    # Light guard hairs catch the edge of the ear. The inner fan is less dense.
    face=S(18.,22.,p[:,2])*S(12.9,16.81,p[:,0])
    plane=face*S(-1.691,-.686,z)*S(4.513,2.163,z)*S(4.766,3.455,abs(y))
    grain=S(.027,.115,light)*S(.548,.389,light)
    c=mixc(c,V(.715,.613,.458),plane*grain*S(.754,.946,fiber)*.785)
    c=mixc(c,V(.062,.039,.026),plane*grain*S(.513,.336,fiber)*.39)
    stripe=band(z,.689-.046*(abs(y)-2.693),.114+.049*S(3.241,4.11,abs(y)))
    c=mixc(c,V(.0066,.0051,.0041),stripe*face*S(2.379,2.817,abs(y))*S(-.221,1.692,x)*.947)
    area,t,v,cap=ear(p)
    pale=area*S(-.021,.309,cap)*S(.937,.572,t)
    c=mixc(c,V(.433,.369,.272),pale*(.118+.686*S(.536,.928,fiber)))
    c=mixc(c,V(.722,.664,.559),pale*(.018+.961*S(.827,.92,fiber))*S(.151,.353,t))
    edge=area*S(.123,.291,t)*S(.936,.792,t)*band(v,-.818,.151)*S(.028,.299,cap)
    c=mixc(c,V(.76,.631,.493),edge*(.73+.23*fiber))
    # A few pale hairs project diagonally across the concavity of each ear.
    # Preserve their original skin root and interpolate the tips with the ear.
    if part=='mask':
        rngFan=np.random.default_rng(91046)
        for sign in (-1,1):
            origin,normal,across,up=earframe(sign)
            forward=normal@headR.T
            inside=(n@forward)>.045
            chosen=(np.sign(y)==sign)&inside&(area>.57)&(cap>.143)&(v>-.777)&(v<.913)&(t>.231)&(t<.907)
            chosen&=rngFan.random(total)<.397
            idx=np.flatnonzero(chosen)
            u=t[idx]
            edgeRoot=np.sign(v[idx])
            high=rngFan.standard_normal(len(idx))
            length=ear_width(u)*rngFan.uniform(.537,1.247,len(idx))
            w=(.226+high*.149+edgeRoot*.203+.093*np.sin(u*37.))
            radius=.44+.29*rngFan.random(len(idx))
            for k,a0 in enumerate((.215,.494,.77,1.),1):
                dist=a0*length
                flow=across*(-edgeRoot[:,None])+w[:,None]*up+radius[:,None]*normal*(1.-.53*a0)
                flow+=up*(.142*np.sin(u*61+a0*4.7)-.118*a0)[:,None]
                spine[k][idx]=p[idx]+dist[:,None]*(flow@headR.T)
            c[idx]=V(.685,.589,.472)*rngFan.uniform(.119,.961,(len(idx),1))
            width[idx]*=.713
    c=np.clip(c,.0013,1.)
    result=dict(p=cast(np.stack(spine,1)),w=cast(width),tint=cast(c),uv=uv,ids=ids)
    for key,arr in result.items():assert np.isfinite(arr).all(),key
    print('Groom',part,len(p),'mean',np.round(c.mean(0),3),flush=True)
    return result
def make(scale=.26):
    raw=dict(np.load(CACHE/'body.npz'))
    roots,N,uv,ids=sample_roots(raw,scale)
    rng=np.random.default_rng(51393)
    head=(roots[:,0]>11.5)&(roots[:,2]>20.44)
    for name,index in [('mask',head),('mantle',~head)]:
        data=groom(roots[index],N[index],uv[index],ids[index],rng,scale,name)
        np.savez(CACHE/('coat-'+name+'.npz'),**data)
if __name__=='__main__':make(float(sys.argv[1])if len(sys.argv)>1 else .259)
