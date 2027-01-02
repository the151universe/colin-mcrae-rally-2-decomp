"""cose.py: all that stands beside the road in the United Kingdom and is no plant: the dry-stone walls, the village wall and its ivy, fences, gate, netting, railings, tape, straw bales,
the church, the half-timbered house, the barns, the cottages, the sheep. Each part lies where the disc's triangles look for it; the stones, leaves and boards are ours."""
from comune import *
F={}
def fig(w,h):
    def d(f):F[f.__name__]=(w,h,f);return f
    return d
SCURE={}
SECCHE={'edera_'+q for q in 'abcdefg'}|{'muretto_edera','muretto_edera_b'}                                              # one stone face under them all: a tint of each would show the joins
def disco(n):return np.array(Image.open(Q+n+'.png').convert('RGBA')).astype(float)
def stira(m,t):return np.array(Image.fromarray(m.astype(np.float32)).resize((t.w,t.h),Image.BICUBIC),float) if m.shape!=(t.h,t.w) else m
def sagoma(t,n):return np.array(Image.fromarray(disco(n)[...,3].astype(np.uint8)).resize((t.w,t.h),0))>127
def tinte(t,n,s):
    """the disc's broad colour, blurred"""
    b=disco(n);m=(b[...,3]>127).astype(float);w=np.maximum(liscio(m,s),.05);return np.dstack([stira(liscio(b[...,i]*m,s)/w,t) for i in range(3)])
def torna(t,n,s=5.,quanto=.7):
    """the broad colour goes back to the disc's"""
    m=(t.a[...,3]>0).astype(float);w=np.maximum(liscio(m,s),.05);T=tinte(t,n,s*64/max(64,t.h));o=np.dstack([liscio(t.a[...,i]*m,s)/w for i in range(3)]);t.a[...,:3]=np.clip(t.a[...,:3]*(1+quanto*(np.clip((T+3)/(o+3),.5,1.9)-1)),2,250)
def verdi(t,n,soglia=.17,s=1.1,seme=1,mosso=.05):
    """where the disc's picture has leaves"""
    a=tinte(t,n,s);return (a[...,1]-a[...,2])/np.maximum(a[...,0]+a[...,1],1)+mosso*rumore(t.h,t.w,seme,1.2)>soglia
# ---- stone, leaves, wood
GRIGIO=[(92,88,72),(82,78,66),(104,100,86),(72,68,56),(96,88,72),(86,86,76)]
def muratura(h,w,seme,tinte_,corsi=(3,5),lunghe=(5,12),fuga=.45,vario=.14,mosso=.6,luce=1.15):
    """walling that runs round left and right: courses of uneven stones, dark joints, each stone lit along its top"""
    r=np.random.default_rng(seme);a=np.zeros((h,w,3));T=np.array(tinte_,float);y0=0
    while y0<h:
        y1=y0+int(r.integers(corsi[0],corsi[1]+1));y1=h if h-y1<corsi[0] else y1;x=0;L=[]
        while x<w:l=int(r.integers(lunghe[0],lunghe[1]+1));L.append(l);x+=l
        L=np.rint(np.cumsum(L)*w/sum(L)).astype(int);o=int(r.integers(0,w));x0=0
        for x1 in L:
            c=T[r.integers(len(T))]*r.uniform(1-vario,1+vario);alta=y1-y0>2 and r.random()<.25
            for y in range(y0,y1):
                for x in range(x0,x1):
                    k=1.
                    if y==y1-1:k=fuga*(1.25 if (x*7+y)%5==0 else 1)
                    elif x==x0:k=fuga*1.15
                    elif y==y0:k=luce if not alta else fuga*1.4
                    elif x==x1-1:k=.88
                    a[y,(x+o)%w]=c*k
            x0=x1
        y0=y1
    q=np.rint(mosso*rumore(h,w,seme+1,2.,3.)).astype(int);y,x=np.mgrid[:h,:w];a=a[np.clip(y+q,0,h-1),x];return a*(1+.055*rumore(h,w,seme+2,.55)+.04*rilievo(rumore(h,w,seme+3,1.)))[...,None]
def posa(t,a,m=None):
    m=np.ones((t.h,t.w),bool) if m is None else m;t.a[m,:3]=a[m];t.a[m,3]=255
def quad(t,x0,y0,x1,y1):m=np.zeros((t.h,t.w),bool);m[max(0,y0):y1,max(0,x0):x1]=True;return m
def poligono(t,P):m=Image.new('L',(t.w,t.h));ImageDraw.Draw(m).polygon([tuple(p) for p in P],fill=255);return np.array(m)>0
def cresta(t,seme,alto,T,largo=(2,3),buchi=2):
    """the row of coping stones set upright on a dry-stone wall: a ragged top"""
    r=np.random.default_rng(seme);x=0;T=np.array(T,float)
    while x<t.w:
        l=int(r.integers(largo[0],largo[1]+1));l=t.w-x if t.w-x<largo[0]+1 else l;c=T[r.integers(len(T))]*r.uniform(.82,1.14);g=int(r.integers(0,buchi+1));b=alto+int(r.integers(-1,2))
        for X in range(x,min(t.w,x+l)):
            for y in range(0,b):
                if y<g:t.a[y,X]=0;continue
                k=(1.22 if y==g else 1.0)*(.42 if X==x else 1.08 if X==x+1 else .9)*(1.05-.022*y);t.px(X,y,c*k*r.uniform(.93,1.07))
            t.px(X,b,np.array((24,22,14)));
        x+=l
def erbetta(t,seme,alto,T=((72,80,14),(56,66,8),(88,92,24),(44,52,8)),fitta=1.):
    """grass at the foot of a wall"""
    r=np.random.default_rng(seme);T=np.array(T,float);w=t.w;z=rumore(4,w,seme,1,2.5)[0]
    for x in range(w):t.px(x,t.h-1,T[3]);t.a[t.h-2,x,:3]*=.6
    for _ in range(int(w*1.6*fitta)):
        x=int(r.integers(0,w));h=max(1,alto*(.55+.25*z[x])*r.uniform(.5,1.35));s=r.normal()*.25;c=T[r.integers(3)]*r.uniform(.85,1.1)
        for j in range(int(h)+1):t.px(int(x+s*j)%w,t.h-1-j,c*(.62+.55*j/h))
FOGLIE=((66,80,34),(82,98,44),(54,66,26),(94,108,52),(72,78,30))
def edera(t,m,seme,T=FOGLIE,buio=(24,30,12),fitta=.55,giro=True,ombra=True):
    """ivy where m says: dark behind, small leaves over one another, each lit at the upper left; the clumps swell and sink"""
    h,w=t.h,t.w;r=np.random.default_rng(seme);T=np.array(T,float);z=rumore(h,w,seme+1,2.2);z2=rilievo(rumore(h,w,seme+2,1.1))
    if ombra:o=np.roll(np.roll(m,2,0),1,1)&~m&(t.a[...,3]>0);o[:2]=False;t.a[o,:3]*=.62
    t.a[m,:3]=(np.array(buio,float)*(1+.25*rumore(h,w,seme+3,.6))[...,None])[m];t.a[m,3]=255;Y,X=np.nonzero(m)
    if not len(Y):return
    for i in r.permutation(len(Y))[:int(len(Y)*fitta)]:
        y,x=Y[i],X[i];l=.93+.10*z[y,x]+.09*z2[y,x]+r.normal()*.13
        if l<.80 and r.random()<.6:continue
        c=T[r.integers(len(T))]*l
        for j,i_,k in ((0,0,1.22),(0,1,1.02),(1,0,.92),(1,1,.60)):
            yy,xx=y+j,(x+i_)%w if giro else x+i_
            if yy<h and xx<w and (m[yy,xx] or (t.a[yy,xx,3]>0 and k>.9)):t.a[yy,xx,:3]=c*k
