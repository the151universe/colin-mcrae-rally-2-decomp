"""suoli.py: the 45 grounds of France: worn grey asphalt, olive summer grass, brown floor of the oak wood, beige lay-bys, red earth, pink-grey limestone, walls of squared stone.
Each ground is one master, painted from noise, blades and stones; the disc's own picture is only measured (blurred): which ground lies where in a cell, and its broad light.
The same dots in every cell, so all pieces meet."""
from comune import *
N=128
MEDIE={'asfalto':(104,108,104),'erba':(77,81,42),'macchia':(73,73,45),'bruno':(80,70,56),'ghiaia':(148,133,124),'rossa':(116,89,71),'calcare':(143,132,129),'strati':(119,114,109),'crema':(160,141,122),'rosa':(163,136,122),'blocchi':(115,115,113),'buio':(50,45,28),'secca':(108,96,60)}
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
def asfalto():
    """old asphalt: small grey chippings pressed in dark tar, bare in the wheel lines, two old patches so faint that the repeat does not show; the left (the edge of the road) dirtier"""
    y,x=np.mgrid[:N,:N];a=fondo((98,102,98),70,.022,.04,.03,.4);a*=(1+.02*rumore(N,N,75,11,1.7)+.018*rumore(N,N,76,16,5))[...,None];b=a.copy();r=np.random.default_rng(71)
    ciottoli(a,r,2300,.5,1.05,[(120,124,120),(82,86,83),(134,136,131),(104,108,106),(118,114,106),(94,100,102)],np.clip(.62+.3*rumore(N,N,72,4,3),0,1),.8,.2);a=battuta(a,b,.85,.33)
    for x0,y0,x1,y1,k in((70,22,104,61,.945),(20,84,46,118,.955)):                                       # patches of newer tar, their joints a little darker
        w=np.rint(1.1*rumore(N,N,77,3)).astype(int);X,Y=x+w,y+np.roll(w,9,1);m=(X>=x0)&(X<x1)&(Y>=y0)&(Y<y1);o=m&~((X>=x0+1)&(X<x1-1)&(Y>=y0+1)&(Y<y1-1));a[m]*=k;a[o]*=.91
    s=np.clip(rumore(N,N,78,.6)-2.35,0,.5);a*=(1-.6*s)[...,None];return a
def erba():
    """short summer grass: olive tufts, many blades nearly upright, dry ones among them, crumbs of earth"""
    z=zolle(25,1.5,1.5,0,.115,.9);a=fondo((68,71,35),20,.06,.03,.05,1.)*(1+z)[...,None]
    aghi(a,21,1700,[(74,79,37),(67,73,34),(82,86,44),(80,79,45)],1.4,.42,(3,7),None,.9,z);aghi(a,22,420,[(100,103,56),(106,100,62),(94,99,50)],1.35,.45,(3,7),np.clip(.45+.35*rumore(N,N,23,3.5)+z,0,1),.84,z*.6)
    aghi(a,24,230,[(112,98,62),(92,76,48),(104,92,58)],1.1,.7,(2,5),np.clip(.4+.4*rumore(N,N,26,5),0,1),.86);return a
def macchia():
    """the grass in the shade of the oaks: brown leaves lying in it"""
    z=.09*rumore(N,N,115,1.8)+.04*rumore(N,N,118,.9);a=fondo((66,68,36),110,.045,.03,.01,.7)*(1+z)[...,None];k=np.clip(.33*rumore(N,N,116,2.4)+.36*rumore(N,N,117,.9)+.02,0,.8)[...,None];a=a*(1-k)+np.array((84,62,48))*(1+.6*z)[...,None]*k;aghi(a,111,1400,[(72,75,38),(64,67,34),(80,80,46),(76,70,44)],1.35,.5,(3,6),None,.88,z)
    foglie(a,113,620,[(96,78,54),(84,64,44),(108,90,62),(70,54,38)],np.clip(.5+.4*rumore(N,N,114,4),0,1));return a
def foglie(a,seme,n,tinte,dove):
    """fallen oak leaves: two or three dots, each its own tone, a thin shade"""
    r=np.random.default_rng(seme);T=np.array(tinte,float)
    for _ in range(n):
        x,y=int(r.integers(0,N)),int(r.integers(0,N));k=r.random();c=T[r.integers(len(T))]*r.uniform(.85,1.15);d=[(1,0),(0,1),(1,1),(1,-1)][r.integers(4)]
        if k>dove[y,x]:continue
        a[(y+1)%N,(x+1)%N]*=.74;a[y,x]=c*1.08;a[(y+d[1])%N,(x+d[0])%N]=c*.92
