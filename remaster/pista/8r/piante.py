"""piante.py [name...]: all that grows in the United Kingdom, seen from the side: the woods, the hedgerow trees, the field hedges; and the low plants of the disc's bare foreground -> pista/8r/<name>.png
Leaves are tufts laid one over the other from the back to the front, dark gaps between; outline and broad light of a plant are those of the disc's (_Q, only measured). Alpha only 0 or 255.
F[name]=(w,h,paint). Every picture already comes out at the light and hue of today's (pari): whoever calls F has nothing to add."""
import sys,os;sys.dont_write_bytecode=True
_QUI=os.path.dirname(os.path.abspath(__file__));sys.path.insert(1,os.path.join(_QUI,'../2r'))
from tela import *
_Q=__import__('os').path.join(__import__('os').path.dirname(__import__('os').path.abspath(__file__)),'../../build/ritagli/8/')
F={}
def fig(w,h):
    def d(f):F[f.__name__]=(w,h,f);return f
    return d
OLIVA=[(8,9,2),(32,35,6),(62,65,14),(94,95,28),(126,122,48)]                   # ash, oak, beech at the end of the summer
FOLTO=[(6,8,3),(26,31,9),(52,56,18),(82,83,30),(116,112,48)]                   # the wood
RAME=[(10,9,2),(40,35,7),(76,67,17),(108,95,30),(140,124,50)]                  # lime, beech in the sun: gold and copper
VIVO=[(6,12,1),(28,42,2),(54,74,8),(84,104,20),(112,128,42)]                   # yew, hazel
ABETE=[(5,8,4),(22,27,11),(40,46,19),(60,66,30),(84,88,44)]
SPINO=[(18,16,4),(44,46,10),(68,72,20),(94,98,36),(122,122,56)]                # hawthorn
FELCE=[(8,14,3),(28,40,8),(52,68,14),(82,98,26),(118,126,46)]
PAGLIA=[(20,24,6),(50,56,14),(84,84,28),(118,110,46),(148,136,72)]             # tall grass going to straw
SCURO=[(8,11,7),(24,30,14),(48,52,18),(78,74,26),(112,94,46)]                  # the far hedge, ochre on top
GRIGIO=(92,84,70);BRUNO=(80,62,46)                                             # barks
def giro_(z,s):
    """blur that wraps left-right only"""
    p=int(4*s+2);q=np.pad(z,((p,p),)+((0,0),)*(z.ndim-1),mode='edge');return morbido(q,s)[p:-p]
def rgba_(a):
    o=np.clip(np.rint(a),0,255).astype(np.uint8);o[...,3]=np.where(a[...,3]>127,255,0);o[o[...,3]==0]=0;return o
def metti(t,g):
    """the big drawing g in t, at the size t asks"""
    if t.w==g.w:t.a[:]=g.a;return
    q=g.w//t.w;z=g.a.reshape(t.h,q,t.w,q,4);p=z[...,3:]/255;n=p.sum((1,3));t.a[...,:3]=(z[...,:3]*p).sum((1,3))/np.maximum(n,1e-6);t.a[...,3]=np.where(n[...,0]>=q*q*.42,255,0)
    m=t.a[...,3]>0;b=t.a[...,:3]*m[...,None];w=morbido(m.astype(float),.9);f=np.dstack([morbido(b[...,i],.9) for i in range(3)])/np.maximum(w,.05)[...,None];t.a[...,:3]=np.where(m[...,None],np.clip(t.a[...,:3]+.35*(t.a[...,:3]-f),4,255),0)
def oggi(n,w,h):
    b=np.array(Image.open(_Q+n+'.png').convert('RGBA')).astype(float);b[...,:3]*=b[...,3:]/255
    c=np.dstack([np.array(Image.fromarray(b[...,i].astype(np.float32)).resize((w,h),Image.BICUBIC if (w,h)!=(b.shape[1],b.shape[0]) else 0)) for i in range(4)]);return c,c[...,3]>127
def misura(c,m,giro=False,s=2.2):
    f=giro_ if giro else liscio;k=f(m.astype(float),s);g=f(c[...,:3]*m[...,None],s)/np.maximum(k,.02)[...,None];L=g@LUMA;L=(L-L[m].mean())/max(L[m].std(),1);return m,np.clip(L,-2,2.2),g
def rif(n,w,h,giro=False,s=2.2):
    """today's picture as a measure only: outline, broad light (about 0, spread 1), broad hue"""
    c,m=oggi(n,w,h);return misura(c,m,giro,s)
