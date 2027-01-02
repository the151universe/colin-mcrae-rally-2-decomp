"""cose.py: all that stands beside the road in Kenya and is no plant: wire fences, the tape, the drums, the two huts, the rusty pick-up, the cream estate car, the antelopes, the zebras,
the great stump and the skin of the boulders. Each part lies where the disc's triangles look for it."""
from comune import *
F={}
def fig(w,h):
    def d(f):F[f.__name__]=(w,h,f);return f
    return d
SCURE={n:(1.,.5,.4) for n in('filo','filo_b','filo_sin')}
SECCHE={'nastro'}
def disco(n):return np.array(Image.open(Q+n+'.png').convert('RGBA')).astype(float)
def sagoma(t,n):
    """the outline of the disc's picture: its holes, nothing else"""
    a=disco(n)[...,3];m=np.array(Image.fromarray(a.astype(np.uint8)).resize((t.w,t.h),0))>127;return m
def lume(t,n,s):
    """the disc's broad light over the picture, middle 1"""
    b=disco(n);m=b[...,3]>127;l=(b[...,:3]@LUMA)*m;l=liscio(l,s)/np.maximum(liscio(m.astype(float),s),.05);l=np.array(Image.fromarray(l.astype(np.float32)).resize((t.w,t.h),Image.BICUBIC),float);return l/l[sagoma(t,n)].mean()
def tinte(t,n,s):
    b=disco(n);m=b[...,3]>127;o=np.dstack([liscio(b[...,i]*m,s) for i in range(3)])/np.maximum(liscio(m.astype(float),s),.05)[...,None];return np.dstack([np.array(Image.fromarray(o[...,i].astype(np.float32)).resize((t.w,t.h),Image.BICUBIC),float) for i in range(3)])
def zona(t,x0,y0,x1,y1,c,giu=1.,seme=0,grana=.04,macchie=.05):
    """a sheet of colour, lighter or darker towards the bottom (giu), with its own grain"""
    x0,x1,y0,y1=max(0,x0),min(t.w,x1),max(0,y0),min(t.h,y1);z=1+grana*rumore(t.h,t.w,seme+1,.6)+macchie*rumore(t.h,t.w,seme+2,3,5);k=np.linspace(1,giu,max(1,y1-y0))[:,None]*z[y0:y1,x0:x1];t.a[y0:y1,x0:x1,:3]=np.array(c,float)*k[...,None];t.a[y0:y1,x0:x1,3]=255
def sopra(t,m,c,forza=1.):
    """the colour c laid where m (0-1) says"""
    m=(np.clip(m,0,1)*forza)[...,None];t.a[...,:3]=t.a[...,:3]*(1-m)+np.array(c,float)*m
def riquadro(t,x0,y0,x1,y1):m=np.zeros((t.h,t.w));m[max(0,y0):y1,max(0,x0):x1]=1;return m
def scaglie(t,seme,soglia,dove,ruggine=(104,60,38),orlo=(196,190,176),s=1.,sx=1.3):
    """paint fallen off in flakes: rust inside, a pale lip at the upper left, wrapping"""
    z=rumore(t.h,t.w,seme,s,sx)+.45*rumore(t.h,t.w,seme+1,.6);m=z>soglia-dove;t.a[m,:3]=np.array(ruggine,float)*(1+.18*rumore(t.h,t.w,seme+2,.7))[m][:,None]
    l=(~m)&np.roll(np.roll(m,-1,0),-1,1)&(rumore(t.h,t.w,seme+3,.8)>-.3)&(t.a[...,3]>0);t.a[l,:3]=t.a[l,:3]*.45+np.array(orlo)*.55;return m
# ---- fences and tape
PALO=(70,54,32)
def palino(t,x,y0,y1,seme):
    r=np.random.default_rng(seme)
    for y in range(y0,y1):t.px(x,y,np.array(PALO)*(1.55-.75*(y/64))*r.uniform(.85,1.15)*(.66 if (y+seme)%9==0 else 1))
def filo_(t,P,seme):
    """a slack wire: bright and dull by turns, so it shows against ground and sky; a barb now and then"""
    r=np.random.default_rng(seme);X,Y=np.array(P,float).T
    for x in range(64):
        y=int(round(np.interp(x,X,Y)));q=(x+seme)%7;t.px(x,y,np.array((158,164,146) if q<2 else (112,114,92) if q<5 else (84,82,62))*r.uniform(.9,1.1))
        if q==1:t.px(x,y-1,(120,120,98))
def saetta(t,x0,y0,x1,seme):
    for y in range(y0,64):x=int(round(np.interp(y,(y0,63),(x0,x1))));t.px(x,y,np.array(PALO)*(1.45 if y%6 else .8))
@fig(64,64)
def filo_sin(t):
    for i,(x,y) in enumerate(((0,1),(25,0),(45,1),(63,1))):palino(t,x,y,64,550+i)
    saetta(t,1,9,14,1);filo_(t,((0,17),(6,20),(20,19),(46,21),(63,19)),555);filo_(t,((0,36),(12,37),(20,41),(45,40),(63,37)),556);filo_(t,((0,44),(10,50),(25,52),(40,53),(50,52),(63,50)),557)
