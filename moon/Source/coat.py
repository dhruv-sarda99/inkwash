"""Coat markings live in rest space. Pigment and hair direction are independent of view."""
from frame import *
from scipy.ndimage import map_coordinates
rng=np.random.default_rng(7044)
tile=rng.normal(size=(49,37,44)).astype('f')
def noise(p,sz=1,offset=0):
    xyzs=p/np.asarray(sz,'f')+offset
    return map_coordinates(tile,xyzs.T,order=1,prefilter=False,mode='grid-wrap')

def mixc(a,b,t):return mix(a,b,sat(t)[...,None])
def ear(p):
    q=F(p)
    q[:,1]=abs(q[:,1])
    base,n,b,u=earframe(1)
    D=q-base;t=sat((D@u)/5.041)
    w=ear_width(t)
    bow,off,_=pinna(t)
    v=(D@b-off)/(w+.098)
    cap=(D@n)-(bow-.72*(1.-t)-.353*np.maximum(0.,1.-v*v))*(1.-.05*t)
    area=S(.016,.216,t)*S(1.253,.926,abs(v))*S(-1.78,-.42,cap)
    return area,t,v,cap
# Sable, ochre and cold grey hairs are interleaved. A hair's root colour is
# measured only once, before deformation. No camera projection or external maps.
def dye(rgb):return V(*rgb)**2.22
charcoal=dye((.112,.097,.091))
graphite=dye((.194,.174,.146))
cream=dye((.901,.86,.786))
ecru=dye((.791,.726,.607))
fallow=dye((.612,.49,.339))
silver=dye((.552,.521,.461))
def band(x,a,r):
    return S(1.137,.492,np.abs((x-a)/np.maximum(r,.017)))