def pari(t,n,hue=.8,luce=1.):
    """the mean light and hue of today's picture"""
    b=np.array(Image.open(_Q+n+'.png').convert('RGBA')).astype(float);B=b[b[...,3]>127][:,:3].mean(0);m=t.a[...,3]>127
    for _ in range(3):
        A=t.a[m][:,:3].mean(0);k=(B/(B@LUMA))/np.maximum(A/(A@LUMA),.02);t.a[...,:3]*=np.clip(k,.3,1.6)**hue;A=np.clip(t.a[m][:,:3],0,255).mean(0);t.a[...,:3]*=B@LUMA*luce/(A@LUMA)
    t.a[...,:3]=np.clip(t.a[...,:3],0,250)
def calma(t,k,s=1.6,giro=False):
    """the contrast from leaf to leaf at k of its strength: far away hard dots glitter"""
    f=giro_ if giro else liscio;m=t.a[...,3]>127;l=t.a[...,:3]@LUMA;o=f(l*m,s)/np.maximum(f(m.astype(float),s),.05);t.a[...,:3]*=np.clip((o+(l-o)*k)/np.maximum(l,3),.5,3)[...,None]
def punti(r,B,lo,hi,passo,giro=False,prove=5000):
    """middles of tufts where the blurred outline B lies between lo and hi, never nearer than passo (x,y)"""
    h,w=B.shape;P=[]
    for _ in range(prove):
        x,y=r.uniform(0,w),r.uniform(0,h)
        if not lo<=B[int(y),int(x)]<hi:continue
        if P:
            q=np.array(P);dx=np.abs(q[:,0]-x);dx=np.minimum(dx,w-dx) if giro else dx
            if (np.hypot(dx/passo[0],(q[:,1]-y)/passo[1])<1).any():continue
        P.append((x,y))
    return P
def corteccia(t,m,c,seme=1,y0=0,ombra=10):
    """bare wood: each run of dots of m in a row is a round stem, lit at the left, bark in short strokes, dark under the crown (from row y0)"""
    z=rumore(t.h,t.w,seme,1.3,.45)
    for y in range(t.h):
        x=0
        while x<t.w:
            if not m[y,x]:x+=1;continue
            e=x
            while e<t.w and m[y,e]:e+=1
            for i in range(x,e):
                v=(i+.5-x)/(e-x);l=np.interp(v,(0,.3,.6,1),(1.02,1.2,.86,.40)) if e-x>2 else (1.12,.70)[i-x] if e-x==2 else .92
                t.px(i,y,np.array(c,float)*l*(1+.24*z[y,i])*(.62 if z[y,i]>1.35 and e-x>2 else 1)*np.interp(y-y0,(0,ombra),(.55,1)))
            x=e
def tinta(t,g,quanto=.55,luce=.8,s=2.2,giro=False):
    """the broad hue and light (its masses, sun and shade) of today's picture come back"""
    f=giro_ if giro else liscio;m=t.a[...,3]>127;o=f((t.a[...,:3]@LUMA)*m,s)/np.maximum(f(m.astype(float),s),.05);t.a[...,:3]*=np.clip((np.maximum(g@LUMA,5)/np.maximum(o,5)),.4,1.75)[...,None]**luce
    o=f(t.a[...,:3]*m[...,None],3.)/np.maximum(f(m.astype(float),3.),.05)[...,None];k=(g/np.maximum(g@LUMA,1)[...,None])/np.maximum(o/np.maximum(o@LUMA,1)[...,None],.05);t.a[...,:3]*=np.clip(k,.6,1.6)**quanto
def spiragli(t,B,L,R,seme,buchi=.30,sole=1.75,cielo=None):
    """the gaps one sees into, single leaves in the sun; cielo: holes right through, only near the rim"""
    z=rumore(t.h,t.w,seme+7,1.05);o=t.a[...,3]>0;g=(z-L*.45>1.75-buchi*1.6)&(B>.8)&o;t.a[g,:3]=t.a[g,:3]*.35+np.array(R[0])*.5
    z=rumore(t.h,t.w,seme+8,.45);g=(z>sole)&(B>.45)&o;t.a[g,:3]=np.minimum(t.a[g,:3]*1.25+4,np.array(R[4]))
    if cielo:g=(rumore(t.h,t.w,seme+9,.75)>cielo)&(B<.93)&(B>.5);t.a[g]=0
