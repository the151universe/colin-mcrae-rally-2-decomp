"""suoli.py: the 47 grounds of Finland: pine-needle floor, moss-green grass, mown straw, grey and pinkish gravel, granite, the lake. Each ground is one master, painted from noise, blades
and stones; the disc's own picture is only measured (blurred): which ground lies where in a cell, and its broad light. The same dots in every cell, so all pieces meet."""
from comune import *
N=128
MEDIE={'terra':(91,67,31),'prato':(77,81,12),'paglia':(125,113,80),'bruno':(93,78,62),'ghiaia':(114,114,110),'rosa':(128,115,103),'pallida':(140,122,100),'acqua':(66,86,98),'fango':(88,70,54),'muschio':(84,74,33),'asfalto':(70,78,73)}
def fondo(c,seme,largo=.035,grana=.05,bozzi=.03,tinta=1.):
    """stains so faint that the repeat does not show, soft lumps, a fine even grain"""
    v=largo*rumore(N,N,seme,9)+.8*largo*rumore(N,N,seme+1,3.5)+grana*rumore(N,N,seme+2,.7)+bozzi*rilievo(rumore(N,N,seme+3,1.7));t=rumore(N,N,seme+4,7)*tinta
    return np.array(c,float)*(1+v[...,None])+t[...,None]*np.array((2.4,-.3,-1.6))
def aghi(a,seme,n,tinte,ang,apre,l,dove=None,ombra=.8,tono=None):
    """needles, blades and stalks lying on the ground, wrapping: straight, all about the angle ang (0 = along x, up to the right), each with its thin shade"""
    r=np.random.default_rng(seme);T=np.array(tinte,float);h,w=a.shape[:2]
    for _ in range(n):
        x,y=r.uniform(0,w),r.uniform(0,h);k=r.random();c=T[r.integers(len(T))]*r.uniform(.86,1.12);g=ang+r.normal()*apre;m=int(r.integers(*l));q=np.arange(m)
        if dove is not None and k>dove[int(y),int(x)]:continue
        if tono is not None:c=c*(1+tono[int(y),int(x)])
        X,Y=np.floor(x+np.cos(g)*q).astype(int)%w,np.floor(y-np.sin(g)*q).astype(int)%h
        a[(Y+1)%h,X]*=ombra;a[Y,X]=c*(.8+.34*q/m)[:,None]
def zolle(seme,s,lungo,obliquo=0,forte=.16,sparse=0.):
    """tufts: one tone for all the blades of a tuft, dark hollows between; long along the blades (obliquo 1 = up to the right, 0 = upright), wrapping"""
    z=rumore(N,N,seme,s*lungo,s);y,x=np.mgrid[:N,:N];w=np.rint(2.2*rumore(N,N,seme+1,6)).astype(int)
    if obliquo:z=rumore(N,N,seme,s,s*lungo)[(y+x+w)%N,x]
    else:z=z[y,(x+w)%N]
    z=z*(1-sparse)+sparse*1.2*rumore(N,N,seme+2,s*1.5)+sparse*.4*rumore(N,N,seme+3,s*.8);z=z/z.std();z=z+.5*rilievo(morbido(z,.6));z=z/z.std();return forte*np.clip(np.where(z<0,z*1.15,z*.85),-2.2,2.)
def terra():
    """the forest floor: rust needles in slanting drifts, short dry grass, a little moss, crumbs of bark"""
    z=zolle(17,1.8,1.8,1,.15,.62);a=fondo((80,57,25),10,.05,.03,.04)*(1+z)[...,None];g=np.clip(.45+.32*rumore(N,N,12,4,7)+z,0,1)
    aghi(a,13,1500,[(92,64,27),(82,56,24),(102,74,33),(88,68,31)],.7,.6,(3,8),None,.9,z);aghi(a,14,460,[(102,75,36),(97,70,32),(108,82,42)],.7,.55,(3,8),g,.88,z*.6);aghi(a,15,260,[(80,74,28),(84,76,31),(72,66,26)],1.,.4,(3,6),1-g,.9,z)
    r=np.random.default_rng(16);ciottoli(a,r,60,.6,1.5,[(66,44,26),(118,92,58),(54,38,22)],None,.8,.25);return a