def face(p,n,base,rough,shade):
    q=F(p)
    a,y,z=q.T
    b=abs(y)
    fuzz=rough*.089+shade*.058
    toss=noise(q,(.142,.124,.297),1.427)
    scratch=noise(q,(.054,.053,.143),10.17)
    bend=toss*.058+.126*rough+.047*np.sin(y*4.731+z*2.561)+scratch*.014
    right=q.copy();right[:,1]=b
    g,d,r=eyeAxes(1)
    delta=right-eye
    w=delta@d
    h=delta@r-.105*w
    ellipse=np.hypot(w,h*1.342)
    # A warm guard coat changes to a cool forehead and a sunlit cream tear tract.
    cold=S(.342,2.634,z)*S(3.177,1.016,b)
    c=mixc(base,fallow,.326+.231*rough)
    c=mixc(c,graphite,.389+.228*shade+.126*toss+.117*scratch)
    c=mixc(c,dye((.574,.544,.473)),cold*(.614+.14*rough))
    c=mixc(c,dye((.713,.543,.345)),.636*bell((b-2.372)/1.645)*S(1.139,2.264,z)*S(1.34,2.61,a))
    # Ink-dark interrupted crown bars. Give each bar different taper and breaks.
    x=b+bend+.089*(y<0.)*np.cos(z*2.681)+.036*np.sin(2.08*y+2.361*z)
    fld=S(.933,1.377,z)*S(-3.225,-.957,a)
    fac=S(3.286,1.317,z)
    b1=band(x,.112+.132*S(1.54,2.949,z),.101+.09*fac)*S(1.174,1.634,z)
    b2=band(x,.497+.424*S(1.58,3.478,z)-.113*S(3.182,4.1,z)+.051*np.sin(6.329*z),.167+.135*fac)
    b2*=S(1.473,1.951,z)*(.99-.432*bell((z-2.464)/.162))
    b3=band(x,1.462-.165*S(1.12,2.383,z)+.383*S(2.314,3.286,z),.147+.081*fac)
    b3*=S(1.063,1.385,z)*(.426+.694*S(2.94,2.08,z))
    b4=band(x,2.438-.446*S(1.442,3.148,z)+.041*np.cos(z*4.26),.174+.142*S(1.62,3.287,z))
    b4*=S(1.62,2.435,z)
    b5=band(x,.931+.241*S(1.92,2.794,z),.099)*S(2.97,2.429,z)*S(1.508,2.073,z)
    b6=band(x,2.734+.183*np.cos(z*2.771),.273)*S(1.52,2.274,z)
    pale=band(x,1.007,.234)*S(1.17,1.606,z)*S(2.617,1.7,z)
    c=mixc(c,ecru,pale*.769)
    c=mixc(c,charcoal,np.maximum.reduce([b1*.759,b2*.988,b3,b4*.866,b5*.824,b6*.667])*fld*(1.086+.144*toss+.112*rough))
    # Two bars trace the underlying zygoma at different heights.
    j=3.54-a
    cheek=S(2.171,3.334,b)
    high=z-.63-.135*j+.068*j*j+bend*.58
    middle=z+.344+.348*j-.037*j*j+.131*np.sin(j*1.64)+fuzz*.947
    low=z+1.069+.322*j-.036*j*j+.144*np.sin(j*1.4)+bend*.888
    runner=band(high,.081,.177+.164*S(.1,3.46,j))*cheek*S(-1.688,.022,a)
    brow=band(high,.412,.2)*cheek*S(.38,2.468,a)
    slash=band(middle,-.617,.136+.139*S(.32,3.19,j))*cheek*S(-2.036,-.244,a)
    cut=band(low,-.563,.216+.128*S(.164,3.341,j))*cheek*S(-1.974,-.388,a)
    c=mixc(c,ecru,brow*.52)
    c=mixc(c,charcoal,np.maximum.reduce([.987*runner,.83*slash,.692*cut])*(1.+.157*shade))
    # Light fur below the orbit and a dark furrow leading to the nose.
    cap=S(1.886,3.179,a)
    mask=cap*band(ellipse+fuzz,1.241,.237)*S(.791,-.213,h)
    brow0=cap*band(ellipse+fuzz,1.256,.269)*S(.214,.919,h)
    inner=S(-.539,-.917,w)*cap*bell((w+1.121)/.286)*bell((h-.206)/.85)
    c=mixc(c,cream,np.maximum.reduce([.489*mask,.156*brow0,.254*inner]))
    # Agouti bridge with darker cinnamon sides. The bridge reaches the leather.
    gate=S(2.552,3.743,a)
    bridge=S(1.148,.661,b-fuzz*.7)*S(1.92,.436,z)*gate
    top=bell((z-.341)/.977)
    c=mixc(c,dye((.519,.403,.261)),bridge)
    c=mixc(c,dye((.479,.403,.335)),bridge*top*.81)
    line=band(x+fuzz,.942+.081*z,.136)*S(.281,-.06,z)*S(-.847,-.361,z)*gate
    tract=band(x,1.027+.106*z,.137)*S(.493,-.06,z)*S(-.916,-.433,z)*gate
    c=mixc(c,charcoal,np.maximum(.613*line,.74*tract))
    red=bell((z+1.091)/.461)*S(1.212,.34,b)*S(4.298,5.429,a)
    c=mixc(c,dye((.437,.304,.206)),red*.589)
    # Light chin, whisker pads and single-point dark follicles.
    chin=S(-2.543,-3.104,z+fuzz)*S(.611,3.62,a)*S(2.613,1.429,b)
    muzzle=S(-1.134,-1.929,z+.082*(a-4.5)+.131*fuzz)*S(2.388,4.44,a)
    muzzle*=S(2.725,1.797,b+.083*shade)
    muzzle=np.maximum(muzzle,gate*S(.94,1.257,b)*S(-.708,-1.681,z)*S(2.811,1.921,b))
    muzzle*=1.-S(.985,.538,b)*S(-1.576,-.964,z)
    lowSide=S(-1.244,-2.817,z)*S(-.062,2.419,a)
    c=mixc(c,ecru,lowSide*.461)
    c=mixc(c,cream,muzzle*.858)
    c=mixc(c,dye((.81,.766,.674)),chin)
    for row in range(4):
        h0=-2.327+.209*row+.152*(b-.862)-.046*(5.392-a)
        near=S(4.077,4.767,a)*S(.306,.711,b)*S(2.441,1.863,b)
        line=bell((z-h0+fuzz*.286)/.083)
        freckle=band(np.cos(14.43*b-8.14*a+1.616*row),.649,.945)
        c=mixc(c,dye((.118,.099,.082)),near*line*(.894+.702*freckle))
    # Deepen the shading beneath the nose and along the upper lip.
    c=mixc(c,dye((.208,.127,.089)),S(.098,.018,b)*S(5.21,5.62,a)*S(-1.309,-1.734,z)*S(-2.679,-2.383,z))
    # The malar stripe exits the outer canthus. Its lower fork follows the
    # cheekbone, with short ticked hairs breaking up the two narrow light gaps.
    drift=.33*bend+.025*scratch+.026*np.cos(3.4*y+z)
    outer=S(2.262,2.619,b)*S(-1.078,1.922,a)
    cut=band(z+drift,.817-.132*(b-2.756)-.082*(b-3.)**2,.139+.051*S(2.684,3.841,b))
    under=band(z+drift,.45-.246*(b-2.81),.151)
    cheek=band(z+.816*drift,-1.403+.262*(b-2.514)-.081*(b-3.031)**2,.127+.046*S(3.,4.,b))
    second=band(z+drift,-1.902+.318*(b-2.494),.113+.145*S(2.912,4.012,b))
    c=mixc(c,ecru,outer*under*.48)
    c=mixc(c,charcoal,outer*np.maximum.reduce([cut,cheek*.748,second*.694]))
    # Dark tear tracks taper towards the warm bridge. Retain a fine pale crescent.
    eye_line=gate*S(.441,.071,z)*S(-.923,-.282,z)*band(b+.429*bend,1.019+.113*z,.197)
    outer_corner=S(2.008,3.181,a)*S(1.232,1.064,ellipse)*S(.582,.936,abs(w))*S(.683,.314,h)
    c=mixc(c,dye((.182,.118,.079)),np.maximum(.638*eye_line,.913*outer_corner))
    stripe=band(z+.247*drift,.719-.097*(b-2.631),.138+.069*S(3.42,4.021,b))
    sideburn=S(2.51,2.773,b)*S(-.413,1.7,a)*S(4.953,3.917,b)
    c=mixc(c,dye((.093,.069,.064)),stripe*sideburn)
    inner=S(-.713,-.907,w)*cap*bell((w+1.067)/.236)*bell((h+.349)/.437)
    c=mixc(c,dye((.18,.117,.071)),inner*.837)
    # Broken warm flecks between the eyes give the bridge its shorter agouti coat.
    dusty=gate*S(1.075,.383,b-.1*fuzz)*S(1.344,.431,z)*S(-1.01,-.517,z)
    c=mixc(c,dye((.507,.444,.357)),dusty*(.362+.454*toss))
    area,t,v,cap=ear(p)
    bowl=area*S(.102,.459,cap)*S(.964,.611,abs(v))*S(.981,.427,t)
    c=mixc(c,graphite,area*S(.011,.283,t)*(.932+.241*S(.676,.916,abs(v))))
    c=mixc(c,dye((.411,.263,.235)),bowl*(.796+.143*shade))
    c=mixc(c,dye((.757,.657,.533)),area*band(t,.353,.157)*S(-.01,-.544,v)*S(.119,.394,cap)*.46)
    c=mixc(c,ecru,area*S(.093,.344,t)*S(.067,.384,cap)*band(v,-.892,.116)*.971)
    return c
