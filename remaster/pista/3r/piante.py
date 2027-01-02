"""piante.py: everything that grows, seen from the side: wood, hedges, olives, cypresses, pines, bushes, low plants. Tufts of leaves back to front, each lit from the upper left;
the outline is made of leaves, never of a curve. Alpha only 0 or 255."""
from comune import *
F={}
def fig(w,h):
    def d(f):F[f.__name__]=(w,h,f);return f
    return d
LENTISCO=[(22,28,14),(44,54,24),(70,82,36),(102,112,52),(146,150,80)]
OLIVO=[(20,22,14),(42,46,30),(67,74,50),(97,104,74),(134,140,106)]
CIPRESSO=[(14,22,14),(28,40,22),(44,60,30),(66,82,42),(98,110,62)]
LECCIO=[(20,22,10),(40,42,17),(66,66,28),(98,93,40),(138,128,64)]
PINO=[(18,24,11),(37,46,19),(61,72,29),(90,100,44),(126,132,70)]
SALVIA=[(28,31,20),(52,57,38),(80,86,58),(110,116,82),(146,150,112)]
def rampa(R,v):
    """0-1 -> colour"""
    R=np.array(R,float);v=np.clip(v,0,1)*(len(R)-1);i=np.minimum(v.astype(int),len(R)-2);f=(v-i)[...,None];return R[i]*(1-f)+R[i+1]*f
def chioma(t,ciuffi,R,grana=.75,frange=.34,giro=False,seme=1,allunga=1.):
    """ciuffi = [(x,y,rx,ry,light)] from the back to the front"""
    h,w=t.h,t.w;f=rumore(h,w,seme,grana,grana/allunga)*.6+rumore(h,w,seme+1,1.5)*.4;ril=rilievo(rumore(h,w,seme+2,grana*1.1));yy,xx=np.mgrid[:h,:w]+.5
    for cx,cy,rx,ry,l in ciuffi:
        dx=xx-cx
        if giro:dx=(dx+w/2)%w-w/2
        dx,dy=dx/rx,(yy-cy)/ry;d=np.hypot(dx,dy)+frange*f
        o=(np.hypot(dx-.2,dy-.32)+frange*f<1)&(t.a[...,3]>0);t.a[o,:3]*=.74
        m=d<1;v=l+.40-.24*dx-.36*dy-.16*np.clip(d-.5,0,1)+.13*ril;t.a[m,:3]=rampa(R,v)[m];t.a[m,3]=255
def tronco(t,P,largo,c=(112,94,72),nodi=.0):
    """a trunk through the points P (x,y), wide at the foot; lit on the left, bark in short strokes"""
    P=np.array(P,float);L=np.r_[0,np.cumsum(np.hypot(*np.diff(P,axis=0).T))]
    for q in np.linspace(0,L[-1],int(L[-1]*3)):
        x,y=np.interp(q,L,P[:,0]),np.interp(q,L,P[:,1]);w=np.interp(q/L[-1],(0,.12,1),(largo[0]*1.35,largo[0],largo[1]))*(1+nodi*np.sin(q*.55))
        for i in np.arange(-w/2,w/2,.5):
            k=1.18-.95*(i/w+.5)+(.14 if (int(q*1.3)+int(i*2))%5==0 else -.05);t.px(int(x+i),int(y),np.array(c)*max(k,.32))
def folla(r,n,dentro,rx,ry,luce):
    """n tufts inside a shape (dentro(u in 0-1) -> (x,y,edge))"""
    out=[]
    for _ in range(n):
        x,y,l=dentro(r);k=r.uniform(.75,1.25);out.append((x,y,rx*k,ry*k*r.uniform(.85,1.15),l+r.uniform(-.08,.08)+luce))
    return out
def ellisse(cx,cy,ax,ay):
    def f(r):
        a,q=r.uniform(0,6.28),np.sqrt(r.random());x,y=q*np.cos(a),q*np.sin(a);return cx+ax*x,cy+ay*y,.1-.16*y-.08*x
    return f