def fronda(t,c,L,R,seme,tufo=(3.4,2.4),passo=.62,forza=.13,luce=.0,giro=False,frange=.58,grana=.6,allunga=.8,buchi=.30,orlo=.62,cielo=1.9,legno=None,sole_=1.75):
    """the leaves over the outline c: a dark inside, tufts over it from the top down, small ones along the rim, gaps; legno = bare wood that must stay"""
    f=giro_ if giro else liscio;r=t.r;B=f(c.astype(float),tufo[0]*.45);i=(B>.66)&c;t.a[i,:3]=(np.array(R[0])*.6+np.array(R[1])*.4);t.a[i,3]=255
    lum=lambda x,y:luce+forza*L[int(y),int(x)]+r.uniform(-.07,.07)
    P=[(x,y,tufo[0]*orlo*r.uniform(.8,1.2),tufo[1]*orlo*r.uniform(.8,1.2),lum(x,y)) for x,y in punti(r,B,.48,.72,(tufo[0]*.5,tufo[1]*.55),giro)]
    P+=[(x,y,tufo[0]*k,tufo[1]*k,lum(x,y)) for x,y in punti(r,B,.72,1.1,(tufo[0]*passo,tufo[1]*passo),giro) for k in(r.uniform(.8,1.25),)]
    v=t.a[...,3].copy();chioma(t,sorted(P,key=lambda q:q[1]+r.normal()*2.5),R,grana,frange,giro,seme,allunga)
    e=f(c.astype(float),.6)<.22;e&=(v==0);t.a[e]=0
    k=c&(t.a[...,3]==0)&(f(c.astype(float),.8)>.30)&(rumore(t.h,t.w,seme+5,.5)>-.45);q=np.clip(.42+.14*L+.12*rumore(t.h,t.w,seme+6,.6),0,1);t.a[k,:3]=rampa(R,q)[k];t.a[k,3]=255      # the frayed rim: single leaves
    spiragli(t,B,L,R,seme,buchi,sole_,cielo)
def piede(t,seme,h=(1,5)):
    """the foot is not cut with a ruler: the lowest dots go here and there, more towards the two ends"""
    r=np.random.default_rng(seme);z=morbido(r.normal(size=(1,t.w)),0,1.1)[0];z=z/z.std()
    for x in range(t.w):
        k=int(np.clip(1.2+1.3*z[x]+h[1]*abs(2*x/t.w-1)**4,0,h[1]));t.a[t.h-k:,x]=0 if k else t.a[t.h-k:,x]
def isole(t,n=7):
    """no loose dots in the air: pieces smaller than n go"""
    m=t.a[...,3]>127;v=np.zeros(m.shape,bool)
    for y,x in zip(*np.nonzero(m)):
        if v[y,x]:continue
        P=[(y,x)];v[y,x]=True
        for b,a in P:
            for j in(b-1,b,b+1):
                for i in(a-1,a,a+1):
                    if 0<=j<t.h and 0<=i<t.w and m[j,i] and not v[j,i]:v[j,i]=True;P.append((j,i))
        if len(P)<n:
            for b,a in P:t.a[b,a]=0
def in_piccolo(nome,w,h,n):
    """painted at twice the size, then halved"""
    def d(f):
        def p(t):g=Tela(nome,2*w,2*h);f(g);metti(t,g);isole(t,4);pari(t,n)
        F[nome]=(w,h,p);return f
    return d
def colore(n,w,h):
    """where today's picture shows bark: greyish dots"""
    c,m=oggi(n,w,h);return m&(c[...,2]>.52*c[...,1])&(c[...,1]>20)&(c[...,0]>=c[...,1]*.9)
def gruppi_(p,n):
    """n colours for the dots p, the eye's weights (as tools/pista.py does)"""
    k=np.array((.55,.77,.33));p=p*k;c=[p.mean(0)];r=np.random.default_rng(2);d=((p-c[0])**2).sum(1)
    while len(c)<n and d.sum()>0:q=p[r.choice(len(p),p=d/d.sum())];c.append(q);d=np.minimum(d,((p-q)**2).sum(1))
    c=np.array(c)
    for _ in range(40):i=((p[:,None]-c[None])**2).sum(2).argmin(1);c=np.array([p[i==j].mean(0) if (i==j).any() else c[j] for j in range(len(c))])
    return c[((p[:,None]-c[None])**2).sum(2).argmin(1)]/k
def quindici(t,legno,n=3):
    """15 colours, n of them kept for the bark: few dots, and in the reduction they would take the leaves' yellow"""
    m=t.a[...,3]>127;w=m&legno;f=m&~legno
    if w.any():t.a[w,:3]=gruppi_(t.a[w][:,:3],n)
    t.a[f,:3]=gruppi_(t.a[f][:,:3],15-(n if w.any() else 0))
