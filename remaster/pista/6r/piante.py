"""piante.py: all that grows, seen from the side: round dark holm oaks and limes, the leafy wall of the wood, the tree line, broom and box, one pine; and the low plants of a dry hillside.
Leaves are tufts laid one over the other from the back to the front, dark gaps between; outline and broad light of a tree are those of the disc's (blurred, Q). Alpha only 0 or 255."""
from comune import *
F={}
def fig(w,h):
    def d(f):F[f.__name__]=(w,h,f);return f
    return d
LECCIO=[(11,14,5),(27,33,12),(50,58,21),(78,86,34),(112,118,54)]               # holm oak: dark, full
QUERCIA=[(14,15,5),(34,36,12),(62,63,23),(94,92,36),(130,124,58)]             # oak in the late light: olive
TIGLIO=[(10,14,8),(24,32,17),(46,56,29),(78,88,47),(118,124,74)]              # lime: cooler, pale where the sun lies
PIOPPO=[(10,15,6),(24,35,13),(44,60,24),(68,88,36),(98,118,54)]
BRUNA=[(16,14,8),(36,33,18),(60,56,31),(88,82,47),(120,112,68)]               # dusty, brown-olive
ROVERE=[(17,13,11),(38,31,24),(64,54,42),(94,82,64),(124,114,88)]             # a dusty crown, bare twigs in it: brown going violet
BOSSO=[(9,13,5),(24,32,11),(44,55,20),(70,82,34),(102,112,56)]
GINESTRA=[(12,15,7),(32,38,17),(60,68,31),(94,102,50),(132,138,78)]
PINO=[(8,12,7),(22,30,16),(40,50,27),(64,74,41),(94,100,60)]
CORTECCIA=(74,66,48);GRIGIA=(112,98,82)
def rif(n,w,h,giro=False,s=2.6):
    """today's picture as a measure only, at w x h: outline, broad light (about 0, spread 1), broad hue"""
    b=np.array(Image.open(Q+n+'.png').convert('RGBA')).astype(float);b[...,:3]*=b[...,3:]/255;c=np.dstack([np.array(Image.fromarray(b[...,i].astype(np.float32)).resize((w,h),Image.BICUBIC)) for i in range(4)])
    m=c[...,3]>127;f=(lambda z,q:morbido(z,q)) if giro else liscio;k=f(m.astype(float),s);g=f(c[...,:3]*m[...,None],s)/np.maximum(k,.02)[...,None];L=g@LUMA;L=(L-L[m].mean())/max(L[m].std(),1);return m,np.clip(L,-2,2.2),g
def punti(r,B,lo,hi,passo,giro=False,y0=0,y1=999,prove=5000):
    """middles of tufts where the blurred outline B lies between lo and hi, never nearer than passo (x,y)"""
    h,w=B.shape;P=[]
    for _ in range(prove):
        x,y=r.uniform(0,w),r.uniform(max(0,y0),min(h,y1))
        if not lo<=B[int(y),int(x)]<hi:continue
        if P:
            q=np.array(P);dx=np.abs(q[:,0]-x);dx=np.minimum(dx,w-dx) if giro else dx
            if (np.hypot(dx/passo[0],(q[:,1]-y)/passo[1])<1).any():continue
        P.append((x,y))
    return P
def corteccia(t,m,y0,c=CORTECCIA,seme=1,ombra=9):
    """the trunk: each run of dots under row y0 is a round stem, lit at the left, bark in short strokes, dark under the crown"""
    z=rumore(t.h,t.w,seme,1.6,.6)
    for y in range(y0,t.h):
        x=0
        while x<t.w:
            if not m[y,x]:x+=1;continue
            e=x
            while e<t.w and m[y,e]:e+=1
            for i in range(x,e):v=(i+.5-x)/(e-x);t.px(i,y,np.array(c,float)*np.interp(v,(0,.3,1),(1.12,1.05,.42))*(1+.13*z[y,i])*np.interp(y-y0,(0,ombra),(.45,1)))
            x=e