def bruno():
    """the floor of the wood: leaves on leaves, dark damp gaps, a few twigs"""
    z=zolle(45,1.8,1.2,1,.11,.85);a=fondo((68,58,45),40,.06,.035,.06)*(1+z)[...,None];foglie(a,41,1500,[(88,72,56),(76,62,50),(100,84,66),(66,56,46),(92,70,50)],np.clip(.6+.3*rumore(N,N,42,3)+z,0,1))
    aghi(a,43,170,[(106,92,72),(54,44,34),(96,86,58)],.8,1.2,(3,7),None,.8,z);return a
def ghiaia():
    """the lay-by: fine beige gravel, pressed"""
    a=fondo(MEDIE['ghiaia'],50,.02,.035,.03,.6);b=a.copy();r=np.random.default_rng(53);ciottoli(a,r,1500,.55,1.35,[(164,148,136),(130,116,106),(174,160,150),(146,130,116),(150,142,138)],np.clip(.55+.33*rumore(N,N,54,4),0,1),.82,.2);return battuta(a,b,.85)
def rossa():
    """red earth of a cut: ribs worn by the rain, crumbs, small stones, all falling along x"""
    w=np.rint(1.6*rumore(N,N,84,4)).astype(int);y,x=np.mgrid[:N,:N];s=rilievo(rumore(N,N,86,1.3,5))[(y+w)%N,x];z=rumore(N,N,87,2.2,9)[(y+w)%N,x];a=fondo(MEDIE['rossa'],80,.05,.04,.06,1.6)*(1+.045*s+.06*z)[...,None];r=np.random.default_rng(81)
    ciottoli(a,r,210,.6,1.9,[(140,108,88),(98,72,56),(152,126,108),(120,88,66)],np.clip(.5+.35*rumore(N,N,82,5),0,1),.66,.3);return a
def roccia(seme,c,n,ang,lungo,crepa=.5,vene=.07,tin=5.,storto=1.):
    """broken limestone: blocks with their own tone and slope, cracks dark at the bottom and lit on the lip, thin weathered veins, pits"""
    r=np.random.default_rng(seme);y,x=np.mgrid[:N,:N];i,d,dx,dy=blocchi(N,N,r,n,ang,lungo);w=storto*(1.8*rumore(N,N,seme+4,3)+.8*rumore(N,N,seme+5,.9));v=np.roll(w,31,0);Y,X=np.rint(y+w).astype(int)%N,np.rint(x+v).astype(int)%N;i,d,dx,dy=(q[Y,X] for q in(i,d,dx,dy))
    k=r.uniform(.90,1.09,n)[i];t=r.uniform(-1,1,n)[i];s=rilievo(rumore(N,N,seme+6,.8,2.6))[np.rint(y+(x*np.sin(ang))).astype(int)%N,x]
    a=np.array(c,float)*(k*np.clip(1-.010*dx-.014*dy,.84,1.14)*(1+vene*s))[...,None]+t[...,None]*np.array((tin,-.3*tin,-.2*tin));a*=(1+.035*rumore(N,N,seme+1,.6)+.028*rilievo(rumore(N,N,seme+2,1.8))+.035*rumore(N,N,seme+3,6))[...,None]
    q=np.clip((d+.22*rumore(N,N,seme+7,2.5))/1.3,0,1);o=np.roll(np.roll(q,1,0),1,1);a*=(1-crepa*(1-q))[...,None];a*=(1+.12*np.clip(q-o,0,1))[...,None];g=rumore(N,N,seme+8,.5);a[g<-2.4]*=.72;return a
def calcare():
    a=roccia(200,MEDIE['calcare'],15,.35,1.9,.42,.022);l=np.clip(rumore(N,N,210,3)+.5*rumore(N,N,211,.8)-1.2,0,.45)[...,None];return a*(1-l)+np.array((156,132,126))*l
