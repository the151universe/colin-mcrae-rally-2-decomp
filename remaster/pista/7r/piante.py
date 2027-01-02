"""piante.py [name...]: all that grows in Kenya, seen from the side: umbrella acacias, the thicket, the wood, bushes, savanna grass; and the low plants of the disc's bare foreground -> pista/7r/<name>.png
Leaves are tufts laid one over the other from the back to the front, dark gaps between; outline and broad light of a plant are those of the disc's (Q, only measured). Alpha only 0 or 255.
F[name]=(w,h,paint). Every picture already comes out at the light and hue of today's (pari): whoever calls F has nothing to add."""
import sys,os;sys.dont_write_bytecode=True
_QUI=os.path.dirname(os.path.abspath(__file__));sys.path.insert(1,os.path.join(_QUI,'../2r'))
from tela import *
_Q=__import__('os').path.join(__import__('os').path.dirname(__import__('os').path.abspath(__file__)),'../../build/ritagli/7/')
F={}
def fig(w,h):
    def d(f):F[f.__name__]=(w,h,f);return f
    return d
OLIVA=[(14,14,3),(38,35,7),(70,62,14),(106,96,27),(146,134,54)]               # acacia leaves, dusty olive
VERDE=[(9,14,4),(26,34,8),(50,59,17),(80,90,31),(116,124,54)]
VERDEB=[(8,13,11),(22,34,26),(42,60,42),(68,90,62),(106,128,92)]               # blue-green
DORO=[(20,15,2),(48,39,4),(82,68,8),(118,100,18),(154,134,46)]                 # olive in the low sun
RUGGINE=[(22,11,4),(52,29,8),(90,56,15),(128,85,28),(164,120,54)]              # the rust crowns
ROSSA=[(26,9,2),(58,24,3),(94,46,6),(130,72,14),(164,104,34)]
MACCHIA=[(8,10,4),(24,30,9),(46,56,18),(74,86,31),(106,116,50)]                # thorn scrub
MACCHIAO=[(12,11,5),(32,31,10),(60,58,20),(92,88,34),(124,118,54)]
PAGLIA=[(22,20,4),(56,48,10),(98,82,20),(140,118,38),(180,156,70)]             # dry grass
CHIARA=(150,132,92);BRUNA=(112,72,24);SCURA=(74,66,48);GRIGIA=(96,100,84)      # barks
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
def rif(n,w,h,giro=False,s=2.2):
    """today's picture as a measure only: outline, broad light (about 0, spread 1), broad hue"""
    c,m=oggi(n,w,h);return misura(c,m,giro,s)
def misura(c,m,giro=False,s=2.2):
    f=(lambda z,q:morbido(z,q)) if giro else liscio;k=f(m.astype(float),s);g=f(c[...,:3]*m[...,None],s)/np.maximum(k,.02)[...,None];L=g@LUMA;L=(L-L[m].mean())/max(L[m].std(),1);return m,np.clip(L,-2,2.2),g
def pari(t,n,hue=.8,luce=1.):
    """the mean light and hue of today's picture"""
    b=np.array(Image.open(_Q+n+'.png').convert('RGBA')).astype(float);B=b[b[...,3]>127][:,:3].mean(0);m=t.a[...,3]>127
    for _ in range(3):
        A=t.a[m][:,:3].mean(0);k=(B/(B@LUMA))/np.maximum(A/(A@LUMA),.02);t.a[...,:3]*=np.clip(k,.3,1.6)**hue;A=np.clip(t.a[m][:,:3],0,255).mean(0);t.a[...,:3]*=B@LUMA*luce/(A@LUMA)
    t.a[...,:3]=np.clip(t.a[...,:3],0,250)
def calma(t,k,s=1.6):
    """the contrast from leaf to leaf at k of its strength: far away hard dots glitter"""
    m=t.a[...,3]>127;l=t.a[...,:3]@LUMA;o=liscio(l*m,s)/np.maximum(liscio(m.astype(float),s),.05);t.a[...,:3]*=np.clip((o+(l-o)*k)/np.maximum(l,3),.5,3)[...,None]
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
    f=morbido if giro else liscio;m=t.a[...,3]>127;o=f((t.a[...,:3]@LUMA)*m,s)/np.maximum(f(m.astype(float),s),.05);t.a[...,:3]*=np.clip((np.maximum(g@LUMA,5)/np.maximum(o,5)),.4,1.75)[...,None]**luce
    o=f(t.a[...,:3]*m[...,None],3.)/np.maximum(f(m.astype(float),3.),.05)[...,None];k=(g/np.maximum(g@LUMA,1)[...,None])/np.maximum(o/np.maximum(o@LUMA,1)[...,None],.05);t.a[...,:3]*=np.clip(k,.6,1.6)**quanto