def albero(t,n,R,seme,piede,c,rami=(),hue=.9,s=1.7,luce=.9,calmo=.88,nudo=None,mezzo=5,**k):
    """a tree: bare wood in the disc's outline from row piede down (nudo = other bare wood, a map), the crown over all the rest. Wood and leaves go back to today's light each on its own"""
    m,L,g=rif(n,t.w,t.h,s=s);y=np.arange(t.h)[:,None];legno=m&(y>=piede)&(np.abs(np.arange(t.w)-32)<=mezzo)
    if nudo is not None:legno|=m&nudo
    corteccia(t,legno|(m&(y>=piede-4)&(y<piede)&np.roll(legno,-4,0)),c,seme+20,piede,12);sotto=t.a.copy();t.a[:]=0;C=m&~legno;fronda(t,C,L,R,seme,**k)
    tinta(t,g,hue,luce,s);calma(t,calmo);v=(t.a[...,3]==0)|legno;t.a[v]=sotto[v]
    b,_=oggi(n,t.w,t.h);K=legno&(t.a[...,3]>0);B=b[legno][:,:3].mean(0);t.a[K,:3]*=B/t.a[K][:,:3].mean(0);C=(t.a[...,3]>0)&~K;B=b[m&~legno][:,:3].mean(0)
    for _ in range(3):A=t.a[C][:,:3].mean(0);t.a[C,:3]=np.clip(t.a[C,:3]*np.clip(B/A,.3,2),0,250)
    isole(t);quindici(t,legno)
# ---- the trees
@fig(64,128)
def faggio(t):albero(t,'4_14',OLIVA,100,110,BRUNO,mezzo=3,s=1.15,luce=1.,calmo=.8,tufo=(2.1,1.9),allunga=1.1,forza=.2,frange=.85,orlo=.5,buchi=.12)      # s small: the light crown and the dark hollows of the disc's stay where they are
@fig(64,128)
def quercia(t):
    n=colore('4_12',64,128);n[:74]=False;albero(t,'4_12',OLIVA,110,94,GRIGIO,nudo=n,tufo=(3.2,2.1),allunga=.7,forza=.17,frange=.75,orlo=.5)
@fig(64,128)
def frassino(t):
    n=colore('4_11',64,128);n[:56]=False;n[97:]=False;n[82:97,31:36]=True;albero(t,'4_11',OLIVA,120,110,BRUNO,nudo=n,tufo=(3.2,2.3),allunga=.8,forza=.17,frange=.75,orlo=.5)
@fig(64,128)
def carpino(t):albero(t,'4_13',OLIVA,130,106,BRUNO,tufo=(2.4,3.3),allunga=1.6,forza=.17,frange=.7,orlo=.55,buchi=.36)
@fig(64,128)
def tiglio(t):albero(t,'4_10',RAME,140,108,GRIGIO,tufo=(2.8,2.9),allunga=1.2,forza=.16,frange=.75,orlo=.5)
@fig(64,128)
def abete(t):albero(t,'4_21',ABETE,150,120,BRUNO,s=1.3,luce=1.,tufo=(3.1,1.35),allunga=.5,forza=.18,frange=.7,orlo=.5,grana=.55,buchi=.34)
@fig(64,64)
def nocciolo(t):albero(t,'4_15',VIVO,160,59,GRIGIO,tufo=(1.9,1.7),allunga=.9,forza=.17,frange=.8,orlo=.55,s=1.3,calmo=.62)
@fig(64,128)
def tasso(t):albero(t,'4_8',VIVO,170,112,GRIGIO,mezzo=2,s=1.3,luce=1.,tufo=(2.,1.8),allunga=.9,forza=.18,frange=.85,orlo=.5,buchi=.2)
# ---- the woods
def bosco_(t,n,seme,tronchi,tufo,allunga,base):
    """crowns above, trunks one sees among them, dark between, brambles at the foot; tiles left-right"""
    W,H=t.w,t.h;q=W//64;c,m=oggi(n,W,H);m,L,g=misura(c,m,True,1.7);r=t.r;y=np.arange(H)[:,None];t.a[m,:3]=np.array(FOLTO[0])*1.1;t.a[m,3]=255
    l=giro_(c[...,:3]@LUMA*m,.8);w=colore(n,W,H)&(y>=30);nudo=m&(giro_(w.astype(float),.8)>.33)&(y>=36)
    for x,la,su,storto in tronchi:                                                                    # each trunk a line of its own, lit at the left, up into the crown
        x,la=x*q,la*q;f=r.uniform(0,6)
        for j in range(su,H):
            u=(H-1-j)/(H-su);X=x+storto*q*u+.6*q*np.sin(j*.21+f);a=la*(1+.5*max(0,1-(H-1-j)/5)-.3*u);i0=int(np.floor(X-a/2))
            for i in range(i0,int(np.ceil(X+a/2))):
                v=(i+.5-X)/a+.5;k=np.interp(v,(0,.35,1),(1.,1.18,.42))*(1+.22*(r.random()-.5))*(.7 if r.random()<.10 else 1)
                if base or m[j,i%W]:t.px(i%W,j,np.array(GRIGIO,float)*k*np.interp(j-su,(0,14),(.45,1)))
    tr=t.a.copy();t.a[:]=0;corpo=(tr[...,:3]@LUMA>24)&(tr[...,3]>0)
    foglie=m&((y<base) if base else ((y<31+4*rumore(H,W,seme+40,2.))|((l>17+5*rumore(H,W,seme+41,1.2))&~nudo)));fronda(t,foglie,L,FOLTO,seme,giro=True,tufo=tufo,allunga=allunga,forza=.18,frange=.7,orlo=.5,buchi=.34,cielo=2.3)
    t.a[~m&(t.a[...,3]>0)&(y>=34)]=0;v=t.a[...,3]==0;t.a[v]=tr[v];return m,L,g,corpo&v
