"""Spot whiskers, orbital down and eyelashes. The wet lid stays uncovered."""
from coat import *
from scipy.spatial import cKDTree
from scipy.ndimage import gaussian_filter1d
rng=np.random.default_rng(1105534)
def uvmap(ids,u,v):
    return cast(np.stack((ids%1000+.08+.84*u,ids//1000+.08+.84*v),axis=1)*.001)
def store(name,p,w,c,uv,ids):
    print(name,len(w),flush=True)
    np.savez(CACHE/('coat-'+name+'.npz'),p=cast(p),w=cast(w),tint=cast(c),uv=cast(uv),ids=ids.astype('i'))
def whiskers(raw):
    p,f=raw['p'],raw['f']
    where=np.flatnonzero((p[f[:,0],0]>root[0]-1.35)&(p[f[:,0],2]>root[2]-4.16))
    q=F(p[f[where][:,[0,2]]].mean(axis=1))
    search=cKDTree(q)
    data=[]
    def hair(start,s,width,c,L,dx,dz,sweep,lift):
        j=search.query(start*lateral(s))[1]
        t=np.linspace(0,1.,8,dtype='f')
        pp=q[j]+xyz(t*dx+sweep*(3.18*t*(1.-t)),s*(L*t+.018*np.sin(t*2.541)),dz*t+lift*np.sin(t*pi*.814)-.078*t*t)
        data.append((H(pp),width,c,where[j]))
    u=rng.uniform
    for s in (1,-1):
        # Mystacial rows spread in a shallow fan. Long tips turn away from the pads.
        for k in range(4):
            for i in range(5):
                x=6.233-.211*i+.009*k+u(-.031,.04)
                y=.974+.275*i+.021*k
                z=-2.263+.214*k+.054*i+u(-.066,.081)
                length=u(3.316,4.728)+.19*i+.219*k
                if k==0:length*=.83
                sweep=u(.192,.468);lift=u(.121,.462)+.111*k
                dx=.737-.242*i+u(-.263,.181)-.068*k
                fall=u(-.581,.456)+.987*k-3.247
                shade=u(.44,.923)
                if i in (0,1) and k in (2,3):shade*=.446
                hair(V(x,y,z),s,u(.0051,.0093),V(shade,shade*.971,shade*.913),length,dx,fall,sweep,lift)
        for i in range(7):
            a=V(3.11+u(-.39,.37),2.15+u(-.41,.62),1.986+u(-.294,.253))
            L=u(1.82,3.111)
            shade=u(.113,.591)
            hair(a,s,u(.0041,.0068),V(shade,shade*.942,shade*.908),L*.77,u(-.678,.772),u(1.11,2.014),.711,.363)
        for i in range(7):
            a=V(.966+u(-.61,.832),4.536,-.212+u(-.91,.611))
            hair(a,s,.0066,V(.378,.36,.324),u(1.362,3.312),u(-3.17,-1.39),u(-1.511,.696),u(.012,.217),u(.091,.342))
    P,w,c,k=map(np.array,zip(*data))
    store('whiskers',P,w,c,uvmap(k,.5,.5),k)
def eyes(raw):
    for name,a,b in raw['group']:
        if not name.startswith('Eyelid'):continue
        s=1 if name.endswith('L') else -1
        a=int(a);b=int(b)
        p=raw['p'][a:b]
        f=raw['f'];f=f[(f[:,0]>=a)&(f[:,0]<b)]-a
        count=5723 if EDITION!='full' else 14721
        ids=rng.integers(len(f),size=count)
        u,v=rng.uniform(.001,.999,(2,count))
        lower=np.minimum(u,v)
        weight=np.stack([1.-np.maximum(u,v),u-lower,lower,v-lower],axis=1)
        points=p[f[ids]]
        center=F((points*weight[:,:,None]).sum(1))
        n,h,r=eyeAxes(s)
        d=center-eye*lateral(s)
        wid=d@h;high=d@r
        outward=unit(wid[:,None]*h+1.23*high[:,None]*r)
        cover=ids//152/17.
        normals=unit(np.cross(points[:,2]-points[:,0],points[:,3]-points[:,1]))@headR
        normals=normals*np.where(dot(normals,n)[:,None]<0.,-1.,1.)
        g=unit(outward+.094*normals+.15*n-X*.13+V(0,.092*s,.032)+rng.normal(0.,.131,size=center.shape))
        length=(rng.uniform(.112,.299,size=count)+cover*.172)*(.38+.62*S(.04,.34,cover))
        c=mixc(V(.009,.007,.006),V(.022,.0241,.027),S(.07,.62,cover))
        c=mixc(c,V(.048,.044,.041),S(.83,.985,rng.random(count))*.69)
        c*=rng.uniform(.37,1.68,size=count)[:,None]
        # Cream fibres rim the dark wet lid. The contour fades into the temple.
        inkW=palette(H(center),normals@headR.T)
        eye_highlight=V(.667,.581,.439)*rng.uniform(.547,1.24,size=count)[:,None]
        inkW=mixc(inkW,eye_highlight,.278*S(.034,.17,cover)*S(.637,.174,cover))
        wing=S(.701,.961,wid)*S(.524,.293,np.abs(high-.184))*S(1.369,.942,wid)
        inkW=mixc(inkW,V(.012,.007,.005),wing*.984)
        inner=S(-.712,-.876,wid)*S(.376,-.032,high)*S(-.773,-.449,high)
        inkW=mixc(inkW,V(.039,.017,.009),inner*.887)
        c=mixc(c,inkW,S(.03,.193,cover))
        c=mixc(c,V(.016,.011,.008),S(.111,.014,rng.random(count))*.791)
        rad=rng.uniform(.0028,.00574,size=count)
        path=np.stack([H(center+(t*(g+outward*.122*t))*length[:,None])for t in (0.,.256,.511,.775,1.)],1)
        store('brow'+side(s),path,rad,c,uvmap(ids,u,v),ids)
if __name__=='__main__':
    whiskers(dict(np.load(CACHE/'body.npz')))
    eyes(dict(np.load(CACHE/'parts.npz')))