def spiragli(t,B,L,R,seme,buchi=.30,sole=1.75,cielo=None):
    """the gaps one sees into, single leaves in the sun; cielo: holes right through, only near the rim"""
    z=rumore(t.h,t.w,seme+7,1.05);o=t.a[...,3]>0;g=(z-L*.45>1.75-buchi*1.6)&(B>.8)&o;t.a[g,:3]=t.a[g,:3]*.35+np.array(R[0])*.5
    z=rumore(t.h,t.w,seme+8,.45);g=(z>sole)&(B>.45)&o;t.a[g,:3]=np.minimum(t.a[g,:3]*1.25+4,np.array(R[4]))
    if cielo:g=(rumore(t.h,t.w,seme+9,.75)>cielo)&(B<.93)&(B>.5);t.a[g]=0
def fronda(t,c,L,R,seme,tufo=(3.4,2.4),passo=.62,forza=.13,luce=.0,giro=False,frange=.58,grana=.6,allunga=.8,buchi=.30,orlo=.62,cielo=1.9,legno=None,sole_=1.75):
    """the leaves over the outline c: a dark inside, tufts over it from the top down, small ones along the rim, gaps; legno = bare wood that must stay"""
    f=morbido if giro else liscio;r=t.r;B=f(c.astype(float),tufo[0]*.45);i=(B>.66)&c;t.a[i,:3]=(np.array(R[0])*.6+np.array(R[1])*.4);t.a[i,3]=255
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
def ramo(t,P,largo,c,seme):
    """a branch seen among the leaves, only where there are leaves"""
    P=np.array(P,float);L=np.r_[0,np.cumsum(np.hypot(*np.diff(P,axis=0).T))];foglie=rumore(t.h,t.w,seme+30,1.3)
    for q in np.arange(0,L[-1],.4):
        x,y=np.interp(q,L,P[:,0]),np.interp(q,L,P[:,1]);w=np.interp(q/L[-1],(0,1),largo)
        for i in np.arange(0,max(w,1),.5):
            X,Y=int(x-w/2+i),int(y)
            if 0<=X<t.w and 0<=Y<t.h and t.a[Y,X,3] and foglie[Y,X]<.9-1.3*q/L[-1]:t.px(X,Y,np.array(c,float)*(1.12-.6*i/max(w,1)))
def acacia(t,n,R,seme,sotto,c,rami=(),hue=.9,s=1.8,luce=.85,**k):
    """a tree: its bare wood in the disc's outline, the crown above the line sotto [(x,row)...]"""
    m,L,g=rif(n,t.w,t.h,s=s);S=np.interp(np.arange(t.w),*zip(*sotto))[None] if not isinstance(sotto,int) else np.full((1,t.w),sotto);y=np.arange(t.h)[:,None]
    corteccia(t,m&(y>=S-3),c,seme+20,S.min(),14);C=m&(y<S);fronda(t,C,L,R,seme,**k)
    q=t.a.copy();legno=m&(y>=S);tinta(t,g,hue,luce,s);calma(t,.86);v=t.a.copy();t.a[...,:3]=q[...,:3];z=liscio(g@LUMA,3.);a=liscio((q[...,:3]@LUMA)*legno,3.)/np.maximum(liscio(legno.astype(float),3.),.05);t.a[...,:3]*=np.clip(z/np.maximum(a,5),.6,1.6)[...,None]**.8;t.a[~legno,:3]=v[~legno,:3]
    b,_=oggi(n,t.w,t.h);B=b[legno][:,:3].mean(0);K=legno&(t.a[...,3]>0);t.a[K,:3]*=B/t.a[K][:,:3].mean(0)
    if c is CHIARA:l=(t.a[...,:3]@LUMA);k=np.clip((l-l[K].mean()*.95)/30,0,.75)[...,None];w=np.array((186,170,134.));w=w/(w@LUMA);t.a[...,:3]=np.where(K[...,None],t.a[...,:3]*(1-k)+l[...,None]*w*k,t.a[...,:3])      # cream where the sun lies
    C=(t.a[...,3]>0)&~legno;B=b[m&~legno][:,:3].mean(0)
    for _ in range(3):A=t.a[C][:,:3].mean(0);t.a[C,:3]=np.clip(t.a[C,:3]*np.clip(B/A,.3,2),0,250)
    for P,w in rami:ramo(t,P,w,np.array(c)*(b[legno][:,:3]@LUMA).mean()/(np.array(c)@LUMA)*.8,seme)
    isole(t)
