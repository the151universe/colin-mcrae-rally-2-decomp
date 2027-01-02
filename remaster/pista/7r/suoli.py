"""suoli.py: the 23 grounds of Kenya: golden earth road, orange laterite, red cut banks, olive and straw savanna, the damp brown stretch. The disc's own picture is only measured
(blurred): which ground lies where in a cell, and its broad light. Every tuft and crumb is ours. Near the edges all cells share the same tufts, inside each has its own: pieces meet and the repeat hides."""
from comune import *
def fondo(n,seme,largo=.03,grana=.05,bozzi=.04):
    """light of a bare earth, middle 1: soft stains, fine grain, small lumps"""
    return 1+largo*rumore(n,n,seme,n/14)+.8*largo*rumore(n,n,seme+1,n/40)+grana*rumore(n,n,seme+2,.6)+bozzi*rilievo(rumore(n,n,seme+3,1.2))
def larga(ref,s,gira):
    """the broad colour of the disc's cell"""
    return morbido(ref,s) if gira else liscio(ref,s)
def semi(n,seme,mio,orlo=5):
    """n places in the cell: those near the edge are the same in every cell (seme), those inside belong to this one (mio)"""
    r=np.random.default_rng(seme);p=r.uniform(0,64,(n,2));k=r.random((n,8));q=np.random.default_rng(mio);p2=q.uniform(orlo,64-orlo,(n,2));k2=q.random((n,8))
    b=(np.minimum(p,64-p)<orlo).any(1);p[~b]=p2[~b];k[~b]=k2[~b];i=np.argsort(p[:,1],kind='stable');return p[i],k[i]