def legno(t,m,c,seme,lungo='x',grana=.10,vene=.10):
    """wood grain along x or y"""
    h,w=t.h,t.w;g=rumore(h,w,seme,.45,3.5) if lungo=='x' else rumore(h,w,seme,3.5,.45);k=1+grana*g+vene*rumore(h,w,seme+1,.6)+.05*rumore(h,w,seme+2,4);t.a[m,:3]=(np.array(c,float)*np.clip(k,.6,1.4)[...,None])[m];t.a[m,3]=255
def vetri(t,x0,y0,x1,y1,nx,ny,tel=(196,204,204),vetro=(58,68,72),bordo=(40,38,30),soglia=None,telaio=1):
    """a window: dark reveal above and left, frame, panes with a slanted gleam"""
    t.rect(x0-1,y0-1,x1+1,y1,bordo);t.rect(x0,y0,x1,y1,tel);g0,h0,g1,h1=x0+telaio,y0+telaio,x1-telaio,y1-telaio
    for y in range(h0,h1):
        for x in range(g0,g1):q=(x-g0)+.8*(y-h0);t.px(x,y,np.array(vetro)*(1.5 if int(q/3)%4==1 else .78 if y==h0 else 1.))
    for i in range(1,nx):X=x0+round((x1-1-x0)*i/nx);t.rect(X,h0,X+1,h1,np.array(tel)*.94)
    for i in range(1,ny):Y=y0+round((y1-1-y0)*i/ny);t.rect(g0,Y,g1,Y+1,np.array(tel)*.90)
    if soglia is not None:t.rect(x0-1,y1,x1+1,y1+1,soglia);t.rect(x0-1,y1+1,x1+1,y1+2,np.array(bordo)*1.2)
def tegole(h,w,seme,T,fila=4,larga=(3,6),scuro=.5,vario=.16):
    """a roof of slates in rows: each laid over the one below"""
    r=np.random.default_rng(seme);T=np.array(T,float);a=np.zeros((h,w,3));y0=0
    while y0<h:
        y1=min(h,y0+fila);x=int(r.integers(-4,1))
        while x<w:
            l=int(r.integers(larga[0],larga[1]+1));c=T[r.integers(len(T))]*r.uniform(1-vario,1+vario);b=int(r.random()<.2)
            for y in range(y0,y1):
                for X in range(max(0,x),min(w,x+l)):a[y,X]=c*(scuro if y==y1-1-b else 1.12 if y==y1-2-b else scuro*1.35 if X==x else 1.)
            x+=l
        y0=y1
    return a*(1+.06*rumore(h,w,seme+1,.6)+.05*rumore(h,w,seme+2,4))[...,None]
def muschio(t,m,seme,c=(78,84,38),soglia=.9,forza=.6,s=1.6):
    q=np.clip((rumore(t.h,t.w,seme,s)+.4*rumore(t.h,t.w,seme+1,.7)-soglia)*1.4,0,forza)*m;q=q[...,None];t.a[...,:3]=t.a[...,:3]*(1-q)+np.array(c,float)*q
# ---- the dry-stone walls
CALCARE=[(96,92,76),(84,80,66),(110,106,92),(74,70,56),(100,90,76),(90,90,80)]
@fig(128,64)
def muretto(t):
    a=muratura(64,128,1100,CALCARE,(3,5),(5,13),.36);posa(t,a);cresta(t,1105,10,[(88,84,64),(74,72,54),(102,98,78),(66,62,46)],(2,4));muschio(t,quad(t,0,8,128,64),1107,(92,92,62),1.7,.35,1.1)
    q=(rumore(64,128,1109,1.)>2.2)&quad(t,0,12,128,58);t.a[q,:3]=t.a[q,:3]*.5+np.array((150,150,134))*.5;torna(t,'5_4',7,.6);erbetta(t,1111,4.5)
def lastre(t,n,seme,T,spesse,vario,macchie):
    """the coping from above: thin stones side by side, all across the wall"""
    r=np.random.default_rng(seme);T=np.array(T,float);y=0
    while y<t.h:
        l=int(r.choice(spesse));l=min(l,t.h-y);b=[0,64] if r.random()<.45 else [0,int(r.integers(14,50)),64];o=int(r.integers(0,64))
        for x0,x1 in zip(b,b[1:]):
            c=T[r.integers(len(T))]*r.uniform(1-vario,1+vario)
            for Y in range(y,y+l):
                for x in range(x0,x1):t.px((x+o)%64,Y,c*((.50 if l>1 else .72) if Y==y+l-1 else 1.12 if Y==y else 1)*(.70 if x==x0 and x0 else 1))
        y+=l
    q=np.rint(.55*rumore(64,64,seme+1,2.5,5)).astype(int);Y,X=np.mgrid[:64,:64];t.a[:]=t.a[(Y+q)%64,X];t.a[...,:3]*=(1+macchie*rumore(64,64,seme+2,.6,1.6)+macchie*rumore(64,64,seme+3,1.2,4))[...,None]
@fig(64,64)
def muretto_cima(t):lastre(t,'5_5',1120,[(82,80,58),(68,66,46),(94,92,70),(60,56,38),(76,70,50)],(2,2,3,3,4),.10,.06);muschio(t,quad(t,0,0,64,64),1125,(88,94,48),1.2,.45,1.3)
@fig(64,64)
def muretto_scuro_cima(t):lastre(t,'5_7',1130,[(86,84,82),(60,64,66),(112,110,112),(74,64,54),(48,50,48),(130,128,132)],(2,2,3,3,4),.10,.07)
@fig(64,64)
def muretto_scuro(t):
    """older: tall slabs on edge above, rough blocks below, long grass at the foot"""
    a=muratura(64,64,1140,[(62,62,58),(50,52,50),(80,78,76),(44,46,42),(72,66,58),(104,102,100)],(4,6),(4,10),.30,.18,1.1,1.25);posa(t,a);r=np.random.default_rng(1141);x=0;T=np.array([(82,80,76),(60,62,60),(110,108,108),(70,62,54),(52,54,52)],float)
    while x<64:
        l=int(r.integers(2,5));l=64-x if 64-x<3 else l;c=T[r.integers(len(T))]*r.uniform(.85,1.15);b=int(r.integers(17,23));s=int(r.integers(0,3))
        for X in range(x,x+l):
            for y in range(0,b):t.px(X,y,c*(.34 if X==x else 1.14 if X==x+1 else .92)*(1.18 if y<=s else 1.08-.018*y)*r.uniform(.9,1.1)*(.5 if y<s-1 else 1))
            t.px(X,b,(20,22,18))
        x+=l
    q=(rumore(64,64,1143,1.3)>1.5)&quad(t,0,20,64,56);t.a[q,:3]=t.a[q,:3]*.5+np.array((134,132,132))*.5;torna(t,'5_6',7,.6);erbetta(t,1145,9,((82,86,20),(62,70,14),(96,98,30),(40,46,10)),1.1)
def con_edera(t,n,seme):
    """the ivy grows on the very stones of muretto.png (to be painted first): no join where one wall meets the other"""
    t.a[:]=np.array(Image.open(os.path.join(QUI,'muretto.png')).convert('RGBA')).astype(float);m=verdi(t,n,.205,1.4,seme,.02)&quad(t,0,0,128,60);a=t.a[...,3]>0;a[1:]=True;m&=a;edera(t,m,seme+3,((64,75,15),(80,89,26),(50,61,10),(90,98,38)),(22,26,5))