def prato():
    """short moss-green grass: tufts, then many blades nearly upright"""
    z=zolle(25,1.6,2.1,0,.135);a=fondo((70,75,11),20,.05,.03,.04,.5)*(1+z)[...,None]
    aghi(a,21,1700,[(74,80,11),(66,73,9),(82,88,14),(78,80,16)],1.4,.3,(4,8),None,.9,z);aghi(a,22,480,[(94,98,20),(100,100,32),(90,97,18)],1.35,.34,(4,8),np.clip(.45+.35*rumore(N,N,23,3.5)+z,0,1),.84,z*.6);return a
def paglia():
    """a mown field: straw lying every way, the earth just showing"""
    z=zolle(35,1.7,1.5,1,.10,.5);a=fondo((106,94,63),30,.04,.03,.04)*(1+z)[...,None]
    aghi(a,31,1400,[(118,105,70),(108,95,62),(130,118,82),(122,112,74)],.75,.55,(4,9),None,.88,z);aghi(a,32,460,[(150,138,102),(142,130,92),(156,146,112)],.75,.6,(4,9),np.clip(.5+.3*rumore(N,N,33,4),0,1),.78);return a
def bruno():
    """grey-brown bare earth: crumbs, small stones, a few dry blades"""
    z=zolle(45,2.,1.2,1,.09,.85);a=fondo(MEDIE['bruno'],40,.05,.035,.05)*(1+z)[...,None];b=a.copy();r=np.random.default_rng(41);ciottoli(a,r,520,.6,1.9,[(108,92,76),(82,68,54),(116,102,88),(94,76,58)],np.clip(.5+.3*rumore(N,N,42,5),0,1),.8,.24);a=battuta(a,b,.8)
    aghi(a,43,420,[(112,92,66),(80,64,48),(122,104,76),(92,84,54)],.8,.6,(3,7),None,.86,z);return a
def ghiaia():
    """the road: fine grey gravel pressed flat, worn along its length"""
    a=fondo(MEDIE['ghiaia'],50,.02,.045,.035,.4);a*=(1+.022*rumore(N,N,51,9,1.5)+.02*rumore(N,N,52,5,.8)+.022*rumore(N,N,55,2.2))[...,None];b=a.copy();r=np.random.default_rng(53)
    ciottoli(a,r,1500,.55,1.35,[(134,134,130),(96,97,95),(146,145,138),(112,110,102),(120,125,128)],np.clip(.55+.33*rumore(N,N,54,4),0,1),.78,.22);return battuta(a,b,.85)
def rosa():
    a=maestro('ghiaia');l=(a@LUMA)[...,None]/114;t=rumore(N,N,60,1.)[...,None]*np.array((2.2,-.2,-2.));return np.array(MEDIE['rosa'])*(1+(l-1)*.8)+t
def asfalto():
    a=fondo(MEDIE['asfalto'],70,.03,.055,.03,.4);b=a.copy();r=np.random.default_rng(71);ciottoli(a,r,1300,.5,1.,[(88,96,92),(56,62,58),(98,102,96),(74,84,78)],None,.86,.14);return battuta(a,b,.7)
def pallida():
    """the cut bank: pale pinkish earth and broken granite, dark gaps, all fallen a little to the right"""
    r=np.random.default_rng(80);y,x=np.mgrid[:N,:N];n=130;i,d,dx,dy=blocchi(N,N,r,n,1.05,2.6);w=1.6*rumore(N,N,84,2.2)+.9*rumore(N,N,85,.8);Y,X=np.rint(y+w).astype(int)%N,np.rint(x+1.3*np.roll(w,31,0)).astype(int)%N;i,d,dx,dy=(q[Y,X] for q in(i,d,dx,dy))
    k=r.uniform(.84,1.14,n)[i];t=r.uniform(-1,1,n)[i];s=rilievo(rumore(N,N,86,.9,3.4)[(y-2*x)%N,x])                                                # the slant of the broken layers
    a=np.array((150,131,109))*(k*np.clip(1-.022*dx-.03*dy,.72,1.2)*(1+.085*s))[...,None]+t[...,None]*np.array((5,0,-5));a*=(1+.045*rumore(N,N,81,.7)+.05*rilievo(rumore(N,N,82,1.6)))[...,None];q=np.clip((d+.5*rumore(N,N,87,1.2))/1.3,0,1)[...,None];a=a*(.55+.45*q)
    z=np.clip(rumore(N,N,83,3)-.9,0,1)[...,None]*.6;return a*(1-z)+np.array((84,66,44))*z