def strati():
    """layers cut by the road, slanting down to the right at 50 degrees"""
    y,x=np.mgrid[:N,:N];w=np.rint(1.8*rumore(N,N,223,5)+.7*rumore(N,N,224,1.2)).astype(int);u=(y-x+w)%N;r=np.random.default_rng(220);l=rumore(N,N,221,1.5,14)[u,x];f=rilievo(rumore(N,N,222,.75,9))[u,x];passo=np.zeros(N);p=0
    while p<N:passo[p]=1;p+=int(r.integers(6,17))
    g=passo[u]*(rumore(N,N,225,4)>-.7);T=np.repeat(r.uniform(-1,1,32),4)[u];a=np.array(MEDIE['strati'],float)*(1+.07*l+.05*f+.06*T)[...,None]+(T*4)[...,None]*np.array((1,-.1,-.6));a*=(1-.36*g)[...,None];a*=(1+.10*np.roll(g,1,0))[...,None];return a*(1+.04*rumore(N,N,226,.6))[...,None]
def crema():
    a=roccia(240,MEDIE['crema'],70,1.2,1.5,.5,.05,6.);r=np.random.default_rng(241);ciottoli(a,r,260,.6,1.8,[(186,166,146),(132,112,92),(172,150,128)],None,.66,.3);return a
def rosa():return roccia(260,MEDIE['rosa'],18,.12,2.8,.40,.035,7.)
def blocchi_():
    """squared stones in courses that run along y (the picture lies on its side: the foot of the wall is at the sides)"""
    r=np.random.default_rng(280);a=np.zeros((N,N,3));a[:]=(72,72,62);x=0
    for w in(15,17,14,18,16,15,17,16):
        y=int(r.integers(0,14));fine=y+N
        while y<fine:
            h=int(r.integers(10,21));h=fine-y if fine-y<h+8 else h;pietra(a,r,x+.6,y+.6,x+w-.9,y+h-.9,np.array([(122,122,122),(112,113,115),(130,128,122),(118,114,106),(124,127,131)][r.integers(5)])*r.uniform(.88,1.12),1.);y+=h
        x+=w
    a*=(1+.045*rumore(N,N,281,.7)+.06*rilievo(rumore(N,N,282,1.4)))[...,None];l=np.clip(rumore(N,N,283,2.4)-1.35,0,.5)[...,None];return a*(1-l)+np.array((84,86,56))*l
def pietra(a,r,x0,y0,x1,y1,c,smusso=1.):
    """one dressed stone on a, wrapping: corners knocked off, lit above and at the left, dark below and at the right"""
    h,w=a.shape[:2];X,Y=np.meshgrid(np.arange(int(x0)-1,int(x1)+2),np.arange(int(y0)-1,int(y1)+2));u,v=X+.5,Y+.5;j=r.uniform(-.5,.5,4);d=np.minimum(np.minimum(u-x0+j[0],x1-u+j[1]),np.minimum(v-y0+j[2],y1-v+j[3]));q=np.minimum(np.abs(u-x0),np.abs(x1-u))+np.minimum(np.abs(v-y0),np.abs(y1-v));m=(d>0)&(q>smusso)
    k=1+.13*((u-x0<1.4)|(v-y0<1.4))-.17*((x1-u<1.3)|(y1-v<1.3))+.05*r.normal(size=u.shape);a[Y[m]%h,X[m]%w]=(np.asarray(c,float)*k[...,None])[m]
def buio():
    a=fondo(MEDIE['buio'],300,.1,.06,.08,1.);aghi(a,301,200,[(66,62,34),(38,32,20)],1.3,.5,(3,7),None,.9);return a
def secca():
    z=zolle(35,1.6,1.8,0,.1,.5);a=fondo((92,82,48),30,.05,.03,.05)*(1+z)[...,None];aghi(a,31,1500,[(112,100,64),(98,86,54),(126,114,76),(88,84,46)],1.3,.55,(3,8),None,.84,z);return a
_f={}
def maestro(n):
    """one master, its middle colour that of the disc's ground"""
    if n not in _f:a=globals()['blocchi_' if n=='blocchi' else n]();_f[n]=a*(np.array(MEDIE[n])/a.mean((0,1)))
    return _f[n].copy()