@fig(128,128)
def bosco(t):
    """the edge of a Greek wood: round pines and holm oaks, three cypress tops, trunks in a dark foot"""
    r=t.r;yy=np.arange(128)
    for y in range(58,128):t.rect(0,y,128,y+1,np.array((34,36,18))*np.interp(y,(58,96,127),(1.15,.75,.5)))
    for x,top in((9,4),(71,6),(101,10)):chioma(t,[(x+r.normal()*.5,q,2.2+4.2*min(1,(q-top)/34),4,.1-.02*(q%3)) for q in np.arange(top+4,86,2.5)],CIPRESSO,giro=True,seme=300)
    for x in(4,27,46,62,83,97,119):tronco(t,[(x,127),(x+r.uniform(-2,2),100),(x+r.uniform(-3,3),72)],(3.4,2.2),(104,86,62))
    C=[]
    for x,y,a,R in((22,34,17,PINO),(52,28,18,LECCIO),(88,33,16,PINO),(116,32,17,LECCIO),(37,56,17,LECCIO),(70,58,19,PINO),(104,60,18,LECCIO),(3,58,18,PINO)):
        c=folla(r,34,ellisse(x,y,a,15),6.5,5,-.02-(.06 if y>50 else 0));c.sort(key=lambda q:q[1]);C.append((c,R,int(x)))
    for c,R,s in C:chioma(t,c,R,giro=True,seme=310+s%3*7)
    for y in range(40,60):
        for x in range(128):
            if not t.a[y,x,3]:t.px(x,y,(30,34,17))
    c=[(r.uniform(0,128),r.uniform(82,100),7,5,-.2) for _ in range(46)];c.sort(key=lambda q:q[1]);chioma(t,c,LECCIO,giro=True,seme=340)
    c=[(r.uniform(0,128),r.uniform(119,127),6,4,-.12) for _ in range(34)];chioma(t,c,LENTISCO,giro=True,seme=350)
# ---- the hedges: tufts over the seam are the same in all four, so any two join
_r=np.random.default_rng(400);GIUNTO=[(x+_r.uniform(-2,2),y+_r.uniform(-2,2),_r.uniform(8,10),_r.uniform(6,8),.44-.0095*y+_r.uniform(-.1,.1)) for y in(15,23,31,40,49,58) for x in(-10,0,10)]
def siepe_di(t,R,sin=False,des=False,fiori=None):
    r=t.r;fase=r.uniform(0,6.28,2);c=[]
    for x in np.arange(10 if sin else 19,119 if des else 111,6.5):
        cima=13+5*np.sin(x*.12+r.uniform(0,2))+r.uniform(-3,3)
        if sin:cima+=34*max(0,(38-x)/38)**1.5
        if des:cima+=34*max(0,(x-90)/38)**1.5
        for y in np.arange(cima+4,62,8.5):
            rx=min(r.uniform(7.5,10.5),x+r.uniform(0,3)-2,126-x);c.append((x+r.uniform(-2,2),y,rx,r.uniform(6,8),.44-.0095*y+.26*np.sin(x*.19+y*.13+fase[0])*np.sin(y*.17-x*.06+fase[1])+r.uniform(-.09,.09)))
    giu=t.a;f=rumore(64,128,411,1.2)
    for y in range(30,64):
        for x in range(128):
            if (not sin or x>9+(60-y)*.55+2*f[y,x]) and (not des or x<119-(60-y)*.55+2*f[y,x]):t.px(x,y,np.array(R[0])*1.05)
    g=[(x+128*k,y,a,b,l) for x,y,a,b,l in GIUNTO for k in(0,1) if not(sin and k==0 or des and k==1)];c=sorted(c+g,key=lambda q:q[1]);chioma(t,c,R,grana=.8,frange=.3,giro=False,seme=410)
    if fiori:
        for _ in range(11):
            x,y=r.uniform(16,112),r.uniform(14,44)
            for _ in range(5):
                q,p=int(x+r.normal()*2.2),int(y+r.normal()*1.6)
                if 0<=q<128 and 0<=p<64 and t.a[p,q,3]:t.px(q,p,np.array(fiori)*r.uniform(.8,1.1))
@fig(128,64)
def siepe_sin(t):siepe_di(t,LENTISCO,sin=True)
@fig(128,64)
def siepe_a(t):siepe_di(t,LENTISCO)
@fig(128,64)
def siepe_b(t):siepe_di(t,LENTISCO,fiori=(178,104,116))
@fig(128,64)
def siepe_des(t):siepe_di(t,LENTISCO,des=True)
@fig(64,64)
def cespuglio_a(t):
    """lentisk: round, dense, dark at the foot"""
    c=folla(t.r,72,ellisse(32,38,23,23),6.5,5.5,-.02)+[(x,59,7,5,-.12) for x in range(12,54,6)];c.sort(key=lambda q:q[1]);chioma(t,c,LENTISCO,seme=420)