def acqua():
    """the lake: small slanting ripples, broken, a thin light on a few crests"""
    y,x=np.mgrid[:N,:N];q=np.rint(2.4*rumore(N,N,93,5)+1.*rumore(N,N,94,2)).astype(int);z=rumore(N,N,90,1.2,1.9)[(y+x+q)%N,x];w=rumore(N,N,91,3.,5.)[(y+x+q)%N,x];f=rilievo(z);a=np.array(MEDIE['acqua'])*(1+.06*f+.045*w+.015*rumore(N,N,92,.7))[...,None]
    k=np.clip((f-1.7)*.45+.14*(w-.7),0,.42)[...,None]*(f>1.7)[...,None];return a*(1-k)+np.array((112,136,146))*k
def fango():
    a=fondo(MEDIE['fango'],100,.05,.03,.05);b=a.copy();r=np.random.default_rng(101);ciottoli(a,r,260,.6,2.,[(108,92,78),(70,56,44),(120,108,96)],None,.76,.26);return battuta(a,b,.85)
def muschio():
    """the forest floor under moss"""
    z=zolle(115,2.,1.6,1,.17,.66);a=fondo((78,70,29),110,.11,.03,.07)*(1+z)[...,None];aghi(a,111,1300,[(84,77,29),(72,65,26),(96,84,36),(78,75,27)],.75,.7,(3,7),None,.88,z);aghi(a,112,420,[(112,98,44),(104,98,40),(118,92,44)],.7,.4,(4,9),None,.8,z*.6);return a
_f={}
def maestro(n):
    """one master, its middle colour that of the disc's ground"""
    if n not in _f:a=globals()[n]();_f[n]=a*(np.array(MEDIE[n])/a.mean((0,1)))
    return _f[n].copy()
CERCA={'bordo':{'ghiaia':(102,103,97)},'taglio':{'ghiaia':(100,104,98),'prato':(92,88,48)}}                      # what the blurred disc shows of a ground in thin strips
def misto(ref,mat,caldo=170.,s=1.2,cerca={}):
    """the grounds mat laid where the disc has them: each dot asks which ground's colour the blurred disc is nearest; the seam is ragged, the same rags in every cell"""
    q=liscio(ref,s);C=np.dstack([grande(q[...,i]) for i in range(3)]);y,x=np.mgrid[:N,:N];d=lambda k:np.rint(1.5*rumore(N,N,k,1.6)+1.2*rumore(N,N,k+1,.7)).astype(int)
    C=C[np.clip(y+d(120),0,N-1),np.clip(x+d(122),0,N-1)];D=np.stack([((C-np.array(cerca.get(m,MEDIE[m])))**2*np.array((1,1,1.2))).sum(2) for m in mat]);W=np.exp(-(D-D.min(0))/caldo);W/=W.sum(0);return sum(w[...,None]*maestro(m) for w,m in zip(W,mat)),W
def come_ref(a,ref,s=3.,quanto=.75):
    """the broad colour of the cell goes back to the disc's, channel by channel"""
    for i in range(3):
        t=grande(liscio(ref[...,i],s/2));o=liscio(a[...,i],s);a[...,i]*=1+quanto*(np.clip(t/np.maximum(o,1),.6,1.65)-1)
    return a