def misto(ref,mat,caldo=170.,s=1.2,cerca={},strappo=1.,erbosa=0.):
    """the grounds mat laid where the disc has them: each dot asks which ground's colour the blurred disc is nearest; the seam is ragged, the same rags in every cell"""
    q=liscio(ref,s);C=np.dstack([grande(q[...,i]) for i in range(3)]);y,x=np.mgrid[:N,:N];d=lambda k:np.rint(strappo*(1.5*rumore(N,N,k,1.6)+1.2*rumore(N,N,k+1,.7))).astype(int)
    C=C[np.clip(y+d(120),0,N-1),np.clip(x+d(122),0,N-1)];D=np.stack([((C-np.array(cerca.get(m,MEDIE[m])))**2*np.array((1,1,1.2))).sum(2) for m in mat]);D=D/caldo+erbosa*np.stack([rumore(N,N,124+i,.8,.6)+.8*rumore(N,N,134+i,2.4) for i in range(len(mat))]);W=np.exp(-(D-D.min(0)));W/=W.sum(0);return sum(w[...,None]*maestro(m) for w,m in zip(W,mat)),W
def come_ref(a,ref,s=3.,quanto=.75):
    """the broad colour of the cell goes back to the disc's, channel by channel"""
    for i in range(3):
        t=grande(liscio(ref[...,i],s/2));o=liscio(a[...,i],s);a[...,i]*=1+quanto*(np.clip(t/np.maximum(o,1),.38,1.8)-1)
    return a
MISTI={'erba_bordo':'erba','erba_bordo_terra':'erba bruno','erba_bordo_secca':'erba secca','taglio_a':'erba rossa buio','taglio_b':'erba rossa buio','muro_blocchi_a':'blocchi erba','muro_blocchi':'blocchi erba','sasso_erba':'erba calcare','sentiero':'erba ghiaia',
 'scarpata_a':'erba crema buio ghiaia','scarpata_b':'erba crema buio ghiaia','roccia_erba_a':'erba calcare strati ghiaia','roccia_strati_a':'erba strati','roccia_strati_b':'erba strati','erba_ghiaia_a':'erba ghiaia','piazzola':'erba ghiaia','piazzola_b':'erba ghiaia','erba_ghiaia_b':'erba ghiaia',
 'erba_ghiaia_c':'erba ghiaia','ghiaia_bordo':'ghiaia','ghiaia_erba':'ghiaia erba','roccia_a':'erba strati calcare buio','roccia_rosa':'erba rosa strati buio','sottobosco_bordo_a':'erba bruno','sottobosco_bordo':'erba bruno','sottobosco_bordo_b':'bruno','sottobosco_a':'erba bruno',
 'sottobosco_b':'erba bruno','sottobosco_c':'bruno','rupe_a':'erba calcare buio','rupe_b':'erba calcare buio','rupe_c':'erba calcare','rupe_d':'erba calcare buio','rupe':'calcare buio','macchia_bordo':'macchia'}
STRADA={'erba_bordo','erba_bordo_terra','erba_bordo_secca','erba_ghiaia_a','piazzola','piazzola_b','ghiaia_bordo','sottobosco_bordo_a','sottobosco_bordo','sottobosco_bordo_b','sottobosco_c','macchia_bordo'}      # the asphalt lies along their right edge
FASCIA={'erba_bordo_terra':('bruno',7),'erba_bordo_secca':('secca',17)}                                       # what lies between the grass and the asphalt
PIETRA={'taglio_a':1.1,'taglio_b':1.1,'muro_blocchi_a':3.,'muro_blocchi':3.,'scarpata_a':1.,'scarpata_b':1.,'roccia_erba_a':1.1,'roccia_strati_a':1.,'roccia_strati_b':1.,'roccia_a':1.,'roccia_rosa':1.1,'rupe_a':1.,'rupe_b':1.,'rupe_c':1.2,'rupe_d':1.,'rupe':1.,'sasso_erba':1.1}   # rock: how finely its light follows the disc's
def crepe(P,seme,larghe=()):
    """cracks in the tar: broken lines through P (in 128), one or two dots wide, a lit lip at the right"""
    m=np.zeros((N,N));r=np.random.default_rng(seme)
    for p in P:
        q=[]
        for(x0,y0),(x1,y1) in zip(p,p[1:]):
            n=max(1,int(np.hypot(x1-x0,y1-y0)/4));q+=[(x0+(x1-x0)*i/n+r.normal()*1.1,y0+(y1-y0)*i/n+r.normal()*.6) for i in range(n)]
        im=Image.new('L',(N,N));ImageDraw.Draw(im).line([p[0]]+q[1:]+[p[-1]],fill=255,width=1);m=np.maximum(m,np.array(im)/255.)
    return m