@fig(128,64)
def muretto_edera(t):con_edera(t,'5_17',1160)
@fig(128,64)
def muretto_edera_b(t):con_edera(t,'5_18',1170)
@fig(64,64)
def edera_cima(t):edera(t,quad(t,0,0,64,64),1180,((70,92,26),(92,114,40),(54,74,16),(118,136,60),(60,84,30)),(22,34,10),.62)
# ---- the village wall: one stone face under all its pictures, so they join; the ivy lies where the disc's does
def paese(t,n,seme):
    a=muratura(64,64,1200,[(86,92,84),(76,82,76),(98,104,98),(70,74,64),(92,92,82),(84,92,92),(108,110,106)],(3,5),(4,9),.62,.10,.6,1.08);posa(t,a);p=np.clip(rumore(64,64,1203,4.5)-.7,0,1)[...,None]*.35;t.a[...,:3]=t.a[...,:3]*(1-p)+np.array((122,126,122))*p
    r=np.random.default_rng(1205)
    for y0,y1,k in((1,5,1.08),(5,9,.98)):                                                                                 # two courses of coping
        x=0
        while x<64:
            l=int(r.integers(8,13));l=64-x if 64-x<8 else l;c=np.array((96,102,92))*k*r.uniform(.92,1.08)
            for X in range(x,x+l):
                for y in range(y0,y1):t.px(X,y,c*(1.14 if y==y0 else .60 if y==y1-1 else 1)*(.66 if X==x else 1)*r.uniform(.95,1.05))
            x+=l
    t.rect(0,9,64,10,(34,38,30));t.a[10:12,:,:3]*=np.array((.72,.88))[:,None,None];t.a[0]=0
    for x in range(64):
        if r.random()<.35:t.a[0,x]=(*np.array((92,98,86))*r.uniform(.9,1.1),255)
    muschio(t,quad(t,0,10,64,64),1207,(80,90,50),1.1,.45,1.2)
    if n!='5_8':
        m=verdi(t,n,.155,1.2,seme,.035)&quad(t,0,0,64,60)
        if n=='5_11':
            N=quad(t,29,27,37,43);y,x=np.mgrid[:64,:64]+.5;N=(np.abs(x-33)<4.2)&(y<43)&((y>31)|(np.hypot(x-33,y-31)<4.2));m&=~quad(t,24,20,46,46);o=np.roll(N,-1,0)|np.roll(N,1,1)|np.roll(N,-1,1);t.a[o,:3]=(112,116,108);t.a[N,:3]=(22,26,14);t.a[N&(x<30.5),:3]=(44,48,34);t.rect(29,42,38,43,(104,108,98))
        edera(t,m,seme+3,giro=n in('5_10','0_17'));r=np.random.default_rng(seme+5)                                          # only these two tile: on the others the leaves of the right edge came round to the left one, a green line at the joint
        for x in range(0,64,3):                                                                                            # shoots hanging below the edge of the ivy
            y=np.nonzero(m[:,x])[0]
            if len(y) and y.max()<54 and r.random()<.6:
                for j in range(int(r.integers(2,6))):t.px(x+int(j*.3),y.max()+j,np.array(FOGLIE[j%5])*(1.05 if j%2 else .7))
        if n=='5_11':
            for x,y0,l in((26,14,12),(40,13,20),(43,18,14)):
                for j in range(l):t.px(x+int(round(.8*np.sin(j*.7))),y0+j,np.array(FOGLIE[j%5])*(1.0 if j%3 else .6))
    erbetta(t,1209,5,((74,88,34),(60,74,26),(88,100,44),(46,58,20)))
for _i,(_n,_d) in enumerate((('edera_a','5_8'),('edera_b','5_9'),('edera_c','5_10'),('edera_d','5_11'),('edera_e','5_12'),('edera_f','5_13'),('edera_g','0_17'))):
    F[_n]=(64,64,lambda t,d=_d,s=1220+10*_i:paese(t,d,s))
# ---- fences
def tronchetto(t,x0,x1,y0,y1,c,seme,nodi=()):
    """a round rail: bright above, dark below, the bark in strips"""
    r=np.random.default_rng(seme);z=.7*rumore(64,64,seme,1,7)[3];zz=.7*rumore(64,64,seme+1,1,7)[5];g=rumore(64,64,seme+2,.5,3.2)
    for x in range(x0,x1):
        a,b=y0+z[x],y1+zz[x]
        for y in range(int(round(a)),int(round(b))):u=(y+.5-a)/(b-a);t.px(x,y,np.array(c)*(1.32-.95*u**1.4+(.10 if u<.2 else 0))*(1+.13*g[y%64,x])*((1.06,1.,.9) if u<.35 else (1.05,.97,.80)))
    for x,y in nodi:t.rect(x,y,x+3,y+2,np.array(c)*.45);t.px(x+1,y,np.array(c)*.8)
def paletto(t,x0,x1,y0,y1,c,seme):
    r=np.random.default_rng(seme)
    for y in range(y0,y1):
        for x in range(x0,x1):t.px(x,y,np.array(c)*(1.2-.55*(x-x0)/max(1,x1-x0-1))*(1.12-.35*y/64)*(.72 if (y*5+x+seme)%13==0 else 1)*r.uniform(.94,1.06))
@fig(64,64)
def staccionata(t):
    for i,(x0,x1,y0) in enumerate(((1,4,1),(23,25,0),(44,47,0))):paletto(t,x0,x1,y0,64,(92,66,32),1300+i)
    tronchetto(t,0,64,5.6,13.2,(104,76,38),1310,((17,9),(38,8),(55,10)));tronchetto(t,0,64,26.4,33.8,(100,72,36),1320,((9,29),(33,30),(57,29)));tronchetto(t,0,64,48.6,56.6,(98,68,32),1330,((14,53),(29,51),(51,52)))
    for x in(2,24,45):
        for y in(8,29,51):t.px(x,y,(36,26,14));t.px(x,y-1,(156,142,112))
@fig(64,64)
def cancello(t):
    c=(96,68,24)
    for x0,y0,x1,y1 in((6,13,28,54),(30,13,5,54),(34,13,58,54),(58,13,33,54)):
        for d,k in((0,1.15),(1,.92),(2,.55)):t.line(x0+d,y0,x1+d,y1,np.array(c)*k)
    for i,(y0,y1) in enumerate(((7,12),(21,24),(33,36),(44,47),(54,58))):
        legno(t,quad(t,3,y0,61,y1),c,1340+i,'x',.09,.05);t.a[y0,3:61,:3]*=1.32;t.a[y1-1,3:61,:3]*=.62
        for x in(6,31,57):t.px(x,y0+1,(38,30,18))
    for x0,x1 in((0,4),(60,64)):
        legno(t,quad(t,x0,0,x1,64),(86,58,20),1350+x0,'y',.10,.05);t.a[:,x0,:3]*=1.25;t.a[:,x1-1,:3]*=.60;t.a[0,x0:x1,:3]*=1.4
    t.rect(3,9,11,10,(98,112,112));t.rect(3,10,11,11,(54,62,64));t.rect(57,9,61,10,(98,112,112));t.rect(2,49,5,50,(88,100,100))
@fig(64,64)
def assito(t):
    r=np.random.default_rng(1360);t.rect(0,0,64,64,(20,14,6));x=0;T=np.array([(72,56,24),(62,48,20),(82,66,32),(54,42,18),(70,50,20)],float)
    while x<64:
        l=int(r.integers(4,7));l=64-x if 64-x<5 else l;legno(t,quad(t,x,0,x+l,64),T[r.integers(5)]*r.uniform(.9,1.1),1361+x,'y',.12,.05);t.a[:,x,:3]*=.40;t.a[:,x+1,:3]*=1.16;x+=l
    for y in(8,30,52):
        t.rect(0,y,64,y+1,(24,14,4));t.a[y+1,:,:3]*=.62;t.a[y-1,:,:3]*=1.18
        for x in range(3,64,6):t.px(x,y-3,(26,18,10));t.px(x,y+4,(26,18,10))
    legno(t,quad(t,0,58,64,64),(86,68,36),1390,'x',.10,.05);t.a[58,:,:3]*=1.3;t.a[57,:,:3]*=.45
    for x0 in(0,31):legno(t,quad(t,x0,0,x0+3,58),(78,60,28),1395+x0,'y',.10,.04);t.a[:58,x0,:3]*=1.25;t.a[:58,x0+2,:3]*=.5
    for _ in range(7):x,y=int(r.integers(2,62)),int(r.integers(2,56));t.a[y:y+2,x:x+2,:3]*=.5
    torna(t,'5_20',8,.5)
