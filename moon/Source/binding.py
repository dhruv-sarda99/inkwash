"""Painted anatomical fades on the connected skin, relaxed over the quad graph."""
from skeleton import *
from surface import adj
from scipy.spatial import cKDTree
def weights(p,f):
    bones=skeleton();labels=list(bones)
    W=np.zeros((len(p),len(bones)),'f')
    x,y,z=p.T
    W[:,0]=1.
    def fade(name,alpha):
        a=sat(alpha)
        W[:]*=(1.-a[:,None])
        W[:,labels.index(name)]+=a
    fade('Lumbar',S(-15.472,-5.071,x))
    fade('Waist',S(-9.34,-.177,x))
    fade('Thorax',S(-4.449,4.21,x))
    fade('Chest',S(.94,9.11,x))
    t=np.linspace(0.,1.,809)
    points=tail(t)
    dst,idx=cKDTree(points).query(p)
    alpha=S(-16.46,-19.266,x)*S(3.11,1.33,dst)
    take=np.flatnonzero(alpha>.00001)
    u=np.clip(t[idx[take]]*19.-.5,0,17.999999)
    W[take]*=(1.-alpha[take,None])
    for i in range(19):
        W[take,labels.index('Tail.%02d'%(i+1))]+=alpha[take]*np.maximum(0.,1.-abs(u-i))
    for s in (-1,1):
        lat=s*y
        front='Front'+side(s)+'.'
        back='Back'+side(s)+'.'
        patch=S(.56,2.79,lat)*S(2.431,6.997,x)*S(14.971,11.931,x)*(1.-alpha)
        fade(front+'Socket',.483*patch*S(25.611,18.78,z)*S(2.687,4.126,lat))
        fade(front+'Pivot',.94*patch*S(24.94,18.743,z)*S(1.441,3.929,lat))
        lead=S(.036,1.086,lat)*S(2.981,6.56,x)
        shoulderMask=S(20.08+.31*(x-8.8),13.48,z)
        exposed=S(1.347,3.429,lat)
        fade(front+'Upper',lead*shoulderMask*(.68+.32*exposed))
        fade(front+'Lower',lead*S(14.076,10.825,z+.279*(x-8.691)))
        fade(front+'Hock',lead*S(6.316,3.724,z-.112*(x-10.)))
        fade(front+'Paw',lead*S(2.821,1.754,z-.21*np.maximum(-.319,x-pawdef(True,s)[0])))
        rear=S(-2.92,-10.,x)*S(.016,2.567,lat)*(1.-alpha)
        fade(back+'Socket',rear*S(25.,19.81,z)*.557)
        fade(back+'Pivot',rear*S(24.12,18.13,z)*.617)
        fade(back+'Upper',rear*S(23.64,15.046,z+.125*(x+12.517))*(.65+.35*S(1.13,4.046,lat)))
        lead=S(.032,1.003,lat)*S(-2.02,-6.362,x)*(1.-alpha)
        fade(back+'Lower',lead*S(14.596,10.851,z-.303*(x+11.76)))
        fade(back+'Hock',lead*S(8.624,5.272,z+.298*(x+15.669)))
        fade(back+'Paw',lead*S(2.935,1.761,z-.25*np.maximum(-.401,x-pawdef(False,s)[0])))
    q=F(p);h,a,b=q.T
    fade('Neck',S(6.215,12.336,x-.157*(z-21.))*S(16.41,22.831,z))
    fade('Atlas',S(7.887,12.927,x+.417*(z-21.))*S(19.36,26.725,z))
    fade('Skull',S(-5.021,.817,h+.378*np.minimum(0.,b))*S(20.63,23.671,z))
    for s in [-1,1]:
        fade('Ruff'+side(s),.33*S(2.87,4.277,a*s)*S(-1.,1.11,h)*S(4.13,2.773,h)*S(1.179,-.232,b)*S(-4.619,-2.681,b))
        base,d,out,up=earframe(s)
        t=(q-base)@up
        scale=S(3.12,1.483,abs(h-.428))
        fade('Ear'+side(s),S(.625,1.936,s*a)*S(1.169,2.946,b)*scale*S(.071,1.857,t))
    # Blend the cheek behind the opening. Give each side of the free edge to
    # the correct bone without splitting weights on neighbouring cheek vertices.
    pad=.359*S(4.12,5.879,h)*S(-.46,-1.639,b)
    h0=h+pad
    bz=b-.105*S(4.07,5.437,h0)*S(-2.31,-3.455,b)
    border=bz-lip(h0)+.084
    width=.042+1.04*S(3.198,1.713,h)
    lower=S(width,-width,border)
    # The chin and the lip move with the teeth. Use height in the head's
    # local frame so that changing the neck cannot leave chin hair behind.
    # The soft transition is at the throat, behind the jaw hinge.
    fade('Jaw',lower*S(-.628,3.652,h)*S(-6.15,-3.90,b))
    A=adj(p,f)
    count=np.asarray(A.sum(axis=1)).clip(min=1)
    alpha=.624*(1.-S(1.1,3.013,h))+.129*S(1.1,3.013,h)
    for j in range(9):
        for k in range(0,len(bones),8):
            view=W[:,k:k+8]
            view+=alpha[:,None]*((A@view)/count-view)
    W[W<.0015]=0.
    W=W/W.sum(1,keepdims=True)
    assert np.isfinite(W).all() and np.abs(W.sum(1)-1.).max()<1.e-5
    return W,labels
if __name__=='__main__':
    with np.load(CACHE/'body.npz')as data:p,f=data['p'],data['f']
    W,labels=weights(p,f)
    print('Skin weights',W.shape,'worst sum',np.abs(W.sum(1)-1.).max(),flush=True)
    print('Vertex counts',[(l,int(np.sum(W[:,i]>.1)))for i,l in enumerate(labels)],flush=True)
    top=np.argpartition(-W,5,axis=1)[:,:5]
    val=np.take_along_axis(W,top,axis=1)
    val=val/val.sum(axis=1,keepdims=True)
    np.savez(CACHE/'bind.npz',labels=labels,ids=top.astype('i'),w=val)