CREPE={'strada_crepe_a':[[(108,0),(112,14),(100,34),(98,52),(82,72),(72,96),(62,104),(56,127)],[(82,0),(84,20),(78,44),(70,62),(54,80),(50,94),(62,104)],[(54,0),(52,18),(44,36),(36,52)],[(98,52),(110,44)],[(82,72),(90,66)]],
 'strada_crepe_b':[[(54,0),(62,16),(70,34),(66,48),(76,58),(88,72),(94,96),(90,112),(94,127)],[(66,48),(54,62),(50,80),(58,98),(56,114),(66,127)],[(76,58),(74,76),(82,92),(80,108)],[(62,16),(72,20)],[(50,80),(40,88)],[(70,34),(60,36)]]}
def cella(ref,nome,w,h):
    if nome in('strada','strada_crepe_a','strada_crepe_b','strada_giunto'):
        a=come_ref(maestro('asfalto'),np.repeat(REF0().mean(0)[None],64,0),4,.9)
        l=a@np.array((.3,.59,.11));v=l-liscio(l,3.);a*=((l-v+np.where(v>0,.4,.7)*v)/np.maximum(l,1))[...,None]      # seen flat from the car, pale grains turn into streaks: quieter, the pale ones most
        if nome in CREPE:m=crepe(CREPE[nome],90);b=np.roll(m,1,1);a*=(1-.36*m)[...,None];a*=(1+.09*b*(1-m))[...,None];a*=(1-.05*np.clip(liscio(m,2.5)*4,0,1))[...,None]
        if nome=='strada_giunto':
            z=.7*rumore(N,N,95,1.2)
            for y0,y1 in((6,16),(32,49),(64,82),(104,120)):y,x=np.mgrid[:N,:N]+.5;d=np.minimum(np.minimum(x-92.5,102-x),np.minimum(y-y0,y1-y))+z;a[d>0]*=.84;a[(d>0)&(d<1.2)]*=.94
    elif nome in('erba','macchia','ghiaia'):a=maestro(nome)
    else:
        if nome in STRADA:ref=ref.copy();ref[:,57:]=ref[:,55:57].mean(1)[:,None]
        mat=MISTI[nome].split();k=PIETRA.get(nome);a,W=misto(ref,mat,120. if k else 170. if nome[:4]=='sott' else 520.,.7 if k else 1.3,strappo=.45 if k else 1.,erbosa=0. if k else .7 if nome[:4]=='sott' else 1.1)
        a=np.clip(a+.25*(a-liscio(a,5)),8,None);a=come_ref(a,ref,2*k if k else 3.4,.88 if k else .5 if nome[:4]=='sott' else .85)
        if k and 'buio' in mat:a*=(1+.10*np.clip(np.roll(np.roll(W[mat.index('buio')],2,0),2,1)-W[mat.index('buio')],0,1))[...,None]           # the lip below a cleft takes the light
        if nome in STRADA:
            if nome[:4]=='sott':                                                                    # chippings of the road thrown among the leaves
                y,x=np.mgrid[:N,:N];m=np.random.default_rng(97).random((N,N))<.16*np.clip((x-64)/50,0,1)*(1+.6*rumore(N,N,98,4));a[m]=np.array((104,108,108))*(1+.1*rumore(N,N,99,.6))[m][:,None]
            y,x=np.mgrid[:N,:N]+.5
            if nome in FASCIA:t,l=FASCIA[nome];z=.5+.5*np.clip((x-(117-l)+3.2*rumore(N,N,122,2)+1.5*rumore(N,N,123,.8))/2.5,-1,1);a=a*(1-z[...,None])+maestro(t)*(.86 if t=='bruno' else np.array((.90,.84,.98)))*z[...,None]
            e=117.4+1.3*rumore(N,N,120,1.8)[:,40][:,None]+.8*rumore(N,N,121,.7)[:,41][:,None];b=come_ref(maestro('asfalto'),np.ones((64,64,3))*(97,101,98),4,.9);b*=(1-.10*np.clip(1-(x-e)/4,0,1))[...,None]
            a=np.where((x>e)[...,None],b,a*np.where(x>e-1.5,.84,1)[...,None])
    if (w,h)!=(N,N):
        a=a.reshape(h,N//h,w,N//w,3).mean((1,3));f=liscio(a,1.1);a=a+(a-f)*(.2 if nome not in PIETRA else .4)                   # half size keeps its bite
    return np.dstack([a,np.full(a.shape[:2],255.)])
def REF0():return np.array(Image.open(Q+'0_0.png').convert('RGB')).astype(float)