@fig(64,64)
def rete(t):
    r=np.random.default_rng(1400);X=[4,8,13,17,22,26,31,35,40,44,49,53,58,62];Y=[15,21,27,33,40,47,54,60]
    for i,x in enumerate(X):
        o=0
        for a,b in zip(Y,Y[1:]):
            o=int(r.integers(-1,2)) if r.random()<.35 else 0
            for y in range(a,b+1):t.px(x+o,y,np.array((64,74,94))*(1.2 if (y+i)%5==0 else .95))
    for i,y in enumerate([8]+Y):
        for x in range(64):yy=y+int(round(.7*np.sin(x*2*np.pi/64+i)));t.px(x,yy,np.array((72,84,106) if i in(0,1,8) else (62,74,92))*(1.25 if (x+3*i)%9<2 else 1))
    for y in range(64):t.px(0,y,(74,74,62));t.px(1,y,(46,44,36) if y%11 else (30,28,22))
@fig(64,64)
def nastro(t):
    """red and white tape, a little slack, twisted near the ends; the white post at the right edge"""
    for x in range(62):
        y=int(round(2.+2.*np.sin(np.pi*x/62)));l=(4,5,5,5,5,4,5,5)[x//8];c=np.array((222,40,36) if (x//5)%2==0 else (236,234,232),float);g=.72 if x in(6,7,8,54,55) else 1.
        for j in range(l):t.px(x,y+j,c*g*(1.08 if j==0 else .80 if j==l-1 else 1.))
    for y in range(64):
        for x,k in((62,1.),(63,.80)):t.px(x,y,np.array((214,210,212) if y<58 else (156,104,92))*k*(.72 if y%17==9 else 1.04-.10*y/64))
@fig(64,32)
def inferriata(t):
    F_=(62,68,82)
    for x in range(0,64,3):
        for y in range(8,25):t.px(x,y,np.array(F_)*(1.1 if y<11 else .85))
    for y,k in((10,1.25),(11,.75),(15,1.1),(16,.7),(24,1.2),(25,.7)):t.rect(0,y,64,y+1,np.array(F_)*k)
    for x in(1,16,31,46,61):
        for y in range(8,32):
            for i,k in enumerate((1.15,.75,.5)):t.px(x+i,y,np.array((58,64,78))*k*(1.2 if y in(8,20) else 1))
        for y,p in enumerate(('.#.','.#.','###','###','###','.#.','.#.','###')):
            for i,q in enumerate(p):
                if q=='#':t.px(x+i,y,np.array((206,206,204))*(1.12,.92,.66)[i]*(1.08 if y<4 else .85))
# ---- straw
def paglia(h,w,seme,c,sy,sx,forza):
    z=rumore(h,w,seme,sy,sx);f=rumore(h,w,seme+1,sy*.5,sx*.8);g=rumore(h,w,seme+2,5);v=1+forza*(.17*z+.12*f+.10*g);a=np.array(c,float)*v[...,None];q=np.clip((-z-1.1)*1.2,0,.8)[...,None];a=a*(1-q)+np.array((44,24,8.))*q;q=np.clip((z+.5*f-1.5)*1.2,0,.7)[...,None];return a*(1-q)+np.array((168,136,64.))*q
@fig(64,64)
def balla(t):
    """the long side of a bale: pressed straw in flakes, two strings biting in"""
    a=paglia(64,64,1420,(104,76,30),1.7,.55,1.);x=np.arange(64);k=1-.30*sum(np.exp(-((x-c)/3.2)**2) for c in(15,48));a*=k[None,:,None];posa(t,a);r=np.random.default_rng(1424)
    for _ in range(130):
        X,Y=int(r.integers(0,64)),int(r.integers(0,58));s=r.normal()*.8;c=np.array((156,122,54) if r.random()<.6 else (64,40,14))*r.uniform(.85,1.1)
        for j in range(int(r.integers(3,8))):t.px(int(X+s*j)%64,Y+j,c)
    for X in(15,48):
        for y in range(64):q=X+int(round(.6*np.sin(y*.3+X)));t.px(q,y,(118,104,78) if y%4 else (70,56,36));t.px(q+1,y,(40,24,10))
    t.a[:2,:,:3]*=1.15;t.a[61:,:,:3]*=.62;torna(t,'4_6',9,.55)
@fig(32,32)
def balla_b(t):
    """the end of a bale: cut stalks, folds"""
    posa(t,paglia(32,32,1430,(62,42,14),.8,1.0,1.2));r=np.random.default_rng(1433)
    for _ in range(90):x,y=r.integers(0,32,2);t.px(x,y,np.array((108,82,36))*r.uniform(.8,1.15));t.px(x+1,y+1,(26,16,6))
    for y in(10,21):t.a[y+np.rint(np.sin(np.arange(32)*.4)).astype(int),np.arange(32),:3]*=.55
    t.a[0,:,:3]*=1.2;t.a[31,:,:3]*=.5;t.a[:,0,:3]*=.6;t.a[:,31,:3]*=.6
# ---- the church
PIETRA=[(92,94,86),(80,84,76),(106,108,100),(72,76,68),(96,92,82),(86,92,88)]
def arco(t,x0,x1,y0,y1,c=(20,20,26),orlo=(124,124,112),punta=1.25):
    """a pointed opening, its stone rim"""
    y,x=np.mgrid[:t.h,:t.w]+.5;cx=(x0+x1)/2;r=(x1-x0)/2;h=r*punta*1.3;f=lambda k:(np.abs(x-cx)<r+k)&(y<y1)&(y>y0-k)&((y>y0+h)|((np.abs(x-cx)/(r+k))**1.7+(np.abs(y0+h-y)/(h+k))**1.7<1));o=f(1.6);t.a[o,:3]=(np.array(orlo,float)*(1+.10*rumore(t.h,t.w,int(x0*7+y0),.6))[...,None])[o];q=f(0);t.a[q,:3]=c;return q
@fig(64,64)
def chiesa_a(t):
    posa(t,muratura(64,64,1500,PIETRA,(3,4),(4,8),.50,.13));y,x=np.mgrid[:64,:64]
    a=tegole(64,64,1503,[(88,102,104),(78,92,96),(104,116,116)],5,(5,9),.66,.07);posa(t,a,quad(t,32,0,64,11));posa(t,a*1.12,quad(t,32,33,64,44))
    for y0 in(11,43):t.rect(32,y0,64,y0+1,(138,140,146));t.rect(32,y0+1,64,y0+2,(104,106,112))
    t.rect(36,45,64,47,(38,38,24))
    for y0,y1,x0,x1,c in((0,11,0,31,(98,98,80)),(34,45,3,30,(126,126,116))):
        for X in range(x0,x1+1):
            Y=y0+abs(X-16)*(y1-y0)/16
            for j,k in enumerate((1.25,1.0,.45,.7)):
                if j<3:t.px(X,int(Y)+j,np.array(c)*k)
                else:t.a[min(63,int(Y)+j),X,:3]*=k
    for y0,y1 in((12,31),(45,64)):
        q=arco(t,11,21,y0,y1);p=q&quad(t,13,y0+6,20,y1);legno(t,p,(56,58,50),1506+y0,'y',.10,.06);t.a[p&(x==16),:3]=(20,20,22);t.rect(13,y0+10,20,y0+11,(30,30,28))
    t.rect(0,31,64,32,(92,92,56));t.rect(0,32,64,33,(52,54,38));vetri(t,46,50,49,56,1,1,(110,112,104),(16,16,22));t.a[57:59,quad(t,0,0,64,1)[0]&((np.arange(64)<10)|(np.arange(64)>21)),:3]=(26,26,28)
    m=quad(t,0,59,64,64)&((x<10)|(x>21));t.a[m,:3]=(np.array((122,122,112))*(1+.06*rumore(64,64,1508,.6))[...,None])[m];t.a[59,m[59],:3]*=1.15;torna(t,'0_31',5,.5)
def bifora(t,cx,y0,y1,r=5):
    q=arco(t,cx-r,cx+r,y0,y1,(34,44,46),(128,132,122),1.0);y,x=np.mgrid[:64,:64]
    for X in(cx-2,cx+1):m=q&(x==X);t.a[m,:3]=(134,140,132)
    m=q&(y<y0+5)&((x+y)%3==0);t.a[m,:3]=(124,130,120);m=q&(y>y0+5)&((x-cx+y*.6).astype(int)%6==0)&~(np.isin(x,(cx-2,cx+1)));t.a[m,:3]=(84,104,110);t.rect(cx-r-1,y1,cx+r+1,y1+1,(136,140,130));t.a[y1+1,cx-r-1:cx+r+1,:3]*=.6
@fig(64,64)
def chiesa_b(t):
    posa(t,tegole(64,64,1510,[(82,88,66),(72,78,56),(94,98,80),(66,74,50)],4,(4,8),.62,.10));muschio(t,quad(t,0,0,64,33),1512,(78,90,44),.4,.5,2.);posa(t,muratura(64,64,1514,PIETRA,(3,5),(4,9),.60,.09),quad(t,0,33,64,64));t.rect(0,0,64,1,(36,44,26));t.rect(0,1,64,2,(56,64,40))
    t.rect(0,32,64,33,(112,120,110));t.rect(0,33,64,35,(38,48,38));t.rect(0,37,64,38,(108,118,108));t.rect(0,0,3,64,(98,112,110));t.rect(3,0,4,64,(48,56,46));t.rect(0,0,1,64,(118,130,126))
    posa(t,muratura(64,64,1516,PIETRA,(4,5),(5,6),.60,.08)*1.08,quad(t,30,35,35,64));t.rect(35,35,36,64,(42,48,40));t.rect(30,35,31,64,(126,132,122));bifora(t,16,41,55);bifora(t,47,41,55);t.rect(0,62,64,64,(44,54,34));torna(t,'0_32',5,.55)
@fig(64,64)
def chiesa_c(t):
    posa(t,muratura(64,64,1520,[(96,96,88),(88,86,78),(106,104,98),(82,84,76)],(4,5),(6,11),.70,.08));y,x=np.mgrid[:64,:64]+.5
    for x0 in(6,55):posa(t,muratura(64,64,1522,[(100,100,92),(90,92,84)],(5,5),(4,4),.66,.06),quad(t,x0,24,x0+4,64));t.rect(x0+4,24,x0+5,64,(52,52,42));t.rect(x0-2,46,x0+6,47,(136,138,130));t.rect(x0-2,47,x0+6,48,(60,60,50))
    for k,c in((3.6,(70,68,60)),(2.6,(132,128,118)),(1.2,(108,104,94)),(0,(38,50,58))):
        m=(np.abs(x-32)<11+k)&(y<48+k*.5)&(y>21-k)&((y>26)|(((x-32)/(11+k))**2+((26-y)/(5+k))**2<1));t.a[m,:3]=c
    m=(np.abs(x-32)<11)&(y>21)&(y<48)&((y>26)|(((x-32)/11)**2+((26-y)/5)**2<1));l=np.clip(1.5-.028*(y-22),.6,1.5);t.a[m,:3]=(np.array((70,88,104))*l[...,None])[m];q=m&((x+.7*y).astype(int)%9<2)&(y<40);t.a[q,:3]=(122,136,146)
    for X in(24,28,33,37):q=m&(x.astype(int)==X);t.a[q,:3]=(136,130,120)
    q=m&(y.astype(int)==30);t.a[q,:3]=(130,124,114);q=m&(y<30)&(((x-26).astype(int)*3+y.astype(int)*2)%7==0);t.a[q,:3]=(126,122,112);t.rect(19,48,45,49,(140,136,126));t.rect(19,49,45,50,(66,62,54));t.rect(0,62,64,64,(58,64,48));torna(t,'0_33',4,.75)
@fig(64,64)
def chiesa_torre(t):
    posa(t,muratura(64,64,1530,PIETRA,(3,4),(5,9),.66,.09));t.a[...,3]=np.where(sagoma(t,'0_34'),255,0);y,x=np.mgrid[:64,:64]+.5
    m=(t.a[...,3]>0)&(np.roll(t.a[...,3],1,0)==0)&(y<6);t.a[m,:3]=(130,134,126);t.rect(0,4,64,5,(122,128,120));t.rect(0,5,64,6,(30,36,26))
    for cx in(16,48):
        arco(t,cx-3,cx+3,10,17,(20,26,20),(118,122,114),.9);t.rect(cx-1,12,cx,17,(110,116,106));t.a[13:17:2,cx-3:cx+3,:3]*=1.0;t.rect(cx-1,4,cx+1,6,(54,60,48))
    for Y in(20,41):t.rect(0,Y,64,Y+1,(126,132,126));t.rect(0,Y+1,64,Y+2,(50,56,48))
    d=np.abs(x-16)/5.4+np.abs(y-27)/4.6;t.a[d<1.25,:3]=(60,66,64);t.a[d<1,:3]=(24,84,140);t.a[(d<1)&(d>.72),:3]=(50,118,170);t.a[26,16,:3]=t.a[27,16,:3]=t.a[27,17,:3]=(196,204,190)
    t.rect(47,22,49,28,(20,26,20));t.rect(46,22,50,23,(20,26,20));muschio(t,quad(t,0,42,64,64),1533,(66,72,50),.8,.4);t.rect(0,59,64,60,(24,30,20));t.rect(0,60,64,61,(116,120,110));torna(t,'0_34',5,.5)
@fig(64,64)
def chiesa_d(t):
    """pale render, worn by the rain"""
    v=1+.035*rumore(64,64,1540,.6)+.05*rumore(64,64,1541,8,1.3)+.04*rumore(64,64,1542,3)+.03*rilievo(rumore(64,64,1543,1.));posa(t,tinte(t,'0_35',3.5)*v[...,None])
    q=(rumore(64,64,1544,.9)>2.0);t.a[q,:3]*=.80;t.rect(0,0,64,1,(48,50,30));t.rect(0,30,64,31,(124,126,112));t.rect(0,31,64,33,(80,78,40));t.a[33:35,:,:3]*=.75;T=(136,138,126)
    for x0,y0,x1,y1,n in((53,11,60,22,2),(5,41,16,51,3),(34,51,44,60,2)):t.rect(x0-1,y0-1,x1+1,y1+1,T);vetri(t,x0,y0,x1,y1,n,1,(120,118,102),(40,42,36),(72,72,62),(142,142,132))
    t.rect(0,63,64,64,(60,60,36))
# ---- the half-timbered house
NERO=(16,20,26);CREMA=(158,146,122)
def graticcio(t,m,seme,passo=3,c=CREMA):
    """cream plaster between black posts"""
    r=np.random.default_rng(seme);h,w=t.h,t.w;X=np.arange(w);k=np.zeros(w);x=0
    while x<w:
        l=passo+int(r.random()<.55);k[x]=1
        x+=l
    a=np.array(c,float)*(1+.05*rumore(h,w,seme+1,.7,.5)+.05*rumore(h,w,seme+2,5))[...,None];p=np.array((36,40,38.))*(1+.16*rumore(h,w,seme+3,2.,.5))[...,None];a=np.where((k>0)[None,:,None],p,a);d=np.roll(k,1)>0;a[:,d&(k==0)]*=.78;t.a[m,:3]=a[m];t.a[m,3]=255
def trave(t,x0,y0,x1,y1,w=2,c=(26,28,28)):
    t.line(x0,y0,x1,y1,c,w);t.line(x0,y0-1,x1,y1-1,np.array(c)*1.9)
TEGOLA=[(62,60,42),(54,54,38),(70,66,46),(56,58,34),(48,48,38),(66,58,42)]
@fig(64,64)
def graticcio_tetto(t):posa(t,tegole(64,64,1560,TEGOLA,4,(3,5),.66,.10));muschio(t,quad(t,0,0,64,64),1563,(74,76,28),.9,.5,1.8)
@fig(64,64)
def graticcio_a(t):
    posa(t,tegole(64,64,1570,TEGOLA,3,(3,5),.6,.10));graticcio(t,quad(t,0,20,64,60),1571)
    for cx in(16,48):
        m=poligono(t,[(cx,3),(cx-14,18),(cx+14,18)]);graticcio(t,m,1573,3,(140,134,116));vetri(t,cx-2,9,cx+3,14,2,1,(120,136,140),(52,74,84),(18,22,26))
        for s in(-1,1):trave(t,cx,2,cx+s*16,18,2,(14,16,24))
        t.rect(cx-9,14,cx+10,15,(40,42,42))
    t.rect(0,17,64,20,(12,14,24));t.rect(0,17,64,18,(44,48,54));t.a[20:22,:,:3]*=.6;t.rect(0,40,64,42,(28,34,36));t.rect(0,40,64,41,(62,68,66));t.rect(0,20,2,60,(24,26,30));t.rect(62,20,64,60,(24,26,30))
    for x0,y0,x1,y1 in((11,21,22,28),(43,21,54,28),(11,43,22,52)):vetri(t,x0,y0,x1,y1,4,2,(134,152,156),(66,92,104),(18,22,26),(96,100,92))
    y,x=np.mgrid[:64,:64]+.5;f=lambda k:(np.abs(x-48)<5.5+k)&(y<63)&((y>46.5)|(np.hypot((x-48)/(5.5+k),(y-46.5)/(5+k))<1));t.a[f(2.4),:3]=(18,20,26);t.a[f(1.2),:3]=(112,106,90);legno(t,f(0),(40,66,78),1577,'y',.10,.05);t.a[f(0)&(x.astype(int)%3==0),:3]*=.62;t.px(51,54,(170,158,104));t.rect(42,62,55,64,(108,104,92))
    m=(y>58.5+1.2*rumore(64,64,1578,1,2.)[4][None])&(np.abs(x-48)>7);edera(t,m,1579,((58,70,30),(74,86,42),(44,56,22)),(18,24,12),.6);torna(t,'0_36',6,.45)
@fig(64,64)
def graticcio_b(t):
    posa(t,tegole(64,64,1580,TEGOLA,3,(3,5),.6,.10));m=poligono(t,[(38,2),(13,26),(13,63),(63,63),(63,26)])|quad(t,0,26,14,64);graticcio(t,m,1581,3,(172,156,134));trave(t,38,1,12,26,2,(16,24,14));trave(t,38,1,64,26,2,(16,24,14))
    t.rect(0,25,14,27,(16,24,16));t.rect(26,16,52,17,(40,46,42));t.rect(13,26,14,62,(18,24,18));t.rect(0,43,64,45,(40,48,48));t.rect(0,43,64,44,(74,82,78));t.rect(62,26,64,62,(18,24,18))
    for x0,y0,x1,y1 in((2,28,11,34),(22,27,32,34),(47,27,57,34),(47,46,57,54)):vetri(t,x0,y0,x1,y1,3,2,(130,146,144),(64,84,90),(18,24,20),(108,108,96))
    m=np.mgrid[:64,:64][0]>59.5+1.*rumore(64,64,1586,1,2.)[4][None];edera(t,m,1587,((58,74,26),(74,88,36),(46,60,20)),(18,26,10),.6);torna(t,'0_38',6,.45)
# ---- barns and houses
@fig(64,64)
def fienile_a(t):
    """corrugated iron, once red: round ridges, rust along the laps and round the nails"""
    y,x=np.mgrid[:64,:64];k=np.array((1.18,1.04,.80,.56))[y%4];a=np.array((112,60,58),float)*(k*(1+.05*rumore(64,64,1600,.6,2)))[...,None];z=.7*rumore(64,64,1601,2.2,3)+.4*rumore(64,64,1602,.7);q=np.clip((z-.35)*1.2,0,.65)[...,None];a=a*(1-q)+np.array((88,52,30.))*k[...,None]*q;q=np.clip((-z-1.0)*1.2,0,.5)[...,None];a=a*(1-q)+np.array((142,94,90.))*k[...,None]*q;posa(t,a)
    for X in(15,31,47,63):t.a[:,X,:3]*=.78
    for Y in range(5,64,12):
        for X in range(3,64,8):t.px(X,Y,(60,34,24));t.px(X,Y+1,(84,46,28))
    t.rect(0,30,64,31,(74,34,28));t.rect(0,31,64,33,(132,118,122));t.rect(0,33,64,34,(58,28,24));t.a[31:33,:,:3]*=(1+.08*rumore(64,64,1604,.6,1.5))[31:33,:,None]
    vetri(t,10,40,21,52,2,2,(150,134,138),(116,108,124),(62,40,34),(158,146,146));torna(t,'4_0',7,.4)
@fig(64,32)
def fienile_b(t):
    t.rect(0,0,64,32,(6,6,8));r=np.random.default_rng(1610);x=0
    while x<64:l=int(r.integers(3,6));l=min(l,64-x);legno(t,quad(t,x,0,x+l,31),np.array((38,34,16))*r.uniform(.75,1.2),1611+x,'y',.16,.08);t.a[:31,x,:3]=(6,6,8);x+=l
    for x0,y0,x1,y1 in((0,30,31,3),(31,3,63,30)):t.line(x0,y0,x1,y1,(72,56,24),2);t.line(x0,y0+2,x1,y1+2,(10,10,6))
    t.rect(0,1,64,3,(58,48,22));t.rect(0,3,64,4,(8,8,6));t.rect(31,0,33,31,(12,12,10));t.rect(0,31,64,32,(82,78,48))
@fig(32,32)
def fienile_c(t):
    posa(t,muratura(32,32,1620,[(104,102,88),(88,84,70),(124,122,106)],(4,6),(4,6),.55,.10))
    for i,x in enumerate(range(5,26,4)):legno(t,quad(t,x,0,min(26,x+4),27),np.array((58,50,44) if i%2 else (66,62,60)),1621+i,'y',.12,.06);t.a[:27,x,:3]*=.5
    t.rect(15,0,16,27,(24,24,26))
    for y in(2,22):t.rect(6,y,14,y+1,(40,30,22));t.rect(17,y,25,y+1,(40,30,22));t.a[y+1,6:25,:3]*=.75
    t.rect(17,13,19,15,(24,20,18));t.a[0:27,5,:3]=(28,26,22);t.rect(3,27,29,28,(18,18,18));t.rect(3,28,29,30,(108,106,94));t.rect(0,30,32,32,(14,14,12));torna(t,'4_2',5,.5)
CHIARA=[(112,106,86),(98,92,74),(126,120,100),(86,82,64),(116,104,82),(104,102,90)]
@fig(64,64)
def fienile_d(t):
    posa(t,muratura(64,64,1630,CHIARA,(3,4),(4,8),.48,.12));legno(t,quad(t,0,29,64,34),(34,30,24),1633,'x',.14,.08);t.rect(0,28,64,29,(70,60,44));t.rect(0,34,64,35,(18,16,12));t.a[35,:,:3]*=.6
    t.rect(25,11,40,12,(134,128,110));vetri(t,27,13,38,24,3,2,(104,98,78),(58,56,46),(48,42,32),(138,132,112));torna(t,'4_3',7,.5)
@fig(64,64)
def fienile_e(t):
    posa(t,muratura(64,64,1640,[(98,96,88),(86,84,76),(112,110,102),(78,78,70)],(3,4),(4,8),.58,.10));m=verdi(t,'4_4',.10,1.2,1643,.03)&~quad(t,36,37,50,64)&~quad(t,0,28,64,37)
    legno(t,quad(t,0,30,64,34),(38,26,26),1645,'x',.12,.06);t.rect(0,29,64,30,(66,72,58));t.rect(0,34,64,35,(20,16,14));t.a[35:37,:,:3]*=.65;t.rect(3,36,4,64,(50,52,46))
    vetri(t,12,14,22,24,2,1,(206,210,206),(92,112,116),(96,44,36),(214,214,208));vetri(t,41,14,52,23,2,1,(206,210,206),(92,112,116),(96,44,36),(214,214,208));vetri(t,12,39,22,49,2,1,(206,210,206),(92,112,116),(96,44,36),(214,214,208));t.rect(9,36,25,38,(126,124,114))
    a=quad(t,10,12,24,27)|quad(t,40,12,54,21)|quad(t,9,36,25,51);edera(t,m&~a,1647,((66,82,48),(84,102,62),(52,66,38)),(24,30,20),.6);legno(t,quad(t,38,39,49,64),(92,38,30),1649,'y',.09,.04);t.rect(37,38,50,39,(118,114,104));t.rect(38,39,49,43,(34,20,20));t.rect(37,39,38,64,(40,26,22));t.rect(49,39,50,64,(120,116,106))
    for x in(41,44,47):t.a[43:,x,:3]*=.72
    t.rect(46,53,48,54,(176,150,90));torna(t,'4_4',6,.4)
@fig(28,8)
def fienile_f(t):
    posa(t,muratura(8,28,1650,[(146,94,58),(160,102,60),(128,80,52),(150,86,48)],(2,3),(3,5),.72,.08,0));t.rect(13,0,15,8,(70,42,26));t.rect(19,1,26,3,(58,36,18));t.rect(18,5,28,8,(28,18,6));t.rect(18,4,28,5,(150,96,62));torna(t,'4_5',3,.4)
@fig(32,64)
def pietra(t):
    """whitewashed stone: rough under the lime, grey where it has washed off, grass at the foot"""
    v=1+.03*rumore(64,32,1660,.6)+.045*rilievo(rumore(64,32,1661,1.6))+.025*rumore(64,32,1662,4);posa(t,tinte(t,'4_9',4.)*v[...,None]);b,_,_,_=blocchi(64,32,np.random.default_rng(1663),16,0,1.7);j=(b!=np.roll(b,1,0))|(b!=np.roll(b,1,1));t.a[j,:3]*=.88;q=rumore(64,32,1664,1.)>1.9;t.a[q,:3]*=.84;erbetta(t,1666,8,((96,112,72),(82,98,62),(116,130,90),(70,84,54)),1.2)
@fig(64,64)
def portale(t):
    """the lodge at the churchyard gate: a pediment on two piers, the passage dark behind"""
    s=sagoma(t,'4_16');posa(t,muratura(64,64,1670,[(90,90,82),(80,80,72),(100,100,92),(74,74,64)],(5,6),(7,12),.66,.07));y,x=np.mgrid[:64,:64]
    for X in range(2,63):
        Y=max(0,int(abs(X-31.5)*.52-3.2)) if abs(X-31.5)>8 else 0
        if Y<16:
            for j,k in enumerate((1.45,1.3,1.1,.55)):t.px(X,Y+j,np.array((92,92,84))*k)
    t.rect(1,14,63,16,(120,120,110));t.rect(1,16,63,17,(70,52,42));t.rect(1,17,63,18,(44,42,36));t.rect(15,20,49,63,(66,65,57));m=quad(t,15,20,49,28);t.a[m,:3]=(np.array((66,48,40))*(1+.10*rumore(64,64,1673,.7,2))[...,None])[m];t.rect(15,28,49,29,(38,34,28))
    legno(t,quad(t,15,29,20,64),(82,80,70),1675,'y',.05,.04);t.rect(20,29,21,64,(40,40,34));posa(t,muratura(64,64,1677,[(74,73,64),(68,67,58)],(5,6),(6,9),.80,.05),quad(t,34,29,49,64));t.rect(20,51,33,64,(106,106,98));t.rect(20,51,33,52,(128,128,118));t.rect(33,51,34,64,(48,48,42));t.rect(49,20,50,64,(42,42,36));t.rect(14,20,15,64,(118,118,108))
    for X in range(64):
        if X<18 or X>46:t.a[60+(X*7%3):,X,:3]=np.array((66,64,34))*(1+.2*np.sin(X*2.1))
    torna(t,'4_16',5,.6);t.a[~s]=0;t.a[s,3]=255
@fig(60,64)
def pilastro(t):
    """a sheet of parts: the pillar's stone at the left, the plain slabs, the cap, the iron scroll"""
    s=sagoma(t,'4_17');C=tinte(t,'4_17',.55);l=muratura(64,60,1680,[(80,80,80),(74,74,74),(88,88,88)],(6,8),(10,14),.66,.05,.4,1.10);l=(l@LUMA)/(l@LUMA).mean();v=1+.04*rumore(64,60,1683,.6)+.04*rilievo(rumore(64,60,1684,1.1));x=np.arange(60)[None];g=np.where(x<24,l*v,v);T=tinte(t,'4_17',2.2);C=np.where((x<24)[...,None],T,C);t.a[...,:3]=C*g[...,None];t.a[...,3]=np.where(s,255,0);t.a[:,0,:3]*=1.15;t.a[:,23,:3]*=.7
def siepetta(t,m,seme,T=((60,72,20),(78,90,30),(46,58,14)),buio=(18,22,6)):edera(t,m,seme,T,buio,.62,False)
SABBIA=[(98,86,66),(88,78,58),(110,98,76),(80,72,54),(100,92,76)]
def porta(t,x0,y0,x1,y1):
    t.rect(x0-1,y0-1,x1+1,y1,(52,46,34));t.rect(x0,y0,x1,y1,(162,178,180));t.rect(x0,y0,x0+1,y1,(186,198,198));t.rect(x0+2,y0+2,x1-2,y0+9,(78,92,92));t.rect(x0+3,y0+3,x0+4,y0+8,(126,142,142));t.rect(x0+2,y0+12,x1-2,y1-2,(140,156,158));t.rect(x0+2,y0+12,x1-2,y0+13,(110,126,128));t.rect(x0+2,y0+10,x1-3,y0+11,(44,40,28));t.rect(x0-1,y1,x1+1,y1+1,(124,118,100))
@fig(64,64)
def casa_a(t):
    posa(t,muratura(64,64,1700,SABBIA,(3,4),(4,8),.62,.09));t.rect(0,30,64,31,(58,52,28));t.rect(0,31,64,33,(66,54,24));t.rect(0,33,64,34,(34,30,14));t.a[34:36,:,:3]*=.72;y,x=np.mgrid[:64,:64]
    for y0 in(3,43):porta(t,19 if y0==3 else 18,y0,28 if y0==3 else 27,y0+19)
    for x0,y0 in((38,10),(37,42)):vetri(t,x0,y0,x0+18,y0+12,6,4,(176,192,194),(66,74,70),(60,52,38),(170,182,182))
    for y0,y1 in((25,29),(35,40)):t.rect(1,y0,7,y1,(150,162,160));t.rect(2,y0+1,6,y1-1,(74,74,58))
    t.rect(9,45,14,53,(26,24,12));t.rect(10,46,13,52,(108,104,88));z=.8*rumore(64,64,1704,2.)
    siepetta(t,(x+z*1.6<16)&(y<20+z*2),1705);siepetta(t,(x+z*1.4<7.5)&(y>41+z)&(y<62),1707);t.rect(0,62,64,64,(66,58,28));t.rect(0,0,64,1,(48,44,22));torna(t,'4_18',5,.4)
@fig(64,64)
def casa_b(t):
    b=(53,63,0);t.rect(0,0,64,64,b);w=muratura(64,64,1710,SABBIA,(3,4),(4,8),.62,.09);m=poligono(t,[(32,7),(2,39),(2,64),(62,64),(62,39)]);posa(t,w,m)
    for s in(-1,1):
        for j,c in((0,(98,104,94)),(1,(78,84,76)),(2,(44,44,34))):t.line(32,7+j,32+s*31,40+j,c)
    posa(t,muratura(64,64,1713,[(88,92,82),(78,82,72),(98,100,90)],(4,5),(5,8),.66,.07),quad(t,27,0,36,64));t.rect(27,0,28,64,(112,114,102));t.rect(36,0,38,64,(48,48,32));t.rect(26,8,27,64,(58,58,42))
    t.rect(0,2,13,18,(104,104,92));posa(t,muratura(64,64,1715,[(62,64,44),(50,52,34),(74,74,54)],(3,4),(4,6),.5,.1),quad(t,0,3,11,18));t.rect(43,1,64,17,(112,110,98));vetri(t,44,2,63,15,3,2,(170,186,188),(104,116,112),(80,80,70));z=rumore(64,64,1718,2.);y,x=np.mgrid[:64,:64]
    siepetta(t,(np.hypot((x-49)/12,(y-61)/11)+.10*z<1),1719,((58,72,8),(74,90,16),(46,58,4)),(20,26,0));siepetta(t,(np.hypot((x-25)/4,(y-61)/6)+.1*z<1)&(x<27),1721,((58,66,20),(72,80,30)),(24,26,8));torna(t,'4_19',4,.4)
@fig(64,64)
def casa_tetto(t):posa(t,tegole(64,64,1730,[(56,50,40),(48,44,32),(66,60,48),(42,38,30),(60,50,38)],3,(3,5),.50,.13));muschio(t,quad(t,0,0,64,64),1733,(60,62,32),1.2,.45);torna(t,'4_20',9,.6)
@fig(64,64)
def cottage_a(t):
    t.rect(0,0,64,64,(43,58,0));posa(t,muratura(64,64,1740,[(90,80,56),(80,72,50),(102,92,68),(72,66,46)],(3,4),(4,8),.60,.10),poligono(t,[(32,1),(2,36),(0,37),(0,64),(64,64),(64,37),(61,36)]))
    for s in(-1,1):
        for j,c in((0,(84,98,96)),(1,(66,80,78)),(2,(38,38,26))):t.line(32,0+j,32+s*31,36+j,c)
    t.rect(0,36,64,37,(56,56,30));t.a[37,:,:3]*=.75;vetri(t,27,11,37,23,2,2,(72,72,52),(82,92,88),(36,34,20),(104,96,72));vetri(t,26,39,37,50,2,1,(70,92,96),(28,30,22),(44,42,26),(104,96,72))
    t.rect(9,42,21,44,(42,44,18));t.rect(10,44,11,60,(108,98,74));t.rect(20,44,21,60,(50,44,30));m=quad(t,11,44,20,62);t.a[m,:3]*=.86;t.a[44,11:20,:3]*=.6;y,x=np.mgrid[:64,:64];z=rumore(64,64,1745,1.8)
    siepetta(t,((np.hypot((x-24)/11,(y-63)/9)+.12*z<1)|(np.hypot((x-46)/13,(y-63)/13)+.12*z<1)),1747,((54,66,20),(70,84,30),(42,52,14)),(16,20,4));torna(t,'4_22',4,.4)
@fig(64,64)
def cottage_b(t):
    posa(t,muratura(64,64,1750,[(104,100,94),(92,88,82),(116,112,106),(84,82,76)],(3,4),(4,8),.62,.09));posa(t,tegole(64,64,1751,[(76,78,80),(66,68,70),(88,90,94),(58,60,60),(80,76,72)],4,(3,6),.52,.12),quad(t,0,0,64,33));muschio(t,quad(t,0,0,64,32),1753,(74,78,52),1.3,.4)
    t.rect(0,33,64,34,(92,94,104));t.rect(0,34,64,35,(66,66,74));t.rect(0,35,64,37,(18,18,14));t.a[37:39,:,:3]*=.66;vetri(t,13,38,23,46,2,1,(52,50,40),(44,46,44),(18,18,10),(126,122,114));vetri(t,47,38,58,51,2,2,(48,48,40),(92,96,100),(18,18,10),(128,124,118));y,x=np.mgrid[:64,:64];z=rumore(64,64,1756,1.8)
    siepetta(t,((np.hypot((x-13)/12,(y-63)/10)+.12*z<1)|(np.hypot((x-33)/12,(y-63)/12)+.12*z<1)|(np.hypot((x-52)/8,(y-63)/9)+.12*z<1)),1757,((56,72,36),(74,92,50),(44,56,26)),(16,20,8));torna(t,'4_23',5,.4)
# ---- the small things
@fig(32,32)
def pecora(t):
    """a ewe: curled fleece, a bare muzzle, thin legs"""
    n='4_24';m=sagoma(t,n);C=tinte(t,n,.9);v=1+.10*rilievo(rumore(32,32,1802,.75))+.05*rumore(32,32,1801,1.5);t.a[...,:3]=C*v[...,None];t.a[...,3]=np.where(m,255,0);y,x=np.mgrid[:32,:32]
    su=m&~np.roll(m,1,0);giu=m&~np.roll(m,-1,0);t.a[su,:3]*=1.14;t.a[giu,:3]*=.72;t.a[4,4,:3]=(28,20,14);t.a[7,1,:3]=(60,40,32);t.a[8,1,:3]=(44,28,22);q=m&(y>=30);t.a[q,:3]=(46,34,24)
@fig(32,32)
def lampione(t):
    """dark green iron and the frosted glass"""
    C=tinte(t,'4_27',1.0);posa(t,C*(1+.06*rumore(32,32,1810,.6))[...,None]);y,x=np.mgrid[:32,:32]+.5;u=(y-8)/21;l,r_=12.2+2.8*u,29.2-2.8*u;m=(y>8)&(y<29)&(x>l)&(x<r_);t.a[m,:3]=(np.array((58,80,74))*(1.28-.42*u+.16*np.exp(-((x-l-3.5)/1.6)**2))[...,None])[m];o=(y>7)&(y<30)&(x>l-1.3)&(x<r_+1.3)&~m;t.a[o,:3]=(10,20,16);t.a[int(8),13:29,:3]=(96,116,106)
    t.rect(0,14,9,28,(4,6,14))
    for X in(2,4,6):t.rect(X,16,X+1,26,(46,56,60))
    for y0,c in((7,(56,72,64)),(10,(20,30,26)),(11,(50,64,60)),(28,(48,66,60)),(0,(52,64,52)),(1,(34,46,40))):t.rect(0,y0,32 if y0<2 else 10,y0+1,c)
@fig(64,64)
def tavolo(t):
    n='4_28';s=sagoma(t,n);C=tinte(t,n,2.5);y,x=np.mgrid[:64,:64];top=y<32;g=np.where(top,rumore(64,64,1820,.45,3.5),rumore(64,64,1821,3.5,.45));k=1+.11*g+.05*rumore(64,64,1822,.6);k*=np.where(top&np.isin(y,(7,15,23)),.42,1)*np.where(top&np.isin(y,(8,16,24)),1.2,1);k*=np.where(~top&np.isin(x,(23,29,35)),.55,1);t.a[...,:3]=C*k[...,None];t.a[...,3]=np.where(s,255,0);su=s&~np.roll(s,1,0);t.a[su,:3]*=1.25;giu=s&~np.roll(s,-1,0);t.a[giu,:3]*=.65
    for X in(4,29):
        for Y in(3,11,19,27):
            if s[Y,X]:t.a[Y,X,:3]=(30,26,20)