def tinta(t,g,quanto=.55,luce=.8,s=2.6):
    """the broad hue and the broad light (its masses, sun and shade) of today's picture come back"""
    m=t.a[...,3]>127;o=liscio((t.a[...,:3]@LUMA)*m,s)/np.maximum(liscio(m.astype(float),s),.05);t.a[...,:3]*=np.clip((np.maximum(g@LUMA,5)/np.maximum(o,5)),.4,1.75)[...,None]**luce
    m=t.a[...,3]>127;o=liscio(t.a[...,:3]*m[...,None],4.)/np.maximum(liscio(m.astype(float),4.),.05)[...,None];k=(g/np.maximum(g@LUMA,1)[...,None])/np.maximum(o/np.maximum(o@LUMA,1)[...,None],.05);t.a[...,:3]*=np.clip(k,.6,1.6)**quanto
def fronda(t,m,L,R,seme,tufo=(3.6,3.),passo=.62,forza=.13,luce=.0,sotto=999,giro=False,frange=.5,grana=.6,allunga=1.,buchi=.30,orlo=.62):
    """the leaves: a dark inside, tufts over it from the top down, small ones along the outline; then the gaps one sees into"""
    r=t.r;c=m.copy();c[min(sotto,t.h):]=False;B=(morbido if giro else liscio)(c.astype(float),tufo[0]*.55);yy=np.arange(t.h)[:,None]
    i=B>.66;t.a[i,:3]=(np.array(R[0])*.6+np.array(R[1])*.4);t.a[i,3]=255
    lum=lambda x,y:luce+forza*L[int(y),int(x)]+r.uniform(-.07,.07)
    P=[(x,y,tufo[0]*orlo*r.uniform(.8,1.2),tufo[1]*orlo*r.uniform(.8,1.2),lum(x,y)) for x,y in punti(r,B,.50,.70,(tufo[0]*.55,tufo[1]*.55),giro)]
    P+=[(x,y,tufo[0]*k,tufo[1]*k,lum(x,y)) for x,y in punti(r,B,.70,1.1,(tufo[0]*passo,tufo[1]*passo),giro) for k in(r.uniform(.8,1.25),)]
    chioma(t,sorted(P,key=lambda q:q[1]+r.normal()*2.5),R,grana,frange,giro,seme,allunga)
    z=rumore(t.h,t.w,seme+7,1.15);g=(z+(-L)*.45>1.75-buchi*1.6)&(B>.8)&(t.a[...,3]>0);t.a[g,:3]=t.a[g,:3]*.35+np.array(R[0])*.5             # gaps
    z=rumore(t.h,t.w,seme+8,.45);g=(z>1.75)&(B>.45)&(t.a[...,3]>0);t.a[g,:3]=np.minimum(t.a[g,:3]*1.2+3,np.array(R[4]))               # single leaves in the sun
    e=(morbido if giro else liscio)(c.astype(float),.7)<.12;t.a[e&(yy<sotto),3]=0
def isole(t,n=9):
    """no loose dots in the air: pieces smaller than n go"""
    m=t.a[...,3]>127;v=np.zeros(m.shape,bool)
    for y,x in zip(*np.nonzero(m)):
        if v[y,x]:continue
        P=[(y,x)];v[y,x]=True
        for b,a in P:
            for j,i in((b+1,a),(b-1,a),(b,a+1),(b,a-1)):
                if 0<=j<t.h and 0<=i<t.w and m[j,i] and not v[j,i]:v[j,i]=True;P.append((j,i))
        if len(P)<n:
            for b,a in P:t.a[b,a]=0
def albero(t,n,R,seme,sotto,c=CORTECCIA,hue=.55,s=2.2,luce=.85,**k):
    """a tree on its trunk: sotto = the row where the crown ends"""
    m,L,g=rif(n,t.w,t.h,s=s);corteccia(t,m,sotto-6,c,seme+20,14);fronda(t,m,L,R,seme,sotto=sotto,**k);tinta(t,g,hue,luce,s);isole(t)