def ciuffetti(a,C,erba,n,mio,alto=(2,4.6),vivo=1.,seme=40):
    """tufts of short grass on the ground a: each its own tone taken from the place where it grows (C), a dark foot, lit tips leaning about, a shadow at the lower right; erba = 0-1, where grass grows"""
    P,K=semi(n,seme,mio)
    for (x,y),k in zip(P,K):
        X,Y=int(x)%64,int(y)%64
        if k[0]>erba[Y,X]:continue
        c=C[Y,X]*(1+vivo*(.42*k[1]-.20));c=c*((.90,1.05,.85) if k[2]<.30 else (1.07,1.0,1.30) if k[2]>.74 else (1,1,1));m=2+int(k[3]*3);h=alto[0]+(alto[1]-alto[0])*k[4]*(.6+.4*erba[Y,X]);s=(k[5]-.5)*1.1
        for i in(0,1):a[(Y+1)%64,(X+i+m//2)%64]*=.80
        for i in range(m):
            b=(i-(m-1)/2)*.8;l=h*(.45+.75*((k[6]*7+i*k[7]*5)%1))
            for j in range(max(1,int(round(l)))):
                u=j/max(1,l-1);a[int(Y-j)%64,int(np.floor(x+b+(s+b*.35)*j*.55))%64]=c*(.66+.62*u)
def zollette(a,n,mio,tinte,r0=.5,r1=1.4,dove=None,seme=60,ombra=.78,vario=.12):
    """crumbs and small stones lying on bare earth"""
    P,K=semi(n,seme,mio);T=np.array(tinte,float)
    for (x,y),k in zip(P,K):
        X,Y=int(x)%64,int(y)%64
        if dove is not None and k[0]>dove[Y,X]:continue
        R=r0+(r1-r0)*k[1]**3;c=T[int(k[2]*len(T))]*(1+vario*(2*k[3]-1));m=int(R+1.5);a[int(y+R*.8)%64,int(x+R*.8)%64]*=ombra
        for j in range(-m,m+1):
            for i in range(-m,m+1):
                if ((i/R)**2+(j/(R*(.6+.35*k[4])))**2)<=1:a[(Y+j)%64,(X+i)%64]=c*np.clip(1-.16*(i+j)/R,.75,1.22)
def terra_nuda(C,seme,ruga=0.,forte=1.):
    """bare earth of colour C: grain, lumps; ruga = furrows worn by the rain, climbing to the right"""
    v=fondo(64,seme,.02,.034*forte,.032*forte);y,x=np.mgrid[:64,:64];w=np.rint(1.2*rumore(64,64,seme+5,4)).astype(int)
    if ruga:
        z=rumore(64,64,seme+6,.8,2.6)[(y+x//2+w)%64,x]*.6+rumore(64,64,seme+7,1.5,3.6)[(y+x//2+w)%64,x]*.5;v=v+ruga*np.clip(z,-2.1,1.5)
    return C*v[...,None]
def come_ref(a,ref,s=3.,quanto=.85,gira=False):
    """the broad colour of the cell goes back to the disc's, channel by channel"""
    b=morbido if gira else liscio;k=a.shape[0]//64
    for i in range(3):
        t=b(ref[...,i],s);t=grande(t) if k==2 else t;o=b(a[...,i],s*k);a[...,i]*=1+quanto*(np.clip(t/np.maximum(o,1),.5,1.8)-1)
    return a
def erboso(C):
    """0-1: where the disc's broad colour is grass and not earth. Grass has more green for its red"""
    q=C[...,1]/np.maximum(C[...,0],1);return np.clip((q-.60)/.14,0,1)
def mescola(seme,mio,s,orlo=9,sx=None):
    """noise that is the same near the edges of every cell and its own inside"""
    y,x=np.mgrid[:64,:64];b=np.clip((np.minimum(np.minimum(x,63-x),np.minimum(y,63-y))-1)/orlo,0,1);b=b*b*(3-2*b);z=rumore(64,64,seme,s,sx)*np.sqrt(1-b)+rumore(64,64,mio,s,sx)*np.sqrt(b);return z
def manto(C,mio,vivo=1.):
    """the short grass from above, over the disc's broad colour C: clumps, blades, dark hollows; some clumps greener, some rust, the lit ones straw"""
    z=mescola(32,mio+5,1.35,sx=1.2);f=mescola(34,mio+6,.62,sx=.52);r=rilievo(morbido(z+.8*f,.4));v=vivo*(.062*np.clip(z,-2.2,2.2)+.062*f+.040*np.clip(r,-2.2,2.2));t=np.clip(mescola(36,mio+7,1.1)+.35*mescola(38,mio+8,.6),-2.2,2.2)[...,None]
    k=erboso(C)[...,None];t=t*(1-.85*(1-k)*(t<0));g=C*(1+v)[...,None]*np.where(t>0,1+t*np.array((.050,-.060,-.06)),1-t*np.array((-.095,.045,-.05)))
    y=np.clip((v-.05)*3.,0,.6)[...,None];g=g*(1-y)+C*(np.array((1.26,1.26,1.5))*k+np.array((1.24,1.17,1.10))*(1-k))*y;q=np.clip((-v-.05)*3.4,0,.6)[...,None];return g*(1-q)+C*(np.array((.50,.70,.35))*k+np.array((.68,.57,.42))*(1-k))*q
def prato(ref,mio,quanti=300,vivo=1.,gira=True,alto=(2,4.6)):
    """savanna: grass in clumps, light on the upper left of each and a dark hollow behind, single tufts standing out; bare earth with crumbs where the disc's is red"""
    C=larga(ref,1.15,gira);e=np.clip(erboso(larga(ref,.9,gira))+.34*mescola(31,mio+3,1.2),0,1);nuda=np.clip((.42-e)*4,0,1)[...,None]
    g=manto(C,mio,vivo)
    b=terra_nuda(C*.45+np.array((130,74,17))*.55*(C@LUMA)[...,None]/88,33);zollette(b,330,mio+1,[(150,92,30),(100,52,13),(136,80,24)],.5,1.3,None,vario=.10);a=g*(1-nuda)+b*nuda
    o=np.clip(np.roll(np.roll(1-nuda,1,0),1,1)-(1-nuda),0,1);a*=1-.22*o                                                                                                                      # the grass shades the edge of the bare patch
    ciuffetti(a,a.copy()*.4+C*.62,e*.95,quanti,mio,alto,vivo*.5);return come_ref(a,ref,2.4,.85,gira)
LATERITE=[(168,106,40),(116,62,16),(150,90,30),(128,72,22)];BRUNA=[(130,96,54),(84,54,24),(116,82,44),(98,66,32)]
def scarpata(ref,mio,quanti=70):
    """the cut bank: grass hanging over at the left, red earth worn by the rain, the shoulder's fine laterite at the right"""
    C=liscio(ref,1.3);y,x=np.mgrid[:64,:64];q=C[...,1]/np.maximum(C[...,0],1);l=C@LUMA;rosso=np.clip((.645-q)/.07,0,1)*np.clip((62-x)/8,0,1);rosso=liscio(rosso,.8);verde=np.clip((q-(.575 if ref[:,:12].mean((0,1))[1]<74 else .605)+.03*rumore(64,64,mio+10,1.3))/.045,0,1)*np.clip((46-x)/8,0,1);verde=np.clip(verde+.25*verde*rumore(64,64,mio+9,1.),0,1)[...,None];a=(terra_nuda(C,33,.0)*(1-verde)+manto(C,mio,1.15)*verde)*(1-rosso[...,None])+terra_nuda(C,133,.135,1.3)*rosso[...,None]
    zollette(a,240,mio+1,[(156,84,28),(96,42,10),(136,68,20),(112,54,14)] if ref[:,:,0].mean()>110 else [(134,82,38),(84,44,16),(112,66,28)],.5,1.4,.08*(x<56)+.75*rosso,ombra=.72)
    e=np.clip((q-.63)/.10,0,1)*np.clip((44-x+3*rumore(64,64,mio+4,1.4))/14,0,1);e=np.maximum(e,np.clip((9-x+2.5*rumore(64,64,35,1.5))/6,0,1)*np.clip((q-.55)/.1,0,1));ciuffetti(a,C*1.0,e*.9,quanti,mio,(2.4,5),.7);return come_ref(a,ref,2.,.85)
def pista(ref,seme,mio,forte=1.,pietre=LATERITE):
    """the road, 128: earth rolled hard by the cars: fine grain, long faint scratches along v, small stones pressed in; its bands are the disc's (blurred)"""
    n=128;y=np.arange(n)[:,None];k=np.clip(np.minimum(y,n-1-y)/14,0,1);k=k*k*(3-2*k);R=lambda i,q,u=None:rumore(n,n,seme+i,q,u)*np.sqrt(1-k)+rumore(n,n,mio+i,q,u)*np.sqrt(k)              # the same at the top and bottom of both drawings, its own between
    v=1+forte*(.030*R(0,.6)+.026*rilievo(R(1,1.1))+.030*R(2,7,.8)+.022*R(3,14,1.6)+.02*R(4,2.4));a=np.ones((n,n,3))*ref.mean((0,1))*v[...,None];b=a.copy();r=np.random.default_rng(mio+5);d=np.clip(.45+.4*rumore(n,n,mio+6,8,3),0,1)*(k[:,0][:,None]*.9+.1)
    ciottoli(a,r,560,.55,1.3,pietre,d,.80,.24);a=battuta(a,b,.6*forte,.34);return a+R(7,9,2.)[...,None]*np.array((1.6,-.2,-1.4))
def paglia(a,ref,quanto=.6):
    """straw: in the disc's dry grass the light dots are pale and the dark ones orange; ours were green and orange at every light. The hue of each dot goes towards the disc's middle hue at
    that rank of light, then the middle and the spread of the whole cell go back to the disc's"""
    f=lambda c:(np.maximum(c@LUMA,4),c/np.maximum(c@LUMA,4)[...,None])
    l,k=f(np.clip(a,3,250));L,K=f(ref);r=np.argsort(np.argsort(l.ravel()))/l.size;o=np.argsort(L.ravel());u=np.arange(L.size)/L.size
    m=np.stack([np.polyval(np.polyfit(u,K[...,i].ravel()[o],3),r) for i in range(3)],-1).reshape(k.shape);k=k*(1-quanto)+m*quanto
    k=(k-k.mean((0,1)))*np.clip(K.std((0,1))/np.maximum(k.std((0,1)),.01),.5,1.8)+K.mean((0,1));return np.clip(k,.02,3)*l[...,None]
VERSO={'savana':(500,40,1.3),'savana_b':(520,36,1.2),'savana_secca':(540,36,1.0),'savana_secca_b':(560,36,1.0),'savana_passa_a':(580,36,1.0),'savana_passa_b':(600,36,1.0)}
def cella(ref,nome,w,h):
    if ref.shape[:2]!=(64,64):ref=np.array(Image.fromarray(ref.astype(np.uint8)).resize((64,64),1),float)
    if nome in('strada','strada_b'):
        a=pista(ref,70,370 if nome=='strada' else 390);g=np.pad(ref,((16,16),(0,0),(0,0)),mode='wrap');q=np.dstack([liscio(g[...,i],2.2) for i in range(3)])[16:-16];q=.45*q+.55*q.mean(0)[None]                # the bands run on: along v the light is mostly even
        r0=(REF('0_0')[[0,1,-1,-2]].mean(0)+REF('0_1')[[0,1,-1,-2]].mean(0))/2;r0=np.dstack([liscio(np.repeat(r0[None],64,0)[...,i],1.6) for i in range(3)]);y=np.arange(64);k=np.clip(1-np.minimum(y,63-y)/9,0,1)[:,None,None];q=q*(1-k)+r0*k;a=come_ref(a,q,1.8,1.)
    elif nome in VERSO:s,n,v=VERSO[nome];a=prato(ref,s,n,v,nome[:12]!='savana_passa');a=a if nome in('savana','savana_b') else paglia(a,ref)
    elif nome[:6]=='scarpa':a=scarpata(ref,{'scarpa':700,'scarpa_b':720,'scarpa_secca':740,'scarpa_bruna':760,'scarpa_passa':780}[nome])
    else:                                                                                                                 # shoulders, the brown road, what joins them
        lungo=nome in('strada_bruna','strada_passa_a','strada_passa_b');C=liscio(ref,1.4);a=terra_nuda(C,33 if nome[:6]=='ciglio' else 83,.0,1.15);
        if lungo:a*=(1+.05*rumore(64,64,90,5,.7)+.03*rumore(64,64,91,9,1.2))[...,None]
        if nome=='strada_giunto':a*=(1+.035*rumore(64,64,92,.8,5))[...,None]
        bruno=np.clip((C[...,2]/np.maximum(C[...,0],1)-.22)/.10,0,1);b=a.copy();zollette(a,330,64,LATERITE,.5,1.35,(1-bruno)*.75);zollette(a,330,64,BRUNA,.5,1.35,bruno*.75);a=b+(.8 if nome[:6]=='ciglio' else .62)*(a-b);a=come_ref(a,ref,2.2,.9)
    a=np.clip(a,3,250);return np.dstack([a,np.full(a.shape[:2],255.)])
def REF(n):return np.array(Image.open(Q+n+'.png').convert('RGB')).astype(float)