def palette(p,n):
    a,b,h=p.T
    side=abs(b)
    variation=noise(p,(1.68,.757,1.36),18.35)
    fleck=noise(p,(.432,.326,.377),11.67)
    coarse=noise(p,.139,3.735)
    rough=.453*variation+.345*fleck+.182*coarse
    detail=noise(p,.071,6.129)
    tooth=.11*coarse+.061*detail
    cold=.48+.289*S(15.,23.,h)+.187*variation+.116*fleck
    c=mixc(fallow,silver,cold)
    saddle=S(17.2,24.766,h+rough)
    belly=S(17.81,12.267,h+rough)*S(4.826,2.783,side+.497*rough)
    sidewarm=bell((h-16.131)/4.41)*S(2.964,4.837,side)*(.459+.184*variation)
    c=mixc(c,dye((.74,.583,.399)),sidewarm)
    c=mixc(c,ecru,belly*.711)
    c=mixc(c,graphite,.343*saddle)
    # Mackerel bars emerge from the saddle. Each has a different fork and end.
    x=a+.313*rough+tooth+.097*np.sin(h*1.14+b*.736)
    stripe=np.zeros(len(c),'f')
    for j,(at,width,low,bend,weight) in enumerate((
        (-17.23,.61,16.7,.71,.76),(-15.11,.757,14.2,.56,.946),(-12.741,.53,16.1,-.5,.762),
        (-10.892,.563,14.572,-.755,.893),(-8.211,.809,12.3,-1.141,.913),(-5.21,.469,14.09,-.52,.875),
        (-3.877,.567,13.23,.234,.879),(-1.21,.626,15.134,-.7,.901),(.96,.451,12.68,.6,.798),
        (2.437,.65,15.43,1.042,.961),(4.91,.624,13.315,1.456,.816),(7.126,.718,12.834,1.634,.973),
        (9.685,.83,14.371,2.016,.938),(11.697,.602,15.866,.886,.795))):
        y1=(22.56-h)/8.
        creep=(.811+.053*np.sin(j*1.64))*bend*y1+.327*np.sin(.57*h+j)+.087*np.cos(1.96*h+1.3*j)
        thick=width*(.547+.593*S(low,low+7.,h))*(1.+.232*np.sin(h*1.121+j*1.62))
        line=band(x,at+creep,thick)*S(low-.67,low+1.48,h+1.172*rough)
        if j in (1,4,7,10):
            line=np.maximum(line,band(x,at+creep+.091+.997*S(21.544,17.23,h),thick*.573)*S(low+1.124,low+3.842,h)*S(22.71,21.3,h))
        stripe=np.maximum(stripe,line*weight)
    spine=band(b+.189*rough,.032,.919)*S(21.12,24.41,h)
    stripe=np.maximum(spine,np.maximum(stripe,band(side+.123*rough,1.591,.247)*saddle*.866))
    c=mixc(c,charcoal,stripe*1.22)
    # The knees, pasterns and paws have their own inclined stripes.
    leg=S(16.89,11.722,h)*S(1.242,2.96,side)*S(2.78,7.61,abs(a))
    fore=S(1.,5.,a)
    spot=noise(p,(.252,.447,.141),7.87)
    axis=h+.177*rough+tooth*.414+.271*np.sin(.839*a+.344*b)+.131*np.cos(1.317*a+.729*b)
    fold=S(6.984,11.794,h)
    rear_axis=.052*(a+14.23)+fold*(.283*(a+12.36)+.049*(a+12.36)**2)
    axis+=mix(rear_axis,.127*(a-10.1),fore)
    bracelets=np.zeros_like(a)
    for j,(height,w) in enumerate([(3.853,.305),(5.61,.448),(7.25,.513),(9.576,.693),(12.034,.743),(14.05,.511)]):
        bracelets=np.maximum(bracelets,band(axis,height+.527*np.sin(j*3.672+fore*2.245),w*(1.+.215*fleck+.163*(1.-fore)*fold)))
    limb=mixc(silver,fallow,.484+.267*variation)
    limb=mixc(limb,ecru,S(7.,2.74,h)*.851)
    limb=mixc(limb,charcoal,bracelets*.927)
    limb=mixc(limb,cream,S(2.879,1.274,h+rough*.435)*.652)
    c=mixc(c,limb,leg)
    # A row of tapered, irregular rings around the actual curved tail.
    tailmask=a<-16.
    if tailmask.any():
        from scipy.spatial import cKDTree
        t=np.linspace(0.,1.,841)
        path=tail(t)
        D,J=cKDTree(path).query(p[tailmask])
        length=np.r_[0,np.cumsum(norm(np.diff(path,axis=0)))]
        u=length[J]+rough[tailmask]*.417+tooth[tailmask]
        tints=np.zeros_like(u)
        for i,(center,wid)in enumerate([(2.13,.827),(5.043,.899),(8.42,1.139),(11.57,.984),(14.68,1.17),(17.811,.96),(20.876,.983),(24.016,1.207),(26.828,.939),(29.514,.815)]):
            tints=np.maximum(tints,band(u,center,wid))
        ring=mixc(silver,graphite,.313+.173*variation[tailmask])
        ring=mixc(ring,charcoal,np.maximum(tints,S(length[-1]-3.5,length[-1]-2.936,u)))
        c[tailmask]=mixc(c[tailmask],ring,S(-16.516,-19.511,a[tailmask])*S(2.61,1.476,D))
    # Interrupted necklaces cross the lower ruff.
    neck=S(7.1,12.422,a)*S(13.743,17.369,h)
    bib=S(9.467,13.218,a+.28*rough)*S(4.121,1.61,side+.147*rough)*S(15.89,20.,h)
    c=mixc(c,cream,bib*.626)
    necklace=h+.132*rough+.189*side-.17*(a-11.)+.026*side*side
    chain=np.maximum(band(necklace,19.883,.409),band(necklace,21.222,.339))
    c=mixc(c,charcoal,chain*neck*S(.46,2.876,side)*.775)
    hood=S(9.376,13.213,a)*S(19.12,22.941,h)
    take=hood>0.
    if take.any():
        c[take]=mixc(c[take],face(p[take],n[take],c[take],rough[take],detail[take]),hood[take])
    return cast(np.clip(c*np.clip(.896+.19*rough+.117*detail,.42,1.51)[:,None],.001,1.0))
if __name__=='__main__':
    raw=np.load(CACHE/'body.npz')
    p,n=raw['p'],raw['n']
    c=palette(p,n)
    print('Skin',len(c),'light',np.sum(c[:,0]>.4),flush=True)
    np.save(CACHE/'pelt.npy',c)