# ---- single trees
@fig(64,128)
def albero_2(t):albero(t,'4_2',PIOPPO,300,113,tufo=(3.7,2.8),forza=.12)
@fig(64,128)
def albero_3(t):albero(t,'4_3',TIGLIO,310,114,hue=.35,luce=.12,tufo=(2.7,3.2),forza=.12,allunga=.7,frange=.55,buchi=.24)          # luce: its shady half was one black ball against pale rock
@fig(64,128)
def albero_4(t):albero(t,'4_4',QUERCIA,320,106,tufo=(3.6,3.4),forza=.15,allunga=.8,frange=.52)
@fig(64,128)
def albero_6(t):albero(t,'4_6',LECCIO,330,85,tufo=(3.5,2.9),forza=.16)
@fig(64,128)
def albero_7(t):albero(t,'4_7',BRUNA,340,100,tufo=(3.1,2.7),forza=.13)
@fig(128,128)
def albero_36_(t):albero(t,'4_36',QUERCIA,350,77,GRIGIA,tufo=(6.6,3.),forza=.15)
@fig(128,128)
def pino_(t):
    """flat ragged boughs, the light between them"""
    m,L,g=rif('4_37',128,128,s=2.);corteccia(t,m,84,GRIGIA,365,14);r=t.r
    fronda(t,m,L,PINO,360,sotto=107,tufo=(5.6,2.),passo=.6,forza=.14,frange=.62,grana=.7,orlo=.75,buchi=.36);tinta(t,g,.5);t.a[~m&(np.arange(128)[:,None]<104)&(rumore(128,128,366,.8)>-.4)]=0
for _n in('albero_36','pino'):
    def _p(t,n=_n):g=Tela(n,128,128);F[n+'_'][2](g);metti(t,g)
    F[_n]=(64,64,_p)
# ---- bushes
@fig(64,64)
def cespuglio_a(t):
    """box, holm oak: a round mound of small leaves"""
    m,L,g=rif('4_0',64,64);fronda(t,m,L,BOSSO,400,tufo=(3.1,2.5),forza=.16,frange=.5,buchi=.3);tinta(t,g,.5)
def getti(t,m,L,R,seme,n,lungo=(6,13),su=.62):
    """upright shoots: thin, dark at the foot, pale at the tip, leaning out from the middle"""
    r=np.random.default_rng(seme);T=np.array(R,float);B=liscio(m.astype(float),1.5);P=sorted([(r.uniform(2,t.w-2),r.uniform(2,t.h-3)) for _ in range(n)],key=lambda q:q[1])
    for x,y in P:
        if B[int(y),int(x)]<.45:continue
        h=r.uniform(*lungo);s=(x-t.w/2)/t.w*.5+r.normal()*.10;l=np.clip(su+.15*L[int(y),int(x)]+r.uniform(-.1,.1),.2,1)
        for j in np.arange(0,h,.8):
            u=j/h;X,Y=int(x+s*j),int(y-j+h*.4)
            if 0<=X<t.w and 0<=Y<t.h and liscio_ok(B,X,Y):
                k=(.18+(l-.12)*u**.8)*4;q=min(int(k),3);t.px(X,Y,T[q]*(1-(k-q))+T[q+1]*(k-q))
                if u<.75 and X+1<t.w and t.a[Y,X+1,3]:t.a[Y,X+1,:3]*=.80
def liscio_ok(B,X,Y):return B[Y,X]>.22
@fig(64,64)
def cespuglio_b(t):
    """broom: a sheaf of upright green shoots, dark within, its tips free against the sky"""
    m,L,g=rif('4_1',64,64);yy,xx=np.mgrid[:64,:64]+.5;q=m&(yy>13+.018*(xx-31)**2);fronda(t,q,L,GINESTRA,410,tufo=(2.4,2.4),luce=-.14,forza=.12,frange=.6,buchi=.3);r=np.random.default_rng(415);T=np.array(GINESTRA,float)
    for _ in range(330):
        an=r.normal()*.52;d=r.uniform(.30,1.04)
        if abs(an)>1.45:continue
        X1=31+31*d*np.sin(an)*1.02;Y1=61-60*d*np.cos(an)**.55*r.uniform(.93,1.);n=r.uniform(6,13);sx=np.sin(an)*.42+r.normal()*.05;l=r.uniform(.55,.95)*(1.05-.35*Y1/64)
        for j in np.arange(0,n,.9):
            u=j/n;x,y=int(X1-sx*j),int(Y1+j)
            if 0<=x<64 and 0<=y<62 and (u<.65 or t.a[y,x,3]):
                k=np.clip(l*(1.05-.75*u),0,.999)*4;i=int(k);t.px(x,y,T[i]*(1-(k-i))+T[i+1]*(k-i))
                if x+1<64 and t.a[y,x+1,3] and u<.6:t.a[y,x+1,:3]*=.74
    m2=t.a[...,3]>0;tinta(t,np.where(m[...,None],g,g),.5,.6)