@fig(64,64)
def cespuglio_b(t):
    """wild olive: grey-green shoots that open upwards from a dark middle"""
    r=t.r
    for a in np.linspace(-1.05,1.05,17):tronco(t,[(32+a*5,63),(32+a*14,44),(32+a*24+r.normal(),20+abs(a)*14)],(1.8,1),(86,76,60))
    c=folla(r,78,ellisse(32,33,25,25),5,6,-.02)+[(x,58,6,5,-.2) for x in range(14,52,6)];c.sort(key=lambda q:q[1]);chioma(t,c,SALVIA,seme=430,frange=.42)
def ulivo(t,cx,top,base,ax,storto):
    """an old olive: short twisted trunk that parts in two, silver tufts with the sky between them"""
    r=t.r;h=base-top;bif=base-h*.27
    tronco(t,[(cx,base),(cx+storto*3,base-h*.13),(cx-storto*1.5,bif)],(8,5.5),(126,112,92),.16)
    for s,l in((-1,.62),(1,.55),(.15,.8)):tronco(t,[(cx-storto*1.5,bif),(cx+s*ax*.35,base-h*.42),(cx+s*ax*.6,base-h*l)],(4,1.6),(108,96,78),.1)
    c=[]
    for x,y,a,b in((-.55,.42,.50,.2),(.55,.46,.48,.18),(-.05,.2,.6,.19),(-.4,.62,.4,.11),(.45,.63,.42,.11),(.1,.42,.5,.17)):
        c+=folla(r,24,ellisse(cx+x*ax,top+y*h,a*ax,b*h),5.6,4.8,.02+.12*(.4-y))
    c.sort(key=lambda q:q[1]+r.normal()*4);chioma(t,c,OLIVO,seme=440+int(cx),frange=.44,grana=.7)
@fig(128,128)
def olivi(t):ulivo(t,32,3,127,30,1);ulivo(t,96,12,127,28,-1)
@fig(64,128)
def quercia_a(t):
    """holm oak: full crown, ochre-green, trunk at the lower centre"""
    r=t.r;tronco(t,[(32,127),(31,106),(33,80)],(7,5),(104,86,62),.08);tronco(t,[(33,90),(20,66)],(3,1.5),(92,76,54));tronco(t,[(33,88),(46,62)],(3,1.5),(92,76,54))
    c=[]
    for x,y,a,b in((32,24,17,16),(18,48,13,17),(46,46,13,17),(32,62,20,17),(32,80,19,11)):c+=folla(r,24,ellisse(x,y,a,b),5.8,5,.05-.0016*y)
    c.sort(key=lambda q:q[1]+r.normal()*3);chioma(t,c,LECCIO,seme=460)
@fig(64,128)
def quercia_b(t):
    """Aleppo pine: long leaning trunk, flat clouds of needles, light between them"""
    r=t.r;tronco(t,[(30,127),(33,96),(29,64),(35,30)],(6.5,2.5),(134,98,72),.06)
    for x,y,q in((14,56,78),(50,50,72),(14,34,56),(50,28,48),(18,84,96),(47,78,92)):tronco(t,[(31,q),(x,y)],(2.4,1.2),(108,80,58))
    c=[]
    for x,y,a,b in((34,13,16,8),(16,30,12,7),(49,27,12,7),(32,42,20,8),(13,55,10,6),(51,50,11,7),(33,64,17,7),(18,83,12,5),(48,77,12,5)):
        q=folla(r,20,ellisse(x,y,a,b),5,3.6,.08-.0012*y);c.append(sorted(q,key=lambda z:z[1]))
    for q in c[::-1]:chioma(t,q,PINO,seme=470,allunga=1.6)
def cipresso(t,cx,top,base,ax):
    r=t.r;tronco(t,[(cx,base),(cx,base-16)],(4.5,3.5),(98,80,60));c=[];h=base-10-top
    for _ in range(150):
        q=r.random();w=ax*np.interp(q,(0,.12,.4,.75,.95,1),(.06,.36,.78,1,.86,.6));x=r.uniform(-1,1)*max(0,w-2.5);c.append((cx+x,top+4+q*(h-6),3.6,6.5,.06-.10*x/ax*1.4+r.uniform(-.08,.08)))
    c.sort(key=lambda q:q[1]+r.normal()*5);chioma(t,c,CIPRESSO,seme=480+int(cx),allunga=.45,frange=.36)