def chiudi(t,n,g,legno=None,hue=1.,luce=.9,calmo=.8):
    tinta(t,g,hue,luce,1.7,True);tinta(t,g,.6,.8,1.5,True);calma(t,calmo,1.6,True);pari(t,n)
    if legno is not None:
        w=legno&(t.a[...,3]>0);A=t.a[w][:,:3].mean(0);q=np.array(GRIGIO,float);t.a[w,:3]=(t.a[w][:,:3]@LUMA)[:,None]*q/(q@LUMA)
        quindici(t,w,4);pari(t,n,.5)
@fig(64,64)
def bosco(t):
    m,L,g,l=bosco_(t,'5_22',200,((8.6,1.8,36,.6),(20.6,2.1,33,-.5),(29,2.5,44,.4),(35.6,2,34,-1.5),(42.6,2.6,40,.3),(52,2.2,42,-.5),(59,2.2,40,.6)),(2.8,2.1),.8,0)
    t.a[-6:][t.a[-6:,:,3]==0]=(12,14,4,255);chiudi(t,'5_22',g,l)
@fig(128,64)
def bosco_alto(t):
    m,L,g,l=bosco_(t,'5_23',220,(),(5.,2.1),.42,45)
    c,_=oggi('5_23',128,64);y=np.arange(64)[:,None];z=m&(y>=44);b=Tela('b',128,64);corteccia(b,z,GRIGIO,231,40,8);v=z&((t.a[...,3]==0)|(y>=50));t.a[v]=b.a[v]
    e=z&((c[...,1]>c[...,2]*2.1)|(giro_(m.astype(float),1.)<.45))&(rumore(64,128,233,.7,1.)>-.35);E=rampa(FOLTO,np.clip(.42+.16*L+.22*rumore(64,128,234,.6,.9),0,1));t.a[e,:3]=E[e];t.a[e,3]=255          # ivy on the trunks, brambles
    chiudi(t,'5_23',g,v&~e,calmo=.66)
# ---- the row of crowns over the wall: three pictures, one drawing at the joints
def _tufi(n,seme,zona=(0,64),tufo=(3.,2.3)):
    """the tufts of one picture: (x,y,rx,ry,light,order)"""
    m,L,g=_banda(n);r=np.random.default_rng(seme);B=giro_(m.astype(float),1.3) if n=='5_25' else liscio(m.astype(float),1.3);B=B.copy();B[:,:zona[0]]=0;B[:,zona[1]:]=0;P=[]
    for lo,hi,k in((.46,.72,.52),(.72,1.1,1.)):
        for x,y in punti(r,B,lo,hi,(tufo[0]*.62*k**.5,tufo[1]*.62*k**.5),n=='5_25'):q=k*r.uniform(.8,1.25);P.append((x,y,tufo[0]*q,tufo[1]*q,.19*L[int(y),int(x)]+r.uniform(-.08,.08),y+r.normal()*2.5))
    return P
def _banda(n,K=9):
    """outline and light of today's; the ends go over to the middle picture's (its left edge to its right edge) near the joint"""
    M=oggi('5_25',64,64)[0]
    def bordo(lato):
        s,d=M[:,:K],M[:,-K:];e=(M[:,:1]+M[:,-1:])/2;u=(np.arange(K)/K)[None,:,None];return s*u+e*(1-u) if lato==0 else d*u[:,::-1]+e*(1-u[:,::-1])
    c=oggi(n,64,64)[0];w=np.clip(1.25-np.arange(K)/(K-1)*1.25,0,1)[None,:,None]
    if n!='5_24':c[:,:K]=c[:,:K]*(1-w)+bordo(0)*w
    if n!='5_26':c[:,-K:]=c[:,-K:]*(1-w[:,::-1])+bordo(1)*w[:,::-1]
    return misura(c,c[...,3]>127,n=='5_25',1.7)