# ---- the wood
def cupola(t,x,y,a,b,R,seme,luce=.0,tufo=(3.7,3.),fitto=.30,giro=True,forma=1.):
    """one round crown: tufts over a dome lit from the upper left, dark beneath"""
    r=t.r;P=[]
    for _ in range(int(a*b*fitto)):
        an,q=r.uniform(0,6.28),np.sqrt(r.random());u,v=q*np.cos(an),q*np.sin(an);k=r.uniform(.75,1.2);P.append((x+a*u,y+b*v,tufo[0]*k,tufo[1]*k,luce+.10-(.23*v+.10*u)*forma-.10*max(0,q-.75)*(v>0)+r.uniform(-.07,.07)))
    for d in np.arange(0,6.28,.42/max(a,b)*8):
        if np.sin(d)<.35:P.append((x+a*np.cos(d)*1.02,y+b*np.sin(d)*1.02,tufo[0]*.55,tufo[1]*.55,luce+.10-(.18*np.sin(d)+.08*np.cos(d))*forma))
    chioma(t,sorted(P,key=lambda q:q[1]+r.normal()*2),R,.6,.5,giro,seme)
def spiragli(t,seme,soglia,R,y0=0):
    """dark gaps between the leaves, single leaves in the sun"""
    z=rumore(t.h,t.w,seme,1.2);yy=np.arange(t.h)[:,None];p=(t.a[...,3]>0)&(np.roll(t.a[...,3],4,0)>0)&(yy>y0);g=(z>soglia)&p;t.a[g,:3]=t.a[g,:3]*.4+np.array(R[0])*.45;g=(rumore(t.h,t.w,seme+1,.45)>1.8)&p;t.a[g,:3]=np.minimum(t.a[g,:3]*1.26+4,(146,140,76))
def erba_piede(t,y,n,seme,tinte=((92,88,44),(108,98,56),(76,76,34)),giro=True,h=(4,9)):
    """dry grass along the foot, uneven, wrapping"""
    r=np.random.default_rng(seme);T=np.array(tinte,float);z=rumore(t.h,t.w,seme,3)[0]
    for x in range(t.w):
        for Y in range(int(y+2.*z[x]),t.h):t.px(x,Y,T[2]*r.uniform(.72,1.02))
    for _ in range(n):
        x=r.uniform(0,t.w);b=r.uniform(y+2,t.h);k=int(r.integers(*h));s=r.normal()*.25;c=T[r.integers(len(T))]*r.uniform(.8,1.1)
        for j in range(k):t.px(int(x+s*j)%t.w,int(b-j),c*(.6+.5*j/k))
def bosco_(t):
    """THE wood: big round oak crowns above one another down to the ground, olive where the late sun lies, almost black between"""
    r=t.r;t.rect(0,44,128,128,(17,18,7));C=[(x,y) for x,y in punti(r,np.ones((128,128)),0,2,(25,17),True,40,112)]+[((i+.5+r.uniform(-.2,.2))*128/5,r.uniform(27,36)) for i in range(5)]
    for i,(x,y) in enumerate(sorted(C,key=lambda q:q[1])):
        k=r.uniform(.8,1.2)*(1-.18*(y-30)/80);R=(QUERCIA,LECCIO,BRUNA,ROVERE,LECCIO,ROVERE,TIGLIO)[(i*3+r.integers(2))%7];R=[tuple(.66*a+.34*b for a,b in zip(u,v)) for u,v in zip(R,BRUNA)];cupola(t,x,y,17*k,14.5*k,R,500+i,.05-.0014*(y-28)+r.uniform(-.13,.08),(3.8,3.2),.38,forma=1.6)
    q=np.interp(np.arange(128),(98,121),(1,.68))[:,None,None];t.a[...,:3]*=q;spiragli(t,560,1.6,LECCIO,40);erba_piede(t,121,150,565,((84,78,42),(100,88,54),(68,66,32)));B=morbido((t.a[...,3]>0).astype(float),1.);t.a[:44][B[:44]<.42]=0;i=(t.a[...,3]==0)&((B>.5)|(np.maximum.accumulate(t.a[...,3]>0,0)&(np.arange(128)[:,None]>24)));t.a[i]=(20,22,9,255)