# ---- the acacias
@fig(64,128)
def acacia_1(t):acacia(t,'4_1',RUGGINE,100,[(0,50),(14,50),(17,44),(24,42),(44,40),(50,48),(52,66),(63,66)],(136,92,36),tufo=(3.2,2.8),allunga=1.2,forza=.15)
@fig(64,128)
def acacia_2(t):acacia(t,'4_2',DORO,110,[(0,62),(20,66),(24,54),(32,50),(40,54),(63,58)],CHIARA,[(((33,58),(28,48),(26,40),(24,30)),(3,1)),(((36,56),(40,44),(44,34)),(2,1))],tufo=(3.6,2.6),forza=.16)
@fig(64,128)
def acacia_3(t):acacia(t,'4_3',OLIVA,120,[(0,40),(14,42),(20,46),(40,46),(48,38),(63,38)],CHIARA,[(((36,58),(37,44),(38,34)),(3,1)),(((30,56),(24,44),(20,36)),(2,1))],tufo=(3.3,2.2),forza=.16)
@fig(64,128)
def acacia_5(t):acacia(t,'4_5',VERDEB,130,[(0,34),(16,40),(30,38),(44,42),(52,46),(63,34)],GRIGIA,[(((26,44),(22,32),(18,22)),(2,1)),(((38,44),(42,32),(44,22)),(2,1))],tufo=(3.2,2.2),forza=.15)
@fig(64,128)
def acacia_6(t):acacia(t,'4_6',OLIVA,140,[(0,50),(20,50),(28,48),(40,48),(46,46),(63,40)],CHIARA,[(((37,56),(46,44),(52,34)),(2,1))],tufo=(3.4,2.2),forza=.16)
@fig(64,128)
def acacia_7(t):acacia(t,'4_7',ROSSA,150,[(0,48),(16,50),(24,54),(40,53),(46,50),(63,48)],BRUNA,[(((37,60),(36,46),(30,34)),(2,1)),(((38,54),(44,42),(50,32)),(2,1))],tufo=(3.6,2.2),forza=.14)
@fig(64,128)
def acacia_8(t):acacia(t,'4_8',OLIVA,160,[(0,44),(14,50),(22,48),(36,48),(42,52),(63,50)],CHIARA,tufo=(3.3,2.3),forza=.16)
@fig(64,128)
def acacia_13(t):acacia(t,'4_13',VERDEB,170,[(0,58),(20,62),(26,58),(36,58),(44,68),(63,72)],(82,74,64),tufo=(3.4,2.6),forza=.15)
@fig(64,128)
def acacia_14(t):acacia(t,'4_14',DORO,180,[(0,50),(8,49),(18,51),(28,54),(42,53),(50,49),(63,54)],BRUNA,[(((29,62),(26,50),(20,40)),(2,1)),(((32,60),(38,48),(44,38)),(2,1))],tufo=(4.,2.),forza=.15,allunga=.65,hue=1.35)
@fig(64,128)
def acacia_15(t):acacia(t,'4_15',VERDE,190,[(0,74),(14,70),(20,62),(38,60),(42,70),(63,70)],(120,100,30),tufo=(3.6,2.8),forza=.15,hue=1.35)
@fig(64,128)
def acacia_16(t):acacia(t,'4_16',VERDE,200,[(0,46),(16,48),(24,52),(42,53),(48,48),(63,46)],(104,82,38),[(((33,64),(32,50),(28,38)),(2,1)),(((34,60),(40,46),(46,36)),(2,1))],tufo=(3.8,2.1),forza=.17,allunga=.7,hue=1.35)
@fig(64,128)
def acacia_17(t):acacia(t,'4_17',VERDEB,210,[(0,56),(16,56),(24,54),(34,60),(44,58),(63,56)],(120,120,100),[(((37,62),(32,48),(24,34)),(2,1)),(((37,60),(44,44),(48,30)),(2,1))],tufo=(3.4,2.4),forza=.16)
# ---- the thicket: four pictures, one drawing at the joints
def giunte(n):
    """outline and broad light of one picture of the thicket, going over near its joints to an edge common to all four"""
    K=9;Y={q:oggi(q,64,64)[0] for q in('5_0','5_1','5_2','5_3')}
    s=np.mean([liscio(Y[q],1.6)[:,:K] for q in('5_1','5_2','5_3')],0);d=np.mean([liscio(Y[q],1.6)[:,-K:] for q in('5_0','5_1','5_2')],0)
    u=np.arange(K)/(2*K);e=np.concatenate([d*(1-u[None,::-1,None]*0),s],1);x=np.linspace(0,1,2*K)[None,:,None];mid=(d[:,-1:]+s[:,:1])/2
    e=e*(np.abs(x-.5)*2)**.7+mid*(1-(np.abs(x-.5)*2)**.7)                                             # 2K columns, the joint in the middle, no step there
    top=(np.arange(64)[:,None]>7.5+1.6*np.sin(np.arange(2*K)*.55+.6)[None]);c=Y[n].copy();w=np.clip(1.25-np.arange(K)/(K-1)*1.25,0,1)
    for lato in(0,1):
        if (n=='5_0' and lato==0) or (n=='5_3' and lato==1):continue
        z=e[:,K:] if lato==0 else e[:,:K];v=(w if lato==0 else w[::-1])[None,:,None];S=slice(0,K) if lato==0 else slice(64-K,64)
        al=z[...,3:]/255;z=np.concatenate([z[...,:3]/np.maximum(al,.35),np.where(top[:,K:] if lato==0 else top[:,:K],255.,0.)[...,None]],2);p=c[:,S];rgb=np.where((p[...,3:]>127)|(v>.5),p[...,:3]*(1-v)+z[...,:3]*v,p[...,:3]);a=p[...,3:]*(1-v)+z[...,3:]*v;c[:,S]=np.concatenate([rgb,a],2)
    return c