def chioma_(t,n):
    m,L,g=_banda(n);P=_tufi('5_25',301);C=[(x+d,)+q for x,*q in P for d in(-64,0,64) for q in(tuple(q),)]
    if n=='5_25':T=C
    elif n=='5_24':T=_tufi(n,302,(0,58))+[q for q in C if q[0]>=58]
    else:T=_tufi(n,303,(6,64))+[q for q in C if q[0]<6]
    f=giro_ if n=='5_25' else liscio;B=f(m.astype(float),1.3);i=(B>.66)&m;t.a[i,:3]=np.array(OLIVA[0])*.6+np.array(OLIVA[1])*.4;t.a[i,3]=255
    chioma(t,[q[:5] for q in sorted(T,key=lambda q:q[5])],OLIVA,.6,.62,False,300,.8);e=f(m.astype(float),.6)<.22;t.a[e]=0
    k=m&(t.a[...,3]==0)&(f(m.astype(float),.8)>.25)&(rumore(64,64,305,.5)>-.7);t.a[k,:3]=rampa(OLIVA,np.clip(.42+.15*L+.12*rumore(64,64,306,.6),0,1))[k];t.a[k,3]=255
    spiragli(t,B,L,OLIVA,300,.32,2.3);w=n=='5_25';tinta(t,g,1.5,.9,1.7,w);tinta(t,g,.9,.8,1.4,w);calma(t,.86,1.6,w);isole(t)
for _n,_r in(('chioma','5_25'),('chioma_sin','5_24'),('chioma_des','5_26')):
    def _c(t,q=_r):chioma_(t,q);pari(t,'5_25',.5) if q=='5_25' else _unisci(t,q)
    F[_n]=(64,64,_c)
def _unisci(t,n,K=8):
    """an end: its own mean light, but at the joint exactly the dots of the middle picture"""
    pari(t,n,.5);c=Tela('chioma',64,64);F['chioma'][2](c);u=np.clip(np.arange(K)/(K-1)*1.5-.25,0,1)[None,:,None];S=slice(64-K,64) if n=='5_24' else slice(0,K);u=u if n=='5_24' else u[:,::-1];a,b=t.a[:,S],c.a[:,S]
    q=(a[...,3:]>0)&(b[...,3:]>0);z=np.where(q,a*(1-u)+b*u,np.where(u>.5,b,a));t.a[:,S]=z
# ---- the field hedges
def siepe_(t,n,R,seme,terra):
    """a clipped hedge, one picture = 10 m x 2.3 m: a dot is four times as wide as high, so the leaves are drawn tall; twigs and dark at the foot, grass before it"""
    m,L,g=rif(n,64,64,True,2.4);r=t.r;t.a[m,:3]=np.array(R[0]);t.a[m,3]=255;fronda(t,m,L,R,seme,giro=True,tufo=(1.9,3.1),allunga=1.7,forza=.11,frange=.6,buchi=.40,orlo=.6,sole_=1.6);t.a[~m]=0;t.a[-6:][t.a[-6:,:,3]==0]=(*R[1],255)
    for _ in range(70):                                                                              # stems seen between the leaves
        x=r.uniform(0,64);y=r.uniform(26,63);h=r.uniform(4,12);s=r.normal()*.12
        for j in np.arange(0,h,.8):
            X,Y=int(x+s*j)%64,int(y-j)
            if t.a[Y,X,:3]@LUMA<R[1][1]*1.25:t.px(X,Y,np.array(terra,float)*(1.1-.5*j/h))
    tinta(t,g,.8,.85,2.4,True);calma(t,.85,1.6,True)
    for _ in range(90):
        x=r.integers(64);h=r.integers(2,7);c=np.array(((62,72,14),(80,88,24),(48,58,10))[r.integers(3)],float)
        for j in range(h):t.px(x,63-j,c*(.55+.5*j/h))
    pari(t,n)
def tetto_(t,n,R,seme,tufo,allunga):
    """the hedge seen from above: the same leaves, long across the picture; tiles on 4 sides"""
    c,m=oggi(n,64,64);g=morbido(c[...,:3],2.6);L=g@LUMA;L=(L-L.mean())/max(L.std(),1);t.a[...,:3]=R[1];t.a[...,3]=255;r=t.r;P=[]
    for x,y in punti(r,np.ones((64,64)),0,2,(tufo[0]*.62,tufo[1]*.62),True):
        k=r.uniform(.8,1.25);l=.12*L[int(y),int(x)]+r.uniform(-.14,.14);P+=[(x,y+d,tufo[0]*k,tufo[1]*k,l) for d in(-64,0,64)]
    chioma(t,P,R,.55,.6,True,seme,allunga);z=rumore(64,64,seme+7,1.);t.a[z>1.7,:3]*=.65
    o=morbido(t.a[...,:3]@LUMA,2.6);t.a[...,:3]*=np.clip((g@LUMA)/np.maximum(o,5),.5,1.7)[...,None]**.9;l=t.a[...,:3]@LUMA;o=morbido(l,1.6);t.a[...,:3]*=((o+(l-o)*.5)/np.maximum(l,3))[...,None];pari(t,n)