@fig(128,128)
def pioppi(t):cipresso(t,32,1,127,17);cipresso(t,96,9,127,18)
# ---- not on the disc: low plants
def lame(t,n,tinte,alto,storto=.35,x0=2,x1=62,semi=None,folte=1.):
    r=t.r;T=np.array(tinte,float);B=sorted([(r.normal(.5,.24*folte) if folte<2 else r.random(),r.random()) for _ in range(n)],key=lambda q:-q[1])
    for b,q in B:
        if not 0<b<1:continue
        x=x0+b*(x1-x0);h=alto*(.45+.55*(1-abs(b-.5)*1.3))*r.uniform(.6,1.1);s=(b-.5)*1.1+r.normal()*storto;c=T[r.integers(len(T))]*r.uniform(.85,1.1)
        for j in np.arange(0,h,.5):
            u=j/h;X,Y=int(x+s*h*.55*u*u),int(t.h-1-j)
            t.px(X,Y,c*(.55+.55*u))
        if semi is not None and r.random()<.5:
            for k in range(3):t.px(X+k%2,Y+k,np.array(semi)*r.uniform(.85,1.1))
@fig(64,32)
def ciuffo_a(t):lame(t,120,[(168,146,92),(146,124,74),(184,164,112),(122,108,62)],30,semi=(190,170,122))
@fig(64,32)
def ciuffo_b(t):
    c=folla(t.r,34,ellisse(32,25,25,7),5,4,-.02);c.sort(key=lambda q:q[1]);chioma(t,c,SALVIA,seme=500);lame(t,34,[(116,116,76),(142,130,88)],27,.3)
    for _ in range(15):
        x,y=int(t.r.uniform(8,56)),int(t.r.uniform(6,20));t.px(x,y,(150,104,146));t.px(x+1,y,(128,84,124));t.px(x,y+1,(112,72,108))
        for j in range(y+2,28):
            if not t.a[j,min(x,63),3]:t.px(x,j,(98,98,64))
@fig(64,32)
def cespi(t):
    c=folla(t.r,60,ellisse(32,21,26,13),4.6,4,0)+[(x,29,5,3.5,-.18) for x in range(8,58,6)];c.sort(key=lambda q:q[1]);chioma(t,c,SALVIA,seme=510,frange=.46)
@fig(64,32)
def sassi(t):
    r=t.r
    for cx,cy,a,b,k in((20,22,14,11,.96),(43,24,13,9,1.04),(31,27,9,6,.9),(56,28,6,4.5,1.),(7,28,6,4,.94)):
        f=r.uniform(0,6.28,3);yy,xx=np.mgrid[:32,:64]+.5;dx,dy=(xx-cx)/a,(yy-cy)/b;g=np.arctan2(dy,dx);d=np.maximum(np.abs(dx*.92+dy*.3),np.abs(dy*.95-dx*.25))*.55+np.hypot(dx,dy)*.55+.05*np.sin(3*g+f[0])+.04*np.sin(5*g+f[1]);m=d<1
        piano=np.where(dy+.35*dx<-.25,1.18,np.where(dx>.25,.66,.9));v=k*piano*(1+.05*rumore(32,64,520,.7)+.06*rilievo(rumore(32,64,521,1.5)));t.a[m,:3]=(np.array((160,154,140))*v[...,None])[m];t.a[m,3]=255
    lame(t,22,[(168,146,92),(128,116,68),(150,130,80)],10,.3,folte=2.)
@fig(64,64)
def siepe(t):
    """undergrowth at the foot of the wood: lentisk and broom, dry stalks; tiles left-right"""
    r=t.r
    for y in range(44,64):t.rect(0,y,64,y+1,(30,34,16))
    c=[(r.uniform(0,64),r.uniform(17,58),7,6,.06-.004*q) for q in range(52)];c=[(x,y+5*np.sin(x/64*6.28*2),a,b,.14-.006*y+l) for x,y,a,b,l in c];c.sort(key=lambda q:q[1]);chioma(t,c,LENTISCO,seme=530,giro=True)
    for _ in range(13):
        x=r.uniform(0,64);h=r.uniform(18,40);s=r.normal()*.2;c=np.array([(140,126,78),(104,110,54),(122,112,64)][r.integers(3)])
        for j in np.arange(0,h,.6):t.px(int(x+s*j)%64,int(63-j),c*(.55+.5*j/h))
        for k in range(4):t.px(int(x+s*h+r.normal())%64,int(63-h+k),(156,136,66))
def fai(n):
    w,h,f=F[n];t=Tela(n,w,h);f(t);return t.a