F['bosco']=(128,128,bosco_)
@fig(64,64)
def bosco_fine(t):
    """the end of the wood: grey trunks under round crowns"""
    g=Tela('bosco_fine',128,128);m,L,c=rif('5_13',128,128,s=4.);corteccia(g,m,78,(84,74,66),575,16);fronda(g,m,L,BRUNA,570,sotto=88,tufo=(6.8,5.6),forza=.14,frange=.42,grana=1.5,buchi=.10);tinta(g,c,.9,.95,3.);metti(t,g)
# ---- the tree line along the road
def siepone_(t,n,giro,seme,k=1.):
    m,L,g=rif(n,t.w,t.h,giro,3.2);y=np.arange(t.h)[:,None];m2=m.copy()
    if giro:m2[-6:]=True
    fronda(t,m2,L,LECCIO,seme,tufo=(3.7*k,3.1*k),forza=.17,giro=giro,frange=.5,grana=.6*k,buchi=.30);tinta(t,g,1.,1.15,1.8);v=(g@LUMA)[t.a[...,3]>0].mean();t.a[...,:3]*=(np.clip(np.maximum(g@LUMA,4)/v,.45,1.2)**.45)[...,None];isole(t)      # bush by bush, dark and pale as the disc has them
@fig(128,64)
def siepone(t):siepone_(t,'5_11',True,600);erba_piede(t,59,70,605,((74,76,34),(88,86,42),(62,66,28)),h=(3,6))
for _n,_r in(('siepone_sin','5_10'),('siepone_des','5_23')):
    def _s(t,n=_n,q=_r):g=Tela(n,64,64);siepone_(g,q,False,610 if n[-1]=='n' else 620,1.1);metti(t,g)
    F[_n]=(32,32,_s)
# ---- not on the disc: low plants of a dry hillside
@fig(64,64)
def siepe(t):
    """undergrowth at the foot of the wood: box, bramble, a young oak, dry stems; tiles left-right"""
    r=t.r;z=morbido(r.normal(size=(1,64)),0,4)[0];z=z/z.std();yy=np.arange(64)[:,None];i=yy>19+4*z[None];t.a[i]=(16,19,7,255)
    P=[(x,y,3.6*k,3.*k,.12-.006*(y-14)+r.uniform(-.09,.09)) for x,y in punti(r,np.ones((64,64)),0,2,(2.4,2.),True,8,62) for k in(r.uniform(.8,1.25),) if y>15+4*z[int(x)]]
    chioma(t,sorted(P,key=lambda q:q[1]+r.normal()*2),BOSSO,.6,.52,True,700)
    for x,y,a,b,R,l in((15,17,9,9,QUERCIA,-.04),(45,24,10,8,GINESTRA,-.08),(30,38,10,7,LECCIO,-.02),(60,42,9,7,BRUNA,-.10)):cupola(t,x,y,a,b,R,int(705+x),l,(3.1,2.6),.4)
    spiragli(t,730,1.45,BOSSO)
    for _ in range(11):
        x=r.uniform(0,64);h=r.uniform(12,30);s=r.normal()*.3
        for j in np.arange(0,h,.8):t.px(int(x+s*j)%64,int(63-j),np.array((112,98,68))*(.45+.55*j/h))
    erba_piede(t,60,60,735,((96,92,48),(120,108,66),(78,80,36)),h=(4,11))