def masso(a,seme,cx,cy,rx,ry,k=1.,piatto=.0):
    """a granite boulder breaking through: facets, lichen, a shadow at the lower right, blades of the ground over its foot"""
    y,x=np.mgrid[:N,:N]+.5;r=np.random.default_rng(seme);dx,dy=(x-cx)/rx,(y-cy)/ry;g=np.arctan2(dy,dx);f=r.uniform(0,6.28,4);b=1+.11*np.sin(2*g+f[0])+.09*np.sin(3*g+f[1])+.06*np.sin(7*g+f[2])
    d=np.hypot(dx,dy)*b+.045*rumore(N,N,seme+1,1.2);o=(np.hypot(dx-.2,dy-.24)*b<1.02)&(d>=1);a[o]*=.5;m=d<1
    n=9;px,py=r.uniform(-1,1,n),r.uniform(-1,1,n);D=np.hypot(dx[...,None]-px,dy[...,None]-py);i=D.argmin(2);S=np.sort(D,2);tono=(1.02-.26*px-.3*py)[i]*r.uniform(.92,1.08,n)[i]
    v=k*tono*(1+.05*rumore(N,N,seme+2,.7)+.06*rilievo(rumore(N,N,seme+3,1.5)));v=np.where(S[...,1]-S[...,0]<.045,v*.66,v);v*=np.where(d>.86,.8,1.);c=np.array((112,115,125))*v[...,None]
    l=(rumore(N,N,seme+4,2.2)>.75)&(dy<.45);c[l]=c[l]*.35+np.array((150,152,152))*.65*k;l=(rumore(N,N,seme+5,1.6)>1.35);c[l]=np.array((122,116,72))*.9;a[m]=c[m]
    for _ in range(int(rx*1.6)):
        X=cx+r.uniform(-1,1)*rx*.95;Y=cy+ry*np.sqrt(max(0,1-((X-cx)/rx)**2))+1
        for j in range(int(r.integers(3,8))):a[int(Y-j)%N,int(X+j*.4)%N]=np.array((112,86,42))*(.7+.07*j)
MISTI={'prato_bordo':'prato ghiaia','paglia_bordo':'paglia ghiaia','bruno_bordo':'bruno prato ghiaia','terra_bordo':'terra prato ghiaia','misto_bordo':'muschio prato bruno ghiaia','bruno_sasso':'bruno','paglia_prato_a':'paglia prato','paglia_prato_b':'paglia prato',
 'paglia_prato_c':'paglia prato','bruno_paglia_a':'bruno paglia','bruno_paglia_b':'bruno paglia','bruno_paglia_c':'bruno paglia','prato_terra_a':'prato terra','prato_terra_b':'prato terra','prato_terra_c':'prato terra','bruno_terra_a':'bruno terra','bruno_terra_sasso':'bruno terra',
 'bruno_terra_b':'bruno terra','bruno_terra_c':'bruno terra','muschio':'muschio terra','muschio_rami':'muschio terra','muschio_macchie':'muschio terra bruno','muschio_verde':'muschio terra','terra_sassi':'terra','taglio_a':'pallida terra prato ghiaia','taglio_b':'pallida terra',
 'taglio_c':'pallida terra','riva_a':'acqua fango prato','riva_b':'acqua fango prato','riva_c':'acqua fango prato'}
SASSI={'bruno_sasso':[(50,46,20,17,1.12),(57,88,10,20,1.06),(33,42,7,6,1.)],'bruno_terra_sasso':[(82,66,22,13,.95),(54,56,18,9,1.02)],'terra_sassi':[(42,34,24,15,1.05),(102,37,7,6,1.),(29,70,6,5,.95),(38,94,8,7,1.),(100,92,15,14,1.08)]}
TONI={'riva_b':(6,5,5)}                                                                                # water, mud, grass, as in MISTI
def togli(ref,soglia=1.02):
    """the disc's cell without its rock: grey dots take the colour of the ground round them"""
    q=liscio(ref,.6);m=(q[...,2]>q[...,0]*.80)|(q@LUMA<45);w=liscio((~m).astype(float),5);o=np.dstack([liscio(ref[...,i]*~m,5) for i in range(3)])/np.maximum(w,.02)[...,None];m=liscio(m.astype(float),1.)[...,None]>.15;return np.where(m,o,ref)