@fig(64,64)
def filo(t):
    for i,(x,y) in enumerate(((4,1),(26,1),(46,1))):palino(t,x,y,64,560+i)
    filo_(t,((0,19),(20,19),(40,20),(63,19)),565);filo_(t,((0,37),(8,37),(24,41),(46,40),(63,37)),566);filo_(t,((0,50),(14,50),(26,52),(40,53),(50,53),(63,50)),567)
@fig(64,64)
def filo_b(t):
    for i,(x,y) in enumerate(((3,1),(23,1),(48,1))):palino(t,x,y,64,570+i)
    saetta(t,24,8,38,4);filo_(t,((0,19),(12,19),(21,16),(30,22),(46,20),(63,19)),575);filo_(t,((0,37),(8,36),(22,30),(30,31),(48,33),(56,34),(63,37)),576);filo_(t,((0,50),(14,51),(20,46),(27,40),(33,41),(37,46),(48,48),(63,50)),577)
@fig(64,64)
def nastro(t):
    """red and white tape, a little slack, twisted near the ends; the grey post at the right"""
    y0=lambda x:2.+2.2*np.sin(np.pi*np.clip(x/63,0,1))
    for x in range(63):
        y=int(round(y0(x)));l=(4,5,5,5,5,4,5,5)[x//8];c=np.array((226,44,44) if (x//5)%2==0 else (238,236,230),float);g=.72 if x in(6,7,8,55,56) else 1.
        for j in range(l):t.px(x,y+j,c*g*(1.08 if j==0 else .80 if j==l-1 else 1.-.03*j)*(1+.02*np.sin(x*.9)))
    for y in range(64):t.px(63,y,np.array((206,202,206) if y<58 else (150,96,80))*(.74 if y%16==9 else 1-.12*(y/64)))
# ---- the drums: two ribs, a rusty foot; the picture runs all round
def fusto(t,c,ruggine,orlo,soglia,seme):
    y,x=np.mgrid[:64,:64];zona(t,0,0,64,64,c,.94,seme,.03,.04);t.a[...,:3]*=(1+.055*np.sin(x*2*np.pi/64+.7)+.05*rumore(64,64,seme+3,6,1.4))[...,None]
    for y0 in(0,21,40):
        for j,k in enumerate((1.34,1.12,.52)):t.a[y0+j,:,:3]*=k
    d=.60*np.clip((y-42)/12,0,1)+.42*np.clip(rumore(64,64,seme+5,5.5),-1.2,1.6)+.45*np.isin(y,(1,2,22,23,41,42));scaglie(t,seme+10,soglia,d,ruggine,orlo)
    r=np.random.default_rng(seme+20)
    for _ in range(15):                                                               # rust running down from the ribs
        X,Y=int(r.integers(0,64)),int(r.choice((3,24,43)));n=int(r.integers(3,11));q=np.linspace(.6,.1,n)[:,None];t.a[Y:Y+n,X,:3]=t.a[Y:Y+n,X,:3]*(1-q)+np.array(ruggine)*q
    z=57.5+1.6*rumore(64,64,seme+6,2.2)[30][None]+.7*rumore(64,64,seme+7,.7);m=y>z;t.a[m,:3]=np.array((92,64,54),float)*(1+.16*rumore(64,64,seme+8,.7)-.10*(y-60)/4)[m][:,None];t.a[63,:,:3]*=.6
@fig(64,64)
def bidone(t):fusto(t,(13,15,18),(66,52,40),(84,96,98),1.75,700)
@fig(64,64)
def bidone_blu(t):fusto(t,(62,184,226),(102,66,54),(190,212,216),1.60,730)
@fig(32,32)
def bidone_cima(t):
    """the lid: raised rim, a pressed ring, two bungs, dust and rust"""
    y,x=np.mgrid[:32,:32]+.5;dx,dy=x-16,y-16;d=np.hypot(dx,dy);t.rect(0,0,32,32,(126,92,97));l=-(dx+dy)/np.maximum(d,1)/1.41;k=1+.05*rumore(32,32,760,.6)+.07*rumore(32,32,761,2.5)
    a=np.array((128,94,98))*k[...,None];a[(d>13)&(d<15.8)]*=(1+.30*l)[(d>13)&(d<15.8)][:,None];a[(d>11.8)&(d<=13)]*=(1-.30*l)[(d>11.8)&(d<=13)][:,None]*.86;q=(d>7)&(d<8.2);a[q]*=(1+.16*l)[q][:,None]
    m=d<15.8;t.a[m,:3]=a[m];z=rumore(32,32,763,1.1)+.5*rumore(32,32,764,.5);q=(z>1.35)&m;t.a[q,:3]=t.a[q,:3]*.45+np.array((116,58,44))*.55
    for X,Y,R in((22,11,1.9),(10,21,1.2)):e=np.hypot(x-X,y-Y);l_=np.clip(1-(e-R)/1.3,0,1)[...,None];t.a[...,:3]*=1-.30*l_;t.a[e<R,:3]=(136,104,106)
# ---- the huts
@fig(64,64)
def capanna_tetto(t):
    """thatch: straw combed downwards in three layers, silvered by the sun; its ragged fringe over the dark"""
    y,x=np.mgrid[:64,:64];w=np.rint(2*rumore(64,64,800,7)).astype(int);f=rumore(64,64,801,3.2,.55)[y,(x+w)%64];g=rumore(64,64,802,1.6,.5)[y,(x+w)%64];p=1.6*rumore(64,64,803,1,1.2)[7]+1.2*rumore(64,64,804,1,4)[9];v=.92+.09*f+.07*g+.05*rumore(64,64,805,6)+.0022*y
    c=np.array((144,117,100),float)+rumore(64,64,806,4,2.)[...,None]*np.array((3,0,-3.));c=c+np.clip(rumore(64,64,807,4.5,1.)-1.1+.3*rumore(64,64,809,.8),0,1)[...,None]*np.array((-24,-32,-36.));a=c*v[...,None]
    for y0 in(18,37):e=y-(y0+p[None]);a*=(1-.30*np.clip(1-np.abs(e-1)/2.2,0,1)*(e>-.5)+.10*np.clip(1-np.abs(e+1.6)/1.6,0,1))[...,None]
    fr=57+1.3*p+2.2*np.abs(rumore(64,64,808,1,.6)[3])-1.2;b=y>fr[None];a=np.where(b[...,None],np.array((13,8,6.)),a);o=(~b)&(y>fr[None]-1.6);a[o]*=.72;t.a[...,:3]=a;t.a[...,3]=255
def canne(t,seme,palo,legature,scuro_alto):
    """a wall of sticks set upright, bound by withies; a peeled post; the dark of the hut between them"""
    h,w=t.h,t.w;r=np.random.default_rng(seme);t.rect(0,0,w,h,(24,12,7));T=np.array([(142,108,56),(120,86,42),(160,126,72),(104,70,34),(132,96,44),(92,58,28),(112,62,34),(148,122,82)],float);x=0
    while x<w:
        l=int(r.choice((1,1,2,2,2,3),p=(.2,.2,.18,.18,.18,.06)));y=0
        while y<h:
            n=int(r.integers(9,34));c=T[r.integers(len(T))]*r.uniform(.85,1.12);s=int(r.integers(0,2)) if l<3 else 0
            for Y in range(y,min(h,y+n)):
                for i in range(l):
                    k=(1.14,.82,.60)[i] if l>1 else .96;t.px((x+i+s*((Y//9)%2))%w,Y,c*k*(1+.07*r.normal()))
            y+=n+int(r.integers(0,4))
        x+=l+int(r.random()<.62)
    for y0,x0,x1,seg in legature:                                                     # withies: over one stick, under the next
        for X in range(x0,x1):
            Y=int(round(y0+seg*np.sin((X-x0)*.09+y0)));q=(X//2)%5
            if q==4:t.px(X,Y+1,(44,26,14));continue
            for j,k in enumerate((1.18,.86)):t.px(X,Y+j,np.array((168,140,92))*k*(1+.06*r.normal()))
            t.px(X,Y+2,(40,24,13))
    x0,x1=palo;z=rumore(h,w,seme+3,4,.6)
    for Y in range(h):
        s=int(round(.8*np.sin(Y*.11+seme)));t.px(x0+s-1,Y,(40,24,14));t.px(x1+s,Y,(34,20,12))
        for i in range(x0,x1):u=(i-x0)/max(1,x1-x0-1);t.px(i+s,Y,np.array((172,146,102))*(1.12-.42*u)*(1+.10*z[Y,i]))
    for Y in range(9):
        for X in range(w):
            if x0-1<=X<=x1 and Y>2:continue
            t.a[Y,X,:3]*=np.clip((Y+scuro_alto[X//16]+1.5*np.sin(X*1.3))/8,.12,1)
@fig(64,57)
def capanna_a(t):canne(t,820,(28,33),((16,0,24,.8),(19,24,64,.6),(27,0,20,1.),(30,16,48,.8),(40,0,34,.7),(42,34,64,.6)),(2,-1,2,3))
@fig(64,58)
def capanna_b(t):canne(t,840,(29,35),((13,36,64,.7),(20,0,29,.6),(24,36,64,1.),(35,36,64,.7),(42,0,29,.7)),(-1,-3,-2,1))
# ---- wheels, rust, mud
def ruota(t,cx,cy,R,cerchio,gomma=(24,18,14),mozzo=(96,74,52),razze=0):
    y,x=np.mgrid[:t.h,:t.w]+.5;dx,dy=x-cx,y-cy;d=np.hypot(dx,dy);g=np.arctan2(dy,dx);l=-(dx+dy)/np.maximum(d,1)/1.41;m=d<R;t.a[m,3]=255;t.a[m,:3]=(np.array(gomma)*(1+.35*l+.25*(d>R-1.6))[...,None])[m]
    m=d<R*cerchio;t.a[m,:3]=(np.array(mozzo)*(.85+.30*l+.10*np.cos(g*max(razze,1)*1.))[...,None])[m];e=(d<R*cerchio)&(d>R*cerchio-1.3);t.a[e,:3]=(np.array(mozzo)*(1.15-.35*l)[...,None])[e]
    if razze:q=(np.cos(g*razze)>.55)&(d<R*cerchio-1.5)&(d>R*.18);t.a[q,:3]=np.array(gomma)*.6
    m=d<R*.17;t.a[m,:3]=np.array(mozzo)*1.35
def linea(t,P,c,w=1):
    for p,q in zip(P,P[1:]):t.line(*p,*q,c,w)
RUG=(134,92,66);RUG_C=(190,156,138);RUG_S=(92,52,28);NERO=(24,8,5)
def arrugginito(t,seme,x0,y0,x1,y1,forza=1.):
    """old paint gone chalky, rust eating it from below"""
    m=riquadro(t,x0,y0,x1,y1);y=np.arange(t.h)[:,None];q=(y-y0)/max(1,y1-y0);z=.6*rumore(t.h,t.w,seme,1.6,2.8)+.5*rumore(t.h,t.w,seme+1,.8);sopra(t,m*np.clip((z+1.6*q-1.0)*.8,0,.85)*forza,RUG_S);sopra(t,m*np.clip((-z-1.6*q-.1)*.6,0,.6)*forza,RUG_C);sopra(t,m*(rumore(t.h,t.w,seme+2,.55)>1.9),(66,34,18),.7)
@fig(32,32)
def camioncino_a(t):
    """the pick-up seen from the front: tall lamps, black grille with bars, a bent bumper"""
    zona(t,0,0,32,32,(84,56,36),.8,900);zona(t,0,0,32,2,(176,150,124),.9,901);t.rect(0,2,32,3,(60,36,20));t.rect(8,3,24,18,(30,18,8))
    for y in(5,8,11,14):t.rect(10,y,22,y+1,(108,66,42));t.rect(10,y+1,22,y+2,(62,34,18))
    t.rect(14,9,18,13,(150,118,88));t.rect(14,12,18,13,(84,54,34))
    for x in(2,24):
        t.rect(x-1,6,x+7,20,(46,30,16));[t.rect(x+i,7+(i in(0,5)),x+i+1,19-(i in(0,5)),np.array((206,196,174))*k) for i,k in enumerate((.72,1.02,1.08,.94,.76,.55))];t.rect(x+1,9,x+3,12,(232,226,212));t.a[15:19,x:x+6,:3]*=.8
    t.rect(0,20,32,21,(40,20,10));t.rect(1,21,31,23,(150,112,84));t.rect(8,21,24,22,(196,170,146));t.rect(1,23,31,24,(84,50,30));zona(t,0,24,32,32,(74,34,15),.75,903);t.rect(9,26,23,30,(28,17,6));arrugginito(t,905,0,20,32,32,.6)
@fig(64,64)
def camioncino_b(t):
    """its tail: the cab's back panel, the red line, the bed with its dents, the rear wheel under the arch"""
    t.rect(0,0,64,64,NERO);t.rect(0,0,64,2,(70,40,22));zona(t,0,1,64,18,(104,70,44),1.,910);t.rect(1,2,63,17,(60,34,18));zona(t,2,3,62,16,(134,100,70),.72,911);t.rect(3,3,60,4,(176,142,110));t.rect(3,14,40,15,(64,38,22))
    t.rect(0,18,64,19,(152,52,34));t.rect(0,19,64,20,(74,26,16));zona(t,0,20,64,46,(146,106,80),.74,912);t.rect(0,20,64,22,(206,176,164));t.rect(0,22,64,23,(172,134,110));arrugginito(t,914,0,23,64,46)
    t.rect(31,24,63,25,(96,60,40));t.rect(47,30,57,38,(92,58,36));t.rect(48,31,57,38,(146,104,74));t.rect(48,36,57,37,(104,66,42));t.rect(0,34,16,35,(108,70,44));y,x=np.mgrid[:64,:64]+.5
    m=(np.hypot(x-29.5,y-52)<16.4)&(y<54);t.a[m,:3]=(34,14,8);m=(np.hypot(x-29.5,y-52)<17.6)&(np.hypot(x-29.5,y-52)>=16.4)&(y<46);t.a[m,:3]=(188,150,122);z=46+.8*np.sin(x[0]*.5);b=(y>z[None])&(np.hypot(x-29.5,y-52)>=16.4);t.a[b,:3]=NERO;ruota(t,29.5,52,13.2,.55,(32,24,12),(88,66,36),5)
@fig(64,64)
def camioncino_c(t):
    """its nose: the chalky bonnet, the cab door with the open window, the front wheel, the sill box"""
    t.rect(0,0,64,64,NERO);zona(t,0,0,30,22,(196,152,130),.98,920);sopra(t,riquadro(t,12,0,29,17)*np.clip(.6+.4*rumore(64,64,921,2),0,1),(220,184,184),.7);t.rect(0,20,30,22,(58,28,14));t.poly([(28,20),(29,0),(36,0),(31,12)],(30,14,8))
    t.poly([(30,20),(36,1),(59,0),(63,14),(63,24),(30,24)],(202,160,146));t.poly([(32,20),(38,3),(49,2),(50,20)],(96,60,34));t.poly([(52,20),(52,2),(57,2),(61,20)],(74,42,24));t.poly([(35,14),(39,4),(47,4),(43,12)],(150,112,82));t.poly([(38,19),(44,13),(48,14),(47,19)],(66,38,20));t.line(50,2,51,20,(210,176,170))
    zona(t,0,22,64,45,(172,122,92),.66,923);t.rect(0,22,64,23,(214,176,160));t.rect(28,20,44,22,(212,176,160));arrugginito(t,925,0,24,64,45);t.rect(26,23,27,45,(82,44,24));t.rect(61,16,62,45,(78,42,22));t.rect(52,27,58,28,(214,180,160));t.rect(52,28,58,29,(70,36,20));t.rect(27,37,61,38,(108,64,38))
    y,x=np.mgrid[:64,:64]+.5;d=np.hypot(x-14,y-49);m=(d<16.6)&(y<52);t.a[m,:3]=(30,12,7);m=(d<17.8)&(d>=16.6)&(y<45);t.a[m,:3]=(196,148,118);ruota(t,14.5,51,12.6,.55,(34,22,12),(92,62,38),5)
    zona(t,29,50,63,64,(108,60,30),.84,927);t.rect(29,50,63,51,(172,122,86));t.rect(28,50,29,64,(150,104,74));t.rect(62,50,63,64,(150,104,74));arrugginito(t,929,30,51,62,64,.5)
CREMA=(236,214,156);OCRA=(206,148,48);FANGO=(124,46,8);VETRO=(30,40,42)
def fango(t,seme,y0,y1,x0,x1,m=None,fino=1.):
    """red mud thrown up from below: solid at the foot, drops above"""
    y=np.arange(t.h)[:,None];q=(y-y0)/max(1,y1-y0);z=.30*rumore(t.h,t.w,seme,1.6,2.4)+.22*rumore(t.h,t.w,seme+1,.6);w=riquadro(t,x0,y0-6,x1,t.h)*(t.a[...,3]>0)*(1 if m is None else m);sopra(t,w*np.clip((q+z-.25)*2.4,0,1),OCRA,.85*fino);sopra(t,w*np.clip((q+z-.75)*3,0,1),(164,78,14),fino);sopra(t,w*np.clip((q+z-1.02)*3,0,1),FANGO,fino)
def cifre(t,x,y,s,c):
    M={'K':'101101110101101','A':'010101111101101','1':'010110010010111','5':'111100110001110','7':'111001010010010',' ':'0'*15}
    for ch in s:
        for i,b in enumerate(M[ch]):
            if b=='1':t.px(x+i%3,y+i//3,c)
        x+=4 if ch!=' ' else 2
@fig(64,64)
def auto_a(t):
    """the estate car from the front: windscreen, cream bonnet, lamps, black grille, plate, muddy bumper"""
    zona(t,0,0,64,64,CREMA,1.,940,.012,.015);t.rect(0,0,64,2,(252,248,232));t.rect(1,2,63,21,(20,26,28));zona(t,2,3,62,20,VETRO,.72,941,.02,.03)
    t.poly([(2,13),(2,17),(34,10),(62,6),(62,3),(46,4)],(46,70,84));t.poly([(2,3),(30,3),(2,8)],(58,64,58));t.line(8,20,28,16,(12,14,14));t.line(36,20,56,16,(12,14,14));t.rect(1,21,63,22,(166,106,46))
    zona(t,1,22,63,41,(246,234,186),.97,943,.012,.02);t.rect(1,22,63,24,(238,212,158));t.rect(12,24,13,40,(224,200,146));t.rect(51,24,52,40,(224,200,146));t.rect(13,24,14,40,(254,246,212));t.rect(1,40,63,41,(206,172,112));t.rect(0,41,64,43,(34,26,30))
    t.rect(0,43,64,54,(44,48,62));t.rect(13,42,52,53,(18,12,18))
    for y in(44,46):t.rect(14,y,51,y+1,(52,50,60))
    for x in(1,52):
        t.rect(x-1,43,x+12,53,(26,26,34));t.rect(x,44,x+11,52,(92,112,162));t.rect(x+1,44,x+10,46,(196,210,232));t.rect(x+3,46,x+5,51,(232,240,250));t.rect(x+7,47,x+10,51,(62,78,122))
    t.rect(11,45,13,51,(206,120,36));t.rect(51,45,53,51,(206,120,36));t.rect(20,47,45,53,(226,224,206));cifre(t,22,48,'KAA 7',(24,24,30));t.rect(20,52,45,53,(120,116,104))
    t.rect(0,54,64,55,(226,190,120));zona(t,0,55,64,64,(168,78,8),.95,946);sopra(t,riquadro(t,0,57,64,64)*(rumore(64,64,947,.9,2.4)+(np.arange(64)[:,None]-60)*.7>0),FANGO)
@fig(64,58)
def auto_b(t):
    """from behind: roof lip, dark rear window, tailgate with its plate, muddy corners, the shade under the car"""
    zona(t,0,0,64,58,(222,168,78),1.,950,.012,.03);t.rect(0,0,64,1,(196,150,84));t.rect(0,1,64,2,(56,48,40));t.rect(0,2,64,4,(22,12,14));t.rect(4,4,60,24,(24,26,30));zona(t,5,5,59,23,(34,38,52),.62,951,.02,.03);t.poly([(5,9),(5,13),(59,20),(59,15),(30,10)],(48,46,86));t.poly([(5,5),(34,5),(5,7)],(58,66,60))
    for x in(0,60):t.rect(x,4,x+4,26,(240,210,150));t.rect(x+(3 if x==0 else 0),4,x+(4 if x==0 else 1),26,(150,84,24))
    for x in(0,60):t.rect(x,26,x+4,36,(186,42,22));t.rect(x,30,x+4,33,(232,150,60));t.rect(x+1,27,x+2,29,(240,140,110))
    t.rect(4,24,60,25,(250,232,184));zona(t,5,25,59,50,OCRA,.98,953,.015,.03);t.rect(5,25,59,28,(238,206,136));t.rect(4,25,5,47,(48,40,28));t.rect(59,25,60,47,(48,40,28));t.rect(28,30,36,32,(110,70,24));t.rect(28,30,36,31,(250,222,160))
    fango(t,955,37,54,0,64);t.rect(19,39,44,49,(150,82,18));t.rect(20,40,43,48,(224,178,66));cifre(t,22,41,'KAA 7',(38,24,14));t.rect(20,47,43,48,(150,96,30));t.rect(0,50,64,52,(98,30,4));t.rect(0,52,64,58,(26,20,20))
    z=rumore(58,64,957,.7,1.6);y=np.arange(58)[:,None];m=(z>.9)&(y>52);t.a[m,:3]=(66,70,62);t.rect(6,53,12,55,(120,82,60))
@fig(128,64)
def auto_c(t):
    """from the side. The two dark squares in the top corners are the tread of the tyres"""
    for x0,x1 in((0,12),(109,128)):
        for y in range(0,11):
            for x in range(x0,x1):t.px(x,y,(20,14,12) if (x+y//2)%3 or y%4==3 else (112,66,38))
    t.poly([(0,40),(0,28),(3,25),(12,12),(16,11),(74,11),(78,14),(88,27),(122,30),(127,33),(127,45),(122,47),(105,47),(76,51),(44,51),(20,47),(2,45)],CREMA)
    y,x=np.mgrid[:64,:128];m=t.a[...,3]>0;m[:11]=False;k=1.04-.010*np.clip(y-28,0,30);t.a[m,:3]*=(k*(1+.012*rumore(64,128,960,.7)))[m][:,None]
    t.poly([(4,26),(14,14),(45,13),(46,27),(4,27)],(30,34,40));t.poly([(53,27),(50,13),(73,13),(84,27)],(30,34,40));t.poly([(8,24),(14,17),(44,18),(45,22)],(48,48,90));t.poly([(53,17),(74,17),(79,22),(54,21)],(48,48,90));t.line(28,14,28,26,(22,24,26));t.line(74,13,77,27,(20,20,22),1)
    t.line(15,11,74,11,(66,50,32));t.line(2,28,122,31,(252,238,196));t.line(4,33,124,35,(196,140,62));t.line(4,34,124,36,(248,226,170));t.line(48,29,48,48,(150,100,44));t.line(77,29,75,48,(150,100,44));t.rect(52,31,57,32,(70,50,30));t.rect(23,31,28,32,(70,50,30));t.rect(124,33,128,37,(214,226,234));t.rect(0,30,2,36,(180,44,24))
    fango(t,962,29,46,0,128,(y>30)*1.);t.line(44,51,76,51,(70,26,6))
    for cx in(32.5,109.5):d=np.hypot(x+.5-cx,y+.5-52);q=(d<13)&(y<54)&(y>38)&m;t.a[q,:3]=(26,14,10);ruota(t,cx,52.6,10.5,.62,(22,18,18),(128,92,62),6)
# ---- animals
def pelo(t,n,c,seme,s=1.6,forza=.8):
    m=sagoma(t,n);l=lume(t,n,s);t.a[...,:3]=np.array(c,float)*(np.clip(l,.4,1.8)**forza*(1+.05*rumore(t.h,t.w,seme,.6)))[...,None];t.a[...,3]=np.where(m,255,0);return m
def orlo(t,m,luce=1.2,ombra=.66):
    """the light catches the back, the belly side is in the shade"""
    su=m&~np.roll(m,1,0);giu=m&~np.roll(m,-1,0);de=m&~np.roll(m,-1,1);t.a[giu|de,:3]*=ombra;t.a[su,:3]*=luce
def gazzella(t,n,seme,dorso,fianco,pancia,x0,x1,ys,yf,yp):
    """three coats one over the other: the red back, the fawn flank, the white belly"""
    m=pelo(t,n,dorso,seme,1.2,.45);y,x=np.mgrid[:32,:32];w=.5*rumore(32,32,seme+2,1.2)
    q=(x>=x0)&(x<=x1);f=q&(y>=yf+w);p=q&(y>=yp+w)&(y<=yp+3);l=np.clip(lume(t,n,1.2),.6,1.5)[...,None]**.3
    g=np.array(fianco)*l;t.a[f,:3]=g[f];t.a[p,:3]=np.array(pancia);orlo(t,m,1.18,.76);return m,y,x
@fig(32,32)
def gazzella_a(t):
    m,y,x=gazzella(t,'4_41',970,(186,112,22),(206,152,66),(238,222,168),7,26,8,12,14.5);g=m&(y>18);t.a[g,:3]=(np.array((206,150,72))*(1.08-.022*(y-18))[...,None])[g];g=m&(y>27);t.a[g,:3]=(92,60,34);c=m&(x<8)&(y>5)&(y<15);t.a[c&(x>5),:3]=(214,172,92);t.px(3,5,(32,20,12));t.px(0,6,(52,34,24));t.px(1,6,(84,54,34))
    for X in range(10,24):t.px(X,13,(112,62,20)) if m[13,X] else None
    t.px(26,11,(244,232,196));t.px(26,12,(244,232,196));t.px(25,14,(70,42,20))
@fig(32,32)
def gazzella_b(t):
    m,y,x=gazzella(t,'4_42',975,(166,90,24),(192,124,50),(230,206,150),13,29,10,14,17.5);h=m&(y<9);t.a[h,:3]=(np.array((92,62,36))*(1+.45*((x+y)%3==0))[...,None])[h];g=m&(y>20);t.a[g,:3]=(np.array((184,122,58))*(1.08-.025*(y-20))[...,None])[g];g=m&(y>28);t.a[g,:3]=(84,56,34);t.px(5,10,(30,18,10));t.px(4,14,(48,32,22));t.px(5,14,(64,42,28));t.px(29,14,(242,226,184));t.px(29,15,(242,226,184))
@fig(64,64)
def zebre(t):
    """two zebras: the left one comes towards us, the right one shows its flank. Each part of the body has its own stripes: neck across, flank upright, haunch slanting, legs in rings"""
    m=sagoma(t,'4_44');y,x=np.mgrid[:64,:64]+.5;L=np.clip(lume(t,'4_44',2.6),.55,1.5)**.8;w=.35*rumore(64,64,980,2.);S=lambda f,p:np.sin(2*np.pi*f/p+w)
    s=np.zeros((64,64));sx=x<27
    # left: chest and neck in shallow V, flank behind (x>14), legs
    s=np.where(sx,S(y+.35*abs(x-8.5),3.1),s);s=np.where(sx&(x>14)&(y>13)&(y<37),S(x*.95-y*.25,2.9),s);s=np.where(sx&(y>=39),S(y+.2*x,2.9),s)
    # right: head x27-39, neck, body, haunch, legs
    s=np.where(~sx,S(x+.10*(y-24),3.0),s);s=np.where(~sx&(x<43)&(y>9)&(x-29<(y-2)*1.25),S(.72*x+.62*y,3.0),s);s=np.where(~sx&(x>54)&(y<38),S(.55*x+.80*y,3.1),s);s=np.where(~sx&(y>=36),S(y-.15*x,2.8),s)
    faccia=(sx&(y<17))|(~sx&(x<37)&(y<20)&(x-28<(20-y)*.9));pancia=(sx&(x<13)&(y>24)&(y<39));v=np.clip((s+np.where(faccia,.62,np.where(pancia,.55,.0))+.30*rumore(64,64,981,.8))*1.35+.52,0,1)[...,None];a=(np.array((200,198,186.))*v+np.array((58,38,32.))*(1-v))*L[...,None]
    dentro=liscio(m.astype(float),1.);a*=np.clip(.45+.75*dentro,.6,1.1)[...,None]
    for cx,cy,rx,ry in((8.5,20,2.8,3.4),(32.,24,2.4,3.2)):q=np.hypot((x-cx)/rx,(y-cy)/ry)<1;a[q]=np.array((30,18,18))                                             # muzzles
    a[(y>61)&m]=(30,14,12);q=(y<7)&m&(((x>2)&(x<5))|((x>10)&(x<13))|((x>30)&(x<33))|((x>35)&(x<38)));a[q]=(52,32,28)
    for X,Y in((5,12),(12,12),(30,12)):a[Y,X]=(12,8,8);a[Y,X+1]=(26,16,14)
    t.a[...,:3]=a;t.a[...,3]=np.where(m,255,0);orlo(t,m,1.06,.72);t.a[...,:3]=np.clip(t.a[...,:3],6,232)
# ---- rock and stump: the disc gives the broad light and hue, the skin is ours
def pelle(t,n,seme,s,grana,fessure,n_blocchi,ang,lungo,forza=.9):
    h,w=t.h,t.w;C=tinte(t,n,s);r=np.random.default_rng(seme);i,d,dx,dy=blocchi(h,w,r,n_blocchi,ang,lungo);y,x=np.mgrid[:h,:w];q=np.rint(1.2*rumore(h,w,seme+4,2.5)+.6*rumore(h,w,seme+5,.8)).astype(int);Y,X=(y+q)%h,(x+np.roll(q,w//2,0))%w;i,d,dx,dy=(z[Y,X] for z in(i,d,dx,dy))
    k=r.uniform(.88,1.12,n_blocchi)[i]*np.clip(1-.016*dx-.024*dy,.78,1.22);a=C*(k*(1+grana*rumore(h,w,seme+1,.6)+1.5*grana*rilievo(rumore(h,w,seme+2,1.1))))[...,None];c=np.clip(1-d/.9,0,1);a*=(1-fessure*c)[...,None];a*=(1+.16*np.roll(np.roll(c,1,0),1,1)*(1-c))[...,None]
    l=a@LUMA;L=C@LUMA;b=liscio(l,s*1.4);return a*(1+forza*(np.clip(liscio(L,s*1.4)/np.maximum(b,1),.6,1.6)-1))[...,None],C
@fig(64,64)
def grigio(t):
    """the boulders: blue-grey stone in broken faces, dark clefts, ochre lichen in round crusts"""
    a,C=pelle(t,'4_43',1000,1.0,.030,.40,15,.6,1.9);l=a@LUMA;a=np.clip(a+.30*(l-liscio(l,2.))[...,None],10,240);y,x=np.mgrid[:64,:64]+.5;r=np.random.default_rng(1009);caldo=np.clip((C[...,0]-C[...,2]-4)/22,0,1);z=.30*rumore(64,64,1011,.8)
    for cx,cy,R in((6,9,5.4),(16,16,5.2),(33,20,4.4),(41,1.5,3.2),(56,4,4.6),(5,17,3.6),(36,9,1.7),(50,44,1.6),(24,29,1.5),(59,24,1.5)):
        d=np.hypot(x-cx,y-cy)/R+z*.7;q=d<1;k=(1.04+.12*rumore(64,64,1012,.7)-.20*np.clip(d-.55,0,1)+.14*((d>.8)))[...,None];a=np.where(q[...,None],np.array((146,112,66))*k*np.clip(l/110,.6,1.15)[...,None],a);o=(~q)&(np.roll(np.roll(q,1,0),1,1));a[o]*=.70
    q=(rumore(64,64,1013,1.)>2.2)&(l>95);a[q]=a[q]*.5+np.array((198,206,200))*.5;t.a[...,:3]=a;t.a[...,3]=255
@fig(56,64)
def tronco(t):
    """pale stone among the grass, seen from above: the lit boulder in front, a grey one leaning behind it, two splinters, deep clefts, moss; the grass closes round them"""
    h,w=t.h,t.w;y,x=np.mgrid[:h,:w]+.5;f=rumore(h,w,1031,.62,.52);z=rumore(h,w,1030,1.3);v=.17*f+.15*z;g=np.array((66,68,20.))*(1+1.5*np.clip(v,-.4,.4))[...,None]+np.clip(rumore(h,w,1036,.5),0,2)[...,None]*np.array((14,8,8.));t.a[...,:3]=g;t.a[...,3]=255
    wx,wy=(.8*rumore(h,w,1032+i,2.2)+.5*rumore(h,w,1034+i,.8) for i in(0,1));X,Y=np.clip(x+wx,0,w-1).astype(int),np.clip(y+wy,0,h-1).astype(int)
    def dentro(P):m=Image.new('L',(w,h));ImageDraw.Draw(m).polygon(P,fill=255);return (np.array(m)>0)[Y,X]
    def pietra(P,c,cx,cy,rx,ry,seme,anelli=0.,ombra=3):
        m=dentro(P);o=np.roll(np.roll(m,ombra,0),ombra-1,1)&~m;t.a[o,:3]=np.array((34,28,14))*(1+.2*f)[o][:,None];dx,dy=(x-cx)/rx,(y-cy)/ry;d=np.hypot(dx,dy)
        l=1-.13*dx-.17*dy+.05*rumore(h,w,seme,.6)+.075*rilievo(rumore(h,w,seme+1,1.1))+.06*rumore(h,w,seme+2,3)+.10*rumore(h,w,seme+4,.45)+anelli*np.sin(d*15+1.2*rumore(h,w,seme+3,2.5));a=np.array(c,float)*l[...,None];t.a[m,:3]=a[m]
        su=m&~np.roll(np.roll(m,1,0),1,1);giu=m&~np.roll(np.roll(m,-1,0),-1,1);t.a[su,:3]*=1.16;t.a[giu,:3]*=.68;return m
    pietra([(5,7),(20,3),(36,2),(50,9),(55,24),(54,44),(45,55),(30,60),(16,55),(5,40),(2,20)],(80,76,60),28,30,27,29,1040,0,1);t.a[dentro([(21,0),(29,0),(32,12),(30,21),(24,18),(22,9)]),:3]=(34,24,12)
    t.a[dentro([(3,8),(7,6),(8,26),(14,42),(26,57),(22,58),(6,43),(1,28)]),:3]=(32,30,10)
    pietra([(8,6),(16,4),(23,8),(27,18),(24,30),(26,44),(29,52),(22,56),(13,43),(6,27)],(140,134,112),15,27,12,26,1050,.05,1);pietra([(21,20),(29,19),(33,14),(41,15),(48,24),(49,36),(46,44),(37,49),(28,47),(24,38)],(166,160,136),35,32,14,18,1060,.075,3)
    pietra([(35,3),(42,2),(50,9),(48,11),(38,6)],(186,176,160),42,6,8,5,1070,0,2);pietra([(3,43),(7,42),(16,53),(14,56),(5,47)],(172,158,138),9,49,7,7,1080,0,2)
    q=(rumore(h,w,1090,1.1)>1.05)&(np.abs(t.a[...,0]-t.a[...,1])<22);t.a[q,:3]=t.a[q,:3]*.45+np.array((104,106,40))*.55
    for X0,Y0,n,s in((31,28,9,.3),(39,22,11,-.2),(35,38,7,.5),(14,20,12,.15),(18,36,9,.3)):                       # cracks
        for j in range(n):t.a[Y0+j,int(X0+s*j+.8*np.sin(j)),:3]*=.55