@fig(64,64)
def siepe_campo(t):siepe_(t,'5_0',SPINO,400,(74,46,18))
@fig(64,64)
def siepe_scura(t):siepe_(t,'5_2',SCURO,410,(62,46,24))
@fig(64,64)
def siepe_campo_cima(t):tetto_(t,'5_1',SPINO,420,(3.6,1.25),.36)
@fig(64,64)
def siepe_scura_cima(t):tetto_(t,'5_3',SCURO,430,(3.6,1.25),.36)
# ---- not on the disc: low plants of the meadow and of the wood's edge
def felce(t,x,y,h,a,v,R=FELCE,giro=True):
    """one frond: a bent rib, leaflets on both sides, shorter to the tip"""
    r=t.r
    for j in np.arange(0,h,.8):
        u=j/h;X=x+np.sin(a)*j+np.sign(a)*h*.22*u*u;Y=y-np.cos(a)*j+h*.22*u**3;l=max(1,h*.24*(1-u)**.8*min(1,u*5+.3));k=np.clip(v*(.6+.6*u),0,1)
        for s in(-1,1):
            for q in np.arange(0,l,.8):
                xx,yy=int(X+s*q),int(Y+q*.45-(0 if s<0 else .4))
                if giro:xx%=t.w
                if int(j/.8)%2==0:t.px(xx,yy,rampa(R,np.array([[k*(1.08 if s<0 else .72)*(1-.25*q/l)]]))[0,0])
        t.px(int(X)%t.w if giro else int(X),int(Y),rampa(R,np.array([[k*1.1]]))[0,0])
@fig(64,64)
def siepe(t):
    """undergrowth at the foot of the wood: bramble and elder behind, ferns before them, nettles, dry stems; ragged top; tiles left-right"""
    r=t.r;z=morbido(r.normal(size=(1,64)),0,4.2)[0];z=np.clip(z/z.std(),-1.6,1.3);yy,xx=np.mgrid[:64,:64]+.5;top=19+3.6*z[None];m=np.broadcast_to(yy>top,(64,64));L=np.clip((top+13-yy)/12,-1.1,1.3)+.35*rumore(64,64,700,3.2)
    fronda(t,m,L,FOLTO,701,tufo=(3.1,2.4),forza=.14,luce=.04,giro=True,buchi=.2,frange=.7,orlo=.5,sole_=2.2)
    for _ in range(9):                                                                               # dry stems
        x=r.uniform(0,64);h=r.uniform(20,40);s=r.normal()*.25
        for j in np.arange(0,h,.7):t.px(int(x+s*j)%64,int(63-j),np.array((92,80,52))*(.45+.5*j/h))
    t.a[44:,:,:3]*=np.linspace(.85,.45,20)[:,None,None]
    for x0,y0,h in((25,50,20),(57,47,18),(9,63,30),(45,62,25),(33,64,15)):                                                      # four ferns, each a crown of fronds from one foot
        for b in(-1.15,1.05,-.6,.7,.08):felce(t,x0+b*2,y0,h*(1-.12*abs(b))*r.uniform(.75,1.15),b+r.normal()*.16,r.uniform(.5,.9)*(.78 if y0<55 else 1))
    for _ in range(46):
        x=r.uniform(0,64);h=r.uniform(3,8);s=r.normal()*.2;v=r.uniform(.4,.75)
        for j in np.arange(0,h,.7):t.px(int(x+s*j)%64,int(63-j),rampa(FELCE,np.array([[v*(.35+.7*j/h)]]))[0,0])
    calma(t,.75,1.6,True);pari(t,'5_22',.2,1.)
@fig(64,32)
def ciuffo_a(t):
    """tall wet meadow grass: deep green at the foot, a few pale straw ears"""
    lame(t,135,[(46,62,12),(58,74,18),(36,50,8)],20,.30);lame(t,80,[(78,90,28),(92,98,38),(66,80,20)],28,.30);lame(t,26,[(96,96,44),(110,106,54)],30,.26,semi=(134,124,74));lame(t,60,[(44,60,10),(58,74,16)],13,.4,folte=1.2);calma(t,.72);piede(t,761)
@fig(64,32)
def ciuffo_b(t):
    """ferns in a clump, nettles, a few heads of cow parsley"""
    r=t.r;lame(t,80,[(44,58,12),(56,72,18),(36,48,8)],14,.4,x0=6,x1=58,folte=.95)
    for i in range(17):b=(i*7%17)/8-1;felce(t,32+b*9,31,(24-7*abs(b))*r.uniform(.8,1.1),b*.95+r.normal()*.08,r.uniform(.5,.85),giro=False)
    for b,h in((-.35,26),(.12,29),(.5,23)):
        for j in np.arange(8,h,.7):t.px(int(32+b*(12+j*.4)),int(31-j),(70,84,30))
        X,Y=int(32+b*(12+h*.4)),31-h
        for dx,dy,k in((-2,1,.8),(-1,0,1.),(0,0,1.05),(1,0,.95),(2,1,.75),(-1,1,.8),(0,1,.85),(1,1,.7)):t.px(X+dx,Y+dy,np.array((160,162,136))*k)
    calma(t,.8);piede(t,762)