def cella(ref,nome,w,h):
    if ref.shape[:2]!=(64,64):ref=np.array(Image.fromarray(ref.astype(np.uint8)).resize((64,64),1),float)
    if nome in('terra','prato','paglia','bruno','asfalto','acqua'):a=maestro(nome)
    elif nome in('strada','strada_rosa'):a=come_ref(maestro('ghiaia' if nome=='strada' else 'rosa'),np.repeat(ref.mean(0)[None],64,0),3.5,.85)
    elif nome=='strada_passo':                                                                          # the pinkish road (above) turns into the grey one (below): the two pictures it lies between, ragged
        q=lambda m,k:come_ref(maestro(m),np.repeat(np.array(Image.open(Q+k+'.png').convert('RGB')).astype(float).mean(0)[None],64,0),3.5,.85)
        t=np.clip((np.arange(N)[:,None]/(N-1)-.12)/.76+.10*rumore(N,N,170,5)*np.sin(np.arange(N)/(N-1)*np.pi)[:,None],0,1);t=(t*t*(3-2*t))[...,None];a=q('rosa','0_1')*(1-t)+q('ghiaia','0_0')*t
    elif nome=='strada_giro':
        a=come_ref(maestro('rosa'),ref,2.4,1.);l=ref@LUMA;s=grande(liscio(l,.7)-liscio(l,4));a*=(1+np.clip(s*(1+.25*rumore(N,N,130,.8))/115,-.16,.05))[...,None]          # the curved marks: only where they lie is the disc's
    elif nome=='piazzola':a=come_ref(maestro('ghiaia'),ref,3.,1.)
    elif nome=='pontile':
        r=np.random.default_rng(140);a=np.ones((N,N,3))*np.array((121,124,130.))
        for i,(y0,y1) in enumerate(((0,31),(31,63),(63,95),(95,128))):
            k=(1.02,.985,1.015,.99)[i];a[y0:y1]*=k*(1+.030*rumore(N,N,141+i,.8,9)+.02*rumore(N,N,146+i,2.2,14))[y0:y1,:,None];forte=i==1
            a[y1-1]*=.62 if forte else .84;a[y1%N]*=1.06
            if forte:a[y1-2]*=.72
        for _ in range(26):
            y,x=int(r.integers(0,N)),int(r.integers(0,N));q=(x+np.arange(int(r.integers(8,30))))%N;a[y,q]*=r.choice([.9,1.06])
        for y in(8,23,39,54,71,86,103,118):a[y,(6,7)]*=.72;a[y,(70,71)]*=.72
    else:
        if nome in SASSI:ref=togli(ref)
        mat=MISTI[nome].split();a,W=misto(ref,mat,cerca=CERCA['taglio'] if nome[:6]=='taglio' else CERCA['bordo'] if nome.endswith('_bordo') else {})
        k=.8 if nome[:7]=='muschio' else .25;a=np.clip(a+k*(a-liscio(a,5)),8,None)                                                   # two grounds mixed lose their bite
        a=come_ref(a,ref,2.6 if nome[:6]=='taglio' else 3.4,.85)
        if nome=='riva_b':a+=(maestro('acqua')-a)*.85*W[0][...,None]                                           # its corner of water is the lake's own, waves and hue: they go on from the cell beside it
        if nome=='muschio_rami':
            for p in((78,8,104,34),(96,14,92,40),(84,30,110,22),(20,92,46,84)):
                m=Image.new('L',(N,N));ImageDraw.Draw(m).line(p,fill=255,width=2);m=np.array(m)>0;a[np.roll(m,(2,1),(0,1))]*=.6;a[m]=np.array((104,84,58))*(1+.1*rumore(N,N,150,.8))[m][:,None]
        for i,(x,y,rx,ry,k) in enumerate(SASSI.get(nome,())):masso(a,160+7*i+len(nome),x,y,rx,ry,k)
    if (w,h)!=(N,N):
        a=a.reshape(h,N//h,w,N//w,3).mean((1,3));f=liscio(a,1.1);a=a+(a-f)*.25                   # half size keeps its bite
    if nome in TONI:                                                                                    # sixteen colours a picture (tools/pista.py, reduce): each ground gets its share, or the few dots of water keep four, nearly one blue
        i=W.reshape(-1,h,N//h,w,N//w).mean((2,4)).argmax(0)
        for j,n in enumerate(TONI[nome]):
            m=i==j;p=a[m];l=p@LUMA;c=np.linspace(*np.percentile(l,(2,98)),n)
            for _ in range(30):k=np.abs(l[:,None]-c).argmin(1);c=np.array([l[k==z].mean() if (k==z).any() else c[z] for z in range(n)])
            a[m]=np.array([p[k==z].mean(0) if (k==z).any() else p.mean(0) for z in range(n)])[k]
    return np.dstack([a,np.full(a.shape[:2],255.)])