@fig(64,32)
def ciuffo_a(t):
    """tall summer grass: olive at the foot, straw above, ears"""
    lame(t,124,[(58,62,28),(70,72,34),(50,54,24)],20,.30);lame(t,84,[(96,90,56),(108,100,66),(82,80,44),(74,76,38)],28,.26,semi=(124,112,80));lame(t,60,[(56,62,28),(68,72,34)],14,.4,folte=1.2)
@fig(64,32)
def ciuffo_b(t):
    """wild lavender: a grey-green cushion, thin stems, violet spikes"""
    r=t.r;lame(t,120,[(58,64,42),(70,76,52),(46,52,32),(82,86,62)],15,.42,x0=6,x1=58,folte=.95)
    for _ in range(92):
        b=r.normal()*.42
        if abs(b)>1:continue
        x=32+b*20;h=(23-7*b*b)*r.uniform(.55,1.08);s=b*.42+r.normal()*.06;n=int(r.integers(3,7));c=np.array([(112,92,132),(96,78,118),(130,108,146),(104,92,116)][r.integers(4)])*r.uniform(.85,1.1)
        for j in np.arange(0,h,.7):
            X,Y=int(x+s*j),int(30-j);t.px(X,Y,c*(1.1 if int(j)%2 else .82) if j>h-n else np.array((84,88,58))*(.6+.5*j/h))
            if h-n<j<h-1:t.px(X+1,Y,c*.70)
@fig(64,32)
def cespi(t):
    """a low box bush with a broom growing through it: dark leaves, green shoots, a few last yellow flowers"""
    r=t.r;yy,xx=np.mgrid[:32,:64]+.5;f=lambda x:4+6*np.sin(x*.11+.4)**2+18*np.abs((x-31)/31)**2.6;m=(yy>f(xx))&(np.abs(xx-31.5)<29-2.5*np.clip((yy-25)/6,0,1)+1.2*np.sin(yy*1.1));L=np.clip((18-yy)/9,-1.2,1.2)-.25*np.sin(xx*.35);fronda(t,m,L,BOSSO,750,tufo=(3.,2.4),forza=.12,frange=.52,buchi=.26);m2=m&(xx>30);getti(t,m2,L,GINESTRA,755,120,(5,10),.58)
    for _ in range(26):
        x,y=int(r.integers(30,57)),int(r.integers(4,17))
        if t.a[y,x,3]:t.px(x,y,np.array((170,146,48))*r.uniform(.8,1.1))
    lame(t,26,[(92,88,44),(116,104,62)],8,.35,folte=2.)
@fig(64,32)
def sassi(t):
    """pale limestone, warm grey, cracked, dry grass at the foot"""
    r=t.r;yy,xx=np.mgrid[:32,:64]+.5
    for i,(cx,cy,a,b,k) in enumerate(((21,19,17,14,1.),(46,24,13,9,1.06),(33,28,9,5.5,.86),(58,29,5.5,4,1.),(5,29,5,4,.96))):
        f=r.uniform(0,6.28,3);dx,dy=(xx-cx)/a,(yy-cy)/b;g=np.arctan2(dy,dx);d=np.maximum(np.abs(dx*.9+dy*.35),np.abs(dy*.95-dx*.25))*.55+np.hypot(dx,dy)*.54+.05*np.sin(3*g+f[0])+.03*np.sin(5*g+f[1]);m=d<1
        z=dy+.45*dx+.12*rumore(32,64,760+i,3);v=k*np.where(z<-.28,1.18,np.where(dx-.3*dy>.32,.62,.90))*(1+.05*rumore(32,64,766,.6)+.07*rilievo(rumore(32,64,767,1.3)));c=np.array((140,130,120))*v[...,None]
        q=np.abs(dx*.8+dy*.5-.12+.05*rumore(32,64,770+i,2))<.045;c[q]*=.52;l=(rumore(32,64,775,1.4)>1.2)&(z<.1);c[l]=c[l]*.6+np.array((128,122,84))*.4;t.a[m,:3]=c[m];t.a[m,3]=255
    lame(t,48,[(92,86,44),(126,112,68),(104,96,52)],10,.3,folte=2.)