@fig(64,32)
def cespi(t):
    """a low gorse bush, dark green, a few yellow flowers; heather gone over at its foot"""
    r=t.r;yy,xx=np.mgrid[:32,:64]+.5;f=5+4*np.sin(xx*.17+.8)**2+18*np.abs((xx-32)/30)**2.8;m=(yy>f)&(np.abs(xx-32)<29.5-2.*np.clip((yy-25)/6,0,1));L=np.clip((17-yy)/9,-1.2,1.2)-.3*np.sin(xx*.4)
    fronda(t,m,L-.2,FELCE,750,tufo=(2.3,2.1),forza=.14,luce=.02,allunga=1.2,buchi=.2,frange=.75,orlo=.5,sole_=2.4);calma(t,.7);lum=t.a[...,:3]@LUMA;B=liscio(m.astype(float),1.2)
    for x,y in punti(r,B*(yy<22)*(rumore(32,64,752,3.)>-.1),.55,1.1,(2.6,2.2))[:20]:
        t.px(int(x),int(y),np.array((164,140,24))*r.uniform(.8,1.05))
        if r.random()<.4:t.px(int(x)+1,int(y),(128,108,18))
    for i in range(30):
        x=(15,44,51)[i%3]+r.normal()*3;h=r.uniform(3,10);s=r.normal()*.25
        if 4<x<60:
            for j in np.arange(0,h,.7):t.px(int(x+s*j),int(31-j),np.array((88,64,62) if j>h*.45 else (50,54,20))*(.7+.3*j/h))
    lame(t,34,[(46,62,12),(58,74,18)],7,.36,folte=2.);isole(t,4);piede(t,751);t.a[...,:3]*=(.80,.78,.80)       # the game lights low plants more than the woods: seen at 149 s it shone
@fig(64,32)
def sassi(t):
    """flat grey limestone fallen from the wall, moss on top, wet grass at the foot"""
    r=t.r;yy,xx=np.mgrid[:32,:64]+.5
    for i,(cx,cy,a,b,k) in enumerate(((21,21,16,8.5,1.),(30,13,11,5.,1.06),(47,24,12,7,.94),(33,28,9,4.2,.86),(58,29,5,3.2,1.),(5,29,4.6,3.2,.95))):
        f=r.uniform(0,6.28,3);dx,dy=(xx-cx)/a,(yy-cy)/b;g=np.arctan2(dy,dx);d=np.maximum(np.abs(dx*.96+dy*.10),np.abs(dy*.97-dx*.12))*.68+np.hypot(dx,dy)*.38+.04*np.sin(3*g+f[0])+.03*np.sin(5*g+f[1]);m=d<1
        z=dy+.25*dx+.14*rumore(32,64,760+i,3);v=k*np.where(z<-.34,1.24,np.where(dx-.3*dy>.62,.55,.84))*(1+.07*rumore(32,64,766,.6)+.08*rilievo(rumore(32,64,767,1.3)));c=np.array((92,90,78))*v[...,None]
        q=np.abs(dy-.25+.08*rumore(32,64,770+i,2))<.09;c[q]*=.62;e=(rumore(32,64,775+i,1.6)-1.1*z>.75);c[e]=np.array((58,72,18))*(v[e]*(1+.12*rumore(32,64,777,.6)[e]))[:,None];o=(d<1.12)&(t.a[...,3]>0)&~m;t.a[o,:3]*=.6;t.a[m,:3]=c[m];t.a[m,3]=255
    lame(t,64,[(46,62,12),(60,76,18),(78,88,28)],10,.3,folte=2.)
SECCHE=set(F)                                                                                        # all already at the light and hue of today's: disegna.py must not touch them again
def voci():
    for l in open(os.path.join(_QUI,'voci.tsv')):
        if l.strip() and l[0]!='#':
            f=l.rstrip('\n').split('\t');yield f[0],int(f[1]),int(f[2])
if __name__=='__main__':
    V={n:(w,h) for n,w,h in voci()}
    for n in F:
        if sys.argv[1:] and n not in sys.argv[1:]:continue
        w,h,f=F[n];assert V[n]==(w,h),(n,V[n],(w,h));t=Tela(n,w,h);f(t);a=rgba_(t.a);Image.fromarray(a).save(os.path.join(_QUI,n+'.png'));print(n)