def erba_piede(t,seme,n,tinte=((96,82,28),(118,98,38),(74,68,20)),h=(3,8),dove=None):
    """savanna grass in front of the foot: loose blades, the plant stands in it; wraps"""
    r=np.random.default_rng(seme);T=np.array(tinte,float)
    for _ in range(n):
        x=r.uniform(0,t.w);k=int(r.integers(*h));s=r.normal()*.28;c=T[r.integers(len(T))]*r.uniform(.75,1.1)
        if dove is not None and not dove[int(x)]:continue
        for j in range(k):
            X,Y=int(x+s*j)%t.w,t.h-1-j
            if t.a[Y,X,3] or j<3:t.px(X,Y,c*(.5+.6*j/k))
def macchia_(t,n):
    sin,des=n=='5_0',n=='5_3';c=giunte(n);m=c[...,3]>127
    for q in range(2):m&=liscio(m.astype(float),.7)>.3
    if not sin and not des:m[-8:]=True
    _,L,g=misura(c,m,False,2.);r=np.random.default_rng(3001);J=[]
    _,Lj,gj=misura(giunte('5_1'),giunte('5_1')[...,3]>127,False,2.)
    # tufts of the joint: the same in all four; the others keep away from it
    B=np.ones((64,64))
    for i,y in enumerate(np.arange(9.5,66,.62)):
        x=(-5.2,1.6,-1.8,5.2)[i%4]+r.uniform(-1.5,1.5);k=r.uniform(.8,1.25);y1=y+r.uniform(-1,1);J.append((x,y1,3.1*k,2.5*k,.13*Lj[min(63,max(9,int(y1))),int(x)%64]+r.uniform(-.09,.09),r.normal()*2.5))
    r=t.r;Bm=liscio(m.astype(float),1.4);Bm[:,:7]=np.where(np.full((64,1),not sin),0,Bm[:,:7]);Bm[:,-7:]=np.where(np.full((64,1),not des),0,Bm[:,-7:])
    Bv=liscio(m.astype(float),1.4);i=Bv>.62;t.a[i,:3]=np.array(MACCHIA[0])*.6+np.array(MACCHIA[1])*.4;t.a[i,3]=255
    lum=lambda x,y:.17*L[int(y),int(x)]+r.uniform(-.08,.08);P=[]
    for x,y in punti(r,Bm,.48,.72,(1.7,1.4)):P.append((x,y,2.*r.uniform(.8,1.2),1.7*r.uniform(.8,1.2),lum(x,y),r.normal()*2.5))
    for x,y in punti(r,Bm,.72,1.1,(2.,1.6)):k=r.uniform(.75,1.25);P.append((x,y,3.2*k,2.5*k,lum(x,y),r.normal()*2.5))
    for x,y,a,b,l,z in J:
        if not sin:P.append((x,y,a,b,l,z))
        if not des:P.append((x+64,y,a,b,l,z))
    chioma(t,[q[:5] for q in sorted(P,key=lambda q:q[1]+q[5])],MACCHIA,.6,.5,False,300,.85)
    e=(liscio(m.astype(float),.6)<.2);t.a[e]=0
    z=np.arange(64)[:,None]<62;k=m&z&(t.a[...,3]==0)&(liscio(m.astype(float),.8)>.3)&(rumore(64,64,305,.5)>-.5);t.a[k,:3]=rampa(MACCHIA,np.clip(.48+.13*L+.14*rumore(64,64,306,.6),0,1))[k];t.a[k,3]=255                    # the frayed rim
    Lg=L.copy();spiragli(t,Bv,Lg,MACCHIA,300,.30,1.8)
    for k in range(5):                                                                               # dry thorny stems seen in the dark
        x=r.uniform(12,52);y=r.uniform(38,62);n_=r.uniform(8,20);s=r.normal()*.35
        for j in np.arange(0,n_,.7):
            X,Y=int(x+s*j),int(y-j)
            if 8<X<56 and Y>14 and t.a[Y,X,3] and t.a[Y,X,:3]@LUMA<44:t.px(X,Y,np.array((104,88,56))*(.95-.35*j/n_))
    tinta(t,g,.7,.9,2.);isole(t)
    if not sin and not des:t.a[-3:][t.a[-3:,:,3]==0]=(20,22,8,255)
    t.a[...,:3]*=1.02;erba_piede(t,303,46,h=(2,6),dove=None if not(sin or des) else [liscio(m.astype(float),1.)[-3,x]>.6 for x in range(64)])
for _n,_r in(('macchia_a','5_1'),('macchia_b','5_2'),('macchia_des','5_3'),('macchia_sin','5_0')):
    def _m(t,q=_r):macchia_(t,q)
    F[_n]=(64,64,_m)
# ---- savanna grass
def cespo(t,m,g,x0,y0,x1,y1,seme,n=640,lungo=(7,15)):
    """one clump of grass: blades from one foot, fanning out as far as the disc's outline; olive at the foot, straw at the tips"""
    r=np.random.default_rng(seme);M=np.zeros(m.shape,bool);M[y0:y1,x0:x1]=m[y0:y1,x0:x1];yy,xx=np.nonzero(M);bx=xx.mean();by=yy.max();h=by-yy.min();T=np.array(PAGLIA,float);V=np.array(VERDE,float);C=liscio(M.astype(float),1.);G=g@LUMA
    fondo=(liscio(M.astype(float),2.2)>.80);v=np.clip(.16+.10*rumore(t.h,t.w,seme,.7)+G/330,0,.6);t.a[fondo,:3]=(rampa(V,v)*.6+rampa(T,v)*.4)[fondo];t.a[fondo,3]=255
    for q in sorted(range(n),key=lambda q:r.random()):
        i=r.integers(len(xx));X,Y=xx[i]+.5,float(yy[i]);d=(by-Y)/h;a=np.arctan2(X-bx,(by-Y)+h*.30)*.95+r.normal()*.13;k=r.uniform(*lungo)*(.7+.4*d);v0=np.clip(.16+G[yy[i],xx[i]]/170,.15,.80)*r.uniform(.74,1.24);w0=np.clip(d*1.5+r.normal()*.2,0,1)
        for j in np.arange(0,k,.6):
            u=j/k;x,y=int(X-np.sin(a)*j),int(Y+np.cos(a)*j)                                          # from the tip to the foot
            if not(x0<=x<x1 and y0<=y<=by):break
            v=np.clip(v0*(1.05-.55*u),0,1)[None,None];w=w0*(1-.6*u);t.px(x,y,rampa(T,v)[0,0]*w+rampa(V,v)[0,0]*(1-w))
    t.a[(C<.20)&(np.arange(t.h)[:,None]>=y0)&(np.arange(t.h)[:,None]<y1)&(np.arange(t.w)[None]>=x0)&(np.arange(t.w)[None]<x1)]=0
@fig(128,128)
def ciuffi(t):
    m,L,g=rif('4_4',128,128,s=2.)
    for i,(x0,y0) in enumerate(((0,0),(64,0),(0,64),(64,64))):cespo(t,m,g,x0,y0,x0+64,y0+64,400+i)
    tinta(t,g,1.1,.7,2.);calma(t,.85);isole(t,4);pari(t,'4_4',1.)
# ---- bushes
def cespuglio(t,n,R,seme,**k):
    m,L,g=rif(n,t.w,t.h,s=2.2);fronda(t,m,L,R,seme,**k);tinta(t,g,1.2,.9,2.);calma(t,.82);B=liscio(m.astype(float),1.2);r=np.random.default_rng(seme)
    for x in np.nonzero(m[-1] if m[-1].any() else m.any(0))[0]:                                        # a few blades: it stands in the grass
        if r.random()<.42:
            for j in range(int(r.integers(1,5)+3*(r.random()<.2))):
                if t.a[t.h-1-j,x,3]:t.px(x,t.h-1-j,np.array((92,82,24))*(.42+.09*j))
    isole(t);pari(t,n)
@fig(64,64)
def cespuglio_a(t):cespuglio(t,'4_9',VERDE,420,tufo=(3.,2.4),forza=.17)
@fig(64,64)
def cespuglio_b(t):cespuglio(t,'4_10',OLIVA,430,tufo=(3.2,2.4),forza=.16)
@fig(64,64)
def cespuglio_c(t):cespuglio(t,'4_12',VERDE,440,tufo=(2.7,2.6),forza=.15,luce=.02)
@fig(64,128)
def cespugli(t):
    m,L,g=rif('4_11',64,128,s=2.);fronda(t,m,L,VERDE,450,tufo=(2.7,2.5),forza=.16,buchi=.3);tinta(t,g,1.2,.9,1.8);calma(t,.80);r=np.random.default_rng(455);f=np.nonzero(m.any(1))[0];meta=f[np.nonzero(np.diff(f)>1)[0][0]]
    for b in(meta,f[-1]):
        for x in np.nonzero(m[b])[0]:
            if r.random()<.55:
                for j in range(int(r.integers(2,6))):
                    if t.a[b-j,x,3]:t.px(x,b-j,np.array((96,84,24))*(.5+.13*j))
    isole(t);pari(t,'4_11')
def in_piccolo(nome,w,h,n):
    """painted at twice the size, then halved"""
    def d(f):
        def p(t):g=Tela(nome,2*w,2*h);f(g);metti(t,g);isole(t,4);pari(t,n)
        F[nome]=(w,h,p);return f
    return d
@fig(64,64)
def cespuglio_rosso(t):
    """a dry bush, 64x64 as on the disc: twigs that fork again and again from one foot, one dot wide, in the disc's own fine outline; small dead leaves among them"""
    m,L,g=rif('4_0',64,64,s=2.);r=t.r;R=np.array(ROSSA,float);B=liscio(m.astype(float),1.6);v=.30+.10*L+.05*rumore(64,64,461,.6);t.a[m,:3]=rampa(ROSSA,np.clip(v,.08,.6))[m]*.8;t.a[m,3]=255
    def cresci(x,y,a,h,k):
        c=R[min(4,2+k//2)]*r.uniform(.8,1.2)
        for q in np.arange(0,h,.6):
            X,Y=int(x+np.sin(a)*q),int(y-np.cos(a)*q)
            if not(0<=X<64 and 0<=Y<64) or not m[Y,X]:break
            t.px(X,Y,c*(1+.12*L[Y,X]))
            if X<63 and m[Y,X+1] and k<2:t.px(X+1,Y,c*.5)
        x+=np.sin(a)*h;y-=np.cos(a)*h
        if k<5:
            for s in(-1,1):cresci(x,y,a+s*r.uniform(.18,.62),h*r.uniform(.62,.88),k+1)
    for a in(-.75,-.4,-.12,.1,.38,.7):cresci(32+a*6,63,a,r.uniform(13,17),0)
    z=rumore(64,64,466,.5);k=m&(z>1.25);t.a[k,:3]=R[4]*1.05;k=m&(z<-1.2)&(B>.6);t.a[k,:3]*=.45
    tinta(t,g,.5,.75,2.);pari(t,'4_0')
# ---- the other trees
@fig(64,128)
def euforbia(t):
    """candelabra: grey-green arms that leave the foot, bend and go straight up, ribbed, pale at the left edge"""
    m,L,g=rif('4_18',64,128,s=1.8);r=t.r;B=liscio(m.astype(float),1.);i=liscio(m.astype(float),1.6)>.72;t.a[i,:3]=(20,25,16);t.a[i,3]=255;corteccia(t,m&(np.arange(128)[:,None]>112),(62,64,48),470);A=[]
    for x in range(1,63):
        v=np.nonzero(m[:,x])[0]
        if not len(v):continue
        for k in range(4):
            y=v[0]+(0 if k==0 else r.uniform(6,78));y<118 and A.append((x+r.uniform(-.4,.4),y))
    for x,y in sorted(A,key=lambda q:q[1]+r.normal()*6):
        fondo=min(122,y+r.uniform(26,58));k=r.uniform(.6,1.32);fase=r.integers(5);c=np.array(((92,102,66),(78,90,60),(106,110,72))[r.integers(3)],float)*k
        for q in np.arange(y,fondo,.8):
            u=(q-y)/(fondo-y);X=int(x+(32-x)*.75*max(0,u-.45)**1.6*2.2);Y=int(q)
            if not(0<=X<63) or B[Y,X]<.30:continue
            f=(1.12-.55*u)*(1.1 if u<.08 else 1)*(.86 if (int(q)+fase)%5==0 else 1);t.px(X,Y,c*f)
            if m[Y,X+1]:t.px(X+1,Y,c*f*.42)
    tinta(t,g,.8,.8,1.8);calma(t,.62,1.3);t.a[~m&(liscio(m.astype(float),.6)<.35)]=0;isole(t);pari(t,'4_18')
@fig(64,128)
def albero_19(t):acacia(t,'4_19',VERDEB,480,[(0,74),(14,84),(26,88),(30,68),(40,66),(46,72),(63,76)],(110,104,72),tufo=(2.8,3.),allunga=1.1,forza=.16,hue=1.4)
@fig(64,128)
def albero_23(t):acacia(t,'4_23',VERDE,490,[(0,92),(24,92),(25,64),(31,64),(32,92),(63,92)],BRUNA,tufo=(3.,1.7),allunga=.6,forza=.13,buchi=.22,orlo=.7)
@fig(64,128)
def albero_26(t):acacia(t,'4_26',DORO,500,[(0,76),(24,76),(27,70),(33,70),(36,76),(63,76)],BRUNA,tufo=(2.5,3.3),allunga=1.6,forza=.14,hue=1.2)
@fig(64,128)
def albero_secco(t):
    """bare: only wood, long cracks"""
    m,L,g=rif('4_24',64,128,s=1.6);corteccia(t,m,(150,118,64),510);z=rumore(128,64,511,2.4,.42);k=(z>1.5)&m;t.a[k,:3]*=.58;tinta(t,g,.6,.5,1.6);pari(t,'4_24')
@in_piccolo('albero_25',32,64,'4_25')
def _a(t):acacia(t,'4_25',VERDEB,520,50,GRIGIA,tufo=(3.6,2.4),forza=.15)
@in_piccolo('alberello',32,64,'4_28')
def _b(t):
    m,L,g=rif('4_28',64,128,s=1.6);corteccia(t,m,(110,104,30),530);r=t.r
    for y,x in zip(*np.nonzero(m)):
        if r.random()<.55 and not 22<x<30:t.px(x,y,np.array(((60,66,14),(120,120,34),(150,144,50))[r.integers(3)],float))
    tinta(t,g,.6,.6,1.6)
def meta_(nome,n,f):
    def p(t):
        g=Tela(nome,128,128);f(g);metti(t,g);isole(t,30);pari(t,n)
    F[nome]=(64,64,p)
def _29(t):acacia(t,'4_29',RUGGINE,540,[(0,75),(50,72),(62,72),(74,66),(84,72),(127,75)],BRUNA,tufo=(5.4,3.),allunga=1.,forza=.14,buchi=.4)
def _30(t):acacia(t,'4_30',ROSSA,550,[(0,28),(38,28),(44,48),(74,50),(80,66),(94,66),(96,92),(127,92)],SCURA,tufo=(5.4,2.8),allunga=.7,forza=.16,hue=.7)
meta_('albero_29','4_29',_29);meta_('albero_30','4_30',_30)
# ---- the wood
def bosco_(t,n,seme):
    """a high wall of round crowns, blue-green above, olive and straw bushes at the foot; the joints as in the thicket: the same tufts at both edges of both pictures"""
    K=9;Y=[oggi(q,64,64)[0] for q in('5_4','5_5')];c=oggi(n,64,64)[0];s=np.mean([liscio(q,1.6)[:,:K] for q in Y],0);d=np.mean([liscio(q,1.6)[:,-K:] for q in Y],0);mid=(d[:,-1:]+s[:,:1])/2;w=np.clip(1.25-np.arange(K)/(K-1)*1.25,0,1)[None,:,None];u=(np.arange(K)/K)[None,:,None]**.7
    s=s*u+mid*(1-u);d=d*u[:,::-1]+mid*(1-u[:,::-1]);on=5.2+1.5*np.sin((np.arange(64)+32)%64*.62+.4);R0=lambda S:np.where(np.arange(64)[:,None]>on[None,S],255.,0.)[...,None]
    for z,S,v in((s,slice(0,K),w),(d,slice(64-K,64),w[:,::-1])):z=np.concatenate([z[...,:3]/np.maximum(z[...,3:]/255,.35),R0(S)],2);p=c[:,S];rgb=np.where((p[...,3:]>127)|(v>.5),p[...,:3]*(1-v)+z[...,:3]*v,p[...,:3]);c[:,S]=np.concatenate([rgb,p[...,3:]*(1-v)+z[...,3:]*v],2)
    m=c[...,3]>127;m[-20:]=True;m=liscio(m.astype(float),1.1)>.5;m[-20:]=True;m|=np.maximum.accumulate(liscio(m.astype(float),1.)>.8,0);_,L,g=misura(c,m,False,1.8);r=t.r;B=liscio(m.astype(float),1.2);i=B>.6;t.a[i,:3]=(14,20,10);t.a[i,3]=255;P=[]
    zona=np.ones((64,64),bool);zona[:,:6]=False;zona[:,-6:]=False
    for x,y in punti(r,B*zona,.48,1.1,(1.8,1.5)):k=r.uniform(.75,1.25)*(.65 if B[int(y),int(x)]<.72 else 1);P.append((x,y,2.8*k,2.2*k,.20*L[int(y),int(x)]+r.uniform(-.08,.08),r.normal()*2.5))
    q=np.random.default_rng(6001)
    for i,y in enumerate(np.arange(7.5,66,.62)):
        x=(-4.6,1.5,-1.6,4.6)[i%4]+q.uniform(-1.2,1.2);k=q.uniform(.8,1.25);l=.17*float(np.clip(((mid[min(63,int(y)),0,:3]@LUMA)-55)/20,-1.6,1.6))+q.uniform(-.09,.09);o=q.normal()*2.5;P+=[(x,y,2.8*k,2.2*k,l,o),(x+64,y,2.8*k,2.2*k,l,o)]
    chioma(t,[p[:5] for p in sorted(P,key=lambda p:p[1]+p[5])],MACCHIA,.6,.5,False,600,.85);t.a[liscio(m.astype(float),.6)<.2]=0
    k=m&(t.a[...,3]==0)&(liscio(m.astype(float),.8)>.3)&(rumore(64,64,605,.5)>-.5);t.a[k,:3]=rampa(MACCHIA,np.clip(.48+.13*L,0,1))[k];t.a[k,3]=255;spiragli(t,B,L,MACCHIA,600,.28)
    tinta(t,g,1.25,.95,1.8);calma(t,.85);isole(t,20);t.a[-4:][t.a[-4:,:,3]==0]=(24,26,10,255);t.a[...,:3]=np.minimum(t.a[...,:3],170);
    for a in range(4):                                                                               # pale trunks between the bushes
        x=r.uniform(10,52);y=int(r.uniform(24,34))
        for j in range(y,int(y+r.uniform(14,24))):
            if t.a[j,int(x),3] and t.a[j,int(x),:3]@LUMA<46:t.px(int(x),j,(82,74,38))
    erba_piede(t,615,60,((104,86,30),(86,76,24),(70,66,20)),(3,8))
for _n,_r2 in(('bosco_a','5_4'),('bosco_b','5_5')):
    def _w(t,q=_r2):bosco_(t,q,0)
    F[_n]=(64,64,_w)
# ---- not on the disc: low plants of the savanna
@fig(64,64)
def siepe(t):
    """undergrowth at the foot of the thicket: thorn scrub, straw grass, dry stems; tiles left-right"""
    r=t.r;z=morbido(r.normal(size=(1,64)),0,4.6)[0];z=z/z.std();yy,xx=np.mgrid[:64,:64]+.5;top=20+3.4*z[None];m=np.broadcast_to(yy>top,(64,64));L=np.clip((top+13-yy)/12,-1.1,1.3)+.35*rumore(64,64,700,3.2)
    fronda(t,m,L,VERDE,701,tufo=(3.,2.3),forza=.12,luce=.06,giro=True,buchi=.12,sole_=2.4)
    for _ in range(12):                                                                              # thorny stems, one side twig each
        x=r.uniform(0,64);h=r.uniform(16,40);s=r.normal()*.32;c=np.array((84,78,38))
        for j in np.arange(0,h,.7):t.px(int(x+s*j)%64,int(63-j),c*(.45+.5*j/h))
        for j in np.arange(0,h*.25,.7):t.px(int(x+s*h*.6+(1 if s<0 else -1)*j*.8)%64,int(63-h*.6-j*.7),c*.85)
    T=np.array(PAGLIA,float)
    for _ in range(230):                                                                             # the grass it stands in
        x=r.uniform(0,64);h=r.uniform(6,19)*(1+.35*np.sin(x*.196+1));s=r.normal()*.2;v=r.uniform(.45,.85)
        for j in np.arange(0,h,.7):t.px(int(x+s*j)%64,int(63-j),rampa(T,np.array([[v*(.35+.7*j/h)]]))[0,0])
    calma(t,.62);pari(t,'5_0',.35,1.2)
@fig(64,32)
def ciuffo_a(t):
    """tall savanna grass: olive foot, straw-gold ears"""
    lame(t,130,[(66,64,18),(80,76,24),(54,56,14)],20,.30);lame(t,95,[(116,98,30),(132,110,40),(98,86,26)],29,.30,semi=(152,126,54));lame(t,56,[(66,64,18),(84,78,24)],13,.4,folte=1.2);calma(t,.75);piede(t,761)
@fig(64,32)
def ciuffo_b(t):
    """red oat grass: a low tuft, rust tips hanging over"""
    r=t.r;lame(t,120,[(82,72,24),(100,82,30),(64,60,18)],17,.45,x0=6,x1=58,folte=.95)
    for _ in range(84):
        b=r.normal()*.42
        if abs(b)>1:continue
        x=32+b*22;h=(27-12*b*b)*r.uniform(.34,1.05);s=b*.5+r.normal()*.08;c=np.array([(140,70,26),(118,56,20),(162,96,42)][r.integers(3)])*r.uniform(.85,1.1)
        for j in np.arange(0,h,.7):
            u=j/h;X,Y=int(x+s*j+np.sign(s)*3*max(0,u-.75)),int(31-j);t.px(X,Y,c if u>.72 else np.array((104,86,34))*(.55+.5*u))
            if u>.78:t.px(X+1,Y+1,c*.7)
    piede(t,762)
@fig(64,32)
def cespi(t):
    """a low thorn bush: small olive leaves on bare twigs, dry grass at the foot; soft, or in the game it flickers black and white"""
    r=t.r;yy,xx=np.mgrid[:32,:64]+.5;f=5+4*np.sin(xx*.17+.8)**2+18*np.abs((xx-32)/30)**2.8;m=(yy>f)&(np.abs(xx-32)<29.5-2.*np.clip((yy-25)/6,0,1));L=np.clip((17-yy)/9,-1.2,1.2)-.3*np.sin(xx*.4)
    for _ in range(26):
        a=r.normal()*.8;h=r.uniform(14,30)
        for j in np.arange(0,h,.6):t.px(int(32+np.sin(a)*j*1.25),int(31-np.cos(a)*j),np.array((92,80,46))*(.5+.5*j/h))
    fronda(t,m,L-.25,VERDE,750,tufo=(2.7,2.),forza=.13,luce=.07,buchi=.10,cielo=1.6,sole_=2.4)
    calma(t,.6);lame(t,26,[(84,80,26),(98,90,32),(66,66,20)],7,.36,folte=2.);piede(t,751)
@fig(64,32)
def sassi(t):
    """brown-grey stones, cracked, dusty on top, dry grass at the foot"""
    r=t.r;yy,xx=np.mgrid[:32,:64]+.5
    for i,(cx,cy,a,b,k) in enumerate(((22,20,16,12.5,1.),(46,24,12,8.5,1.08),(34,28,9,5,.86),(58,29,5,3.6,1.),(5,29,4.6,3.8,.95))):
        f=r.uniform(0,6.28,3);dx,dy=(xx-cx)/a,(yy-cy)/b;g=np.arctan2(dy,dx);d=np.maximum(np.abs(dx*.9+dy*.35),np.abs(dy*.95-dx*.25))*.55+np.hypot(dx,dy)*.54+.05*np.sin(3*g+f[0])+.03*np.sin(5*g+f[1]);m=d<1
        z=dy+.45*dx+.12*rumore(32,64,760+i,3);v=k*np.where(z<-.28,1.22,np.where(dx-.3*dy>.32,.55,.86))*(1+.06*rumore(32,64,766,.6)+.08*rilievo(rumore(32,64,767,1.3)));c=np.array((112,84,56))*v[...,None]
        q=np.abs(dx*.8+dy*.5-.12+.05*rumore(32,64,770+i,2))<.045;c[q]*=.5;l=(rumore(32,64,775,1.4)>1.1)&(z<.1);c[l]=c[l]*.6+np.array((146,122,80))*.4;t.a[m,:3]=c[m];t.a[m,3]=255
    lame(t,60,[(112,94,34),(140,116,50),(88,78,26)],10,.3,folte=2.)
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
