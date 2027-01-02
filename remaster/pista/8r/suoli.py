"""suoli.py: the grounds of the United Kingdom: deep green pasture, the red-brown shale track, the old grey-green lane, their verges, ditches, fields, gravel yards, the ford, the birch steps.
The disc's own picture is only measured (blurred): which ground lies where in a cell, and its broad light. Every blade, chip and crack is ours."""
from comune import *
def REF(n):return np.array(Image.open(Q+n+'.png').convert('RGB')).astype(float)
def sfuma(r,s,gira):
    """blur; gira: 'xy' wraps on 4 sides, 'y' only along the road, '' nowhere"""
    if gira=='xy':return morbido(r,s)
    p=int(4*s+2);m=('wrap' if gira=='y' else 'edge')
    q=np.pad(r,((p,p),(0,0))+((0,0),)*(r.ndim-2),mode=m);q=np.pad(q,((0,0),(p,p))+((0,0),)*(r.ndim-2),mode='edge');return morbido(q,s)[p:-p,p:-p]
def dentro(r,m,s,gira):
    """the broad colour of the dots of m only, spread over the whole cell: the edge between two grounds stays sharp"""
    m=m.astype(float);w=sfuma(m,s,gira);l=sfuma(m,s*4,gira);f=lambda z,k:np.dstack([sfuma(r[...,i]*m,z,gira) for i in range(3)])/np.maximum(k,1e-3)[...,None]
    k=np.clip(w/.12,0,1)[...,None];return f(s,w)*k+f(s*4,l)*(1-k)
def erba(C,seme,vivo=1.,alto=1.):
    """pasture from above over the broad colour C: blades in clumps, lit tips, dark hollows between, a few yellower and a few bluer"""
    h,w=C.shape[:2];z=rumore(h,w,seme,1.5*alto,1.25);f=rumore(h,w,seme+1,.80,.50);g=rumore(h,w,seme+2,3.4);r=rilievo(morbido(z+.7*f,.45));v=vivo*(.085*z+.085*f+.05*g+.060*np.clip(r,-2.2,2.2));t=np.clip(rumore(h,w,seme+3,1.3)*.7+rumore(h,w,seme+4,4)*.6,-2,2)[...,None]
    a=C*(1+np.clip(v,-.42,.55))[...,None]*(1+t*np.array((.055,-.005,.10)));q=np.clip((v-.10)*3,0,.8)[...,None];a=a*(1-q)+C*np.array((1.42,1.34,2.2))*q;a=a+q*np.array((0,0,3.));q=np.clip((-v-.09)*3.2,0,.75)[...,None];return a*(1-q)+C*np.array((.52,.62,.5))*q
def steli(a,dove,n,seme,gira,alto=(2,5),luce=1.35):
    """single tufts standing out of the pasture; near an edge they lean over it"""
    h,w=a.shape[:2];r=np.random.default_rng(seme);base=a.copy()
    for x,y in sorted(zip(r.uniform(0,w,n),r.uniform(0,h,n)),key=lambda p:p[1]):
        X,Y=int(x),int(y);k=r.random(4)
        if k[0]>dove[Y,X]:continue
        c=base[Y,X]*(1+.35*(k[1]-.4));m=2+int(k[2]*3);l0=r.uniform(*alto);s=r.normal()*.35
        def pt(yy,xx,c_):
            if 'x' in gira:xx%=w
            if gira:yy%=h
            if 0<=xx<w and 0<=yy<h:a[yy,xx]=c_
        for i in range(m):
            b=i-(m-1)/2;l=l0*r.uniform(.5,1.1)
            for j in range(int(l)+1):pt(Y-j,int(round(x+b*.8+(s+b*.3)*j*.5)),c*(.62+(luce-.62)*j/max(1,l)))
        for i in range(m):pt(Y+1,X+i-m//2+1,base[Y,X]*.74)
def nuda(C,seme,grana=.045,pietre=300,r1=1.5,forte=.8,dove=None,scaglie=False):
    """bare ground over C: grain, soft stains, small stones pressed in, each a lighter or darker shade of its own place"""
    h,w=C.shape[:2];v=1+grana*rumore(h,w,seme,.6)+.8*grana*rilievo(rumore(h,w,seme+1,1.1))+.5*grana*rumore(h,w,seme+2,4);a=C*v[...,None];b=a.copy();r=np.random.default_rng(seme+3)
    for _ in range(pietre):
        x,y=r.uniform(0,w),r.uniform(0,h);R=.5+(r1-.5)*r.random()**2.5;X,Y=int(x),int(y);kk=r.random(3)
        if dove is not None and kk[0]>dove[Y,X]:continue
        c=C[Y,X]*(1+.5*(kk[1]-.42));c=c*((1.10,1.0,.92) if kk[2]<.3 else (.95,1.,1.10) if kk[2]>.7 else (1,1,1));m=int(R+1.5);sch=r.uniform(.45,.75) if scaglie else r.uniform(.7,1);t=r.uniform(-.7,.7);o=max(.7,R*.6)
        for j in range(-m,m+1):
            for i in range(-m,m+1):
                q=lambda i,j:np.hypot(i*np.cos(t)+j*np.sin(t),(j*np.cos(t)-i*np.sin(t))/sch)<=R
                if q(i-o,j-o) and not q(i,j):a[(Y+j)%h,(X+i)%w]*=.80
                if q(i,j):a[(Y+j)%h,(X+i)%w]=c*np.clip(1-.15*(i+j)/R,.78,1.2)
    return b+forte*(a-b)
def riporta(a,ref,s=2.4,quanto=.85,gira='y'):
    """the broad colour of the cell goes back to the disc's"""
    k=a.shape[0]//ref.shape[0]
    for i in range(3):
        t=sfuma(ref[...,i],s,gira);t=grande(t) if k==2 else t;o=sfuma(a[...,i],s*k,gira);a[...,i]=np.clip(a[...,i]*(1+quanto*(np.clip((t+2)/np.maximum(o+2,1),.5,1.8)-1)),0,255)
    return a
def g2(C):return np.dstack([grande(C[...,i]) for i in range(3)])
def prato(ref):
    C=g2(morbido(ref,4.));m=C.mean((0,1));C=m+(C-m)*.55;a=erba(C,100,1.,1.25);d=np.clip(.30+.22*rumore(128,128,109,7),0,1);steli(a,d,900,110,'xy',(2,5));return riporta(a,ref,7.,.5,'xy')
def strada(ref,nome):
    """a road, 128 dots = 10 m: its bands along v are the disc's, even all the way; the car's wheels show each dot large, so the grain is fine and soft: nothing the eye can count"""
    n=128;b=sfuma(ref.mean(0)[None].repeat(64,0),1.0,'y');g=morbido(ref-ref.mean(0)[None],7.);C=g2(b+.35*g);R=lambda i,s,u=None:rumore(n,n,i,s,u)
    if nome=='fango':
        C=C*(1+.030*R(200,3.,2.)+.030*R(201,11,2.2))[...,None]+R(202,6,3)[...,None]*np.array((2.4,0,-1.6));p=nuda(C,203,.040,1500,2.1,.80,np.clip(.55+.35*R(204,6,3),.1,1),True)
        for y0,x0,l,s in((20,34,46,.03),(70,58,60,-.02),(98,22,40,.02),(110,84,50,.01)):                                   # faint ruts, wrapping
            for j in range(l):q=np.sin(np.pi*j/l);x=int(x0+s*j+1.2*np.sin(j*.13));p[(y0+j)%n,x%n]*=1-.12*q;p[(y0+j)%n,(x+1)%n]*=1-.07*q;p[(y0+j)%n,(x-1)%n]*=1+.05*q
        return morbido(p,.40)
    C=C*(1+.022*R(220,9,3)+.018*R(221,3))[...,None];p=nuda(C,223,.042,1700,1.15,.75)
    r=np.random.default_rng(229)
    for y0,x0,l in((8,70,40),(52,24,34),(88,98,36),(100,50,22)):                                                          # hairline cracks, moss in them near the edge
        x=float(x0)
        for j in range(l):x+=r.normal()*.55;q=.20*np.sin(np.pi*j/l);p[(y0+j)%n,int(x)%n]*=1-q;p[(y0+j)%n,(int(x)+1)%n]*=1+q*.35
    y,x=np.mgrid[:n,:n];m=np.clip((9-x+2.5*R(230,2.2))/5,0,1)*np.clip(.35+.4*R(231,2.5),0,1);p=p*(1-.40*m[...,None])+np.array((66,74,32.))*.40*m[...,None];return morbido(p,.36)
def verde(ref):return (ref[...,1]-ref[...,2])/np.maximum(ref[...,0]+ref[...,1],1)
def misto(ref,seme,gira='y',s=1.5,pietre=260,quanto=.85,ciuffi=120,scaglie=False,grana=.05):
    """a cell of two grounds: grass where the disc's is green, bare ground elsewhere; the grass hangs over the edge and shades it"""
    h,w=ref.shape[:2];q=verde(np.dstack([sfuma(ref[...,i],.55,gira) for i in range(3)]))+.035*rumore(h,w,seme+9,1.);e=q>.27;e=np.where(ref.sum(2)<48,False,e);G=dentro(ref,e,2.4,gira) if e.any() else ref;B=dentro(ref,~e,s,gira) if (~e).any() else ref
    b=nuda(B,seme+1,grana,pietre,1.5,.8 if grana>.04 else .55,None,scaglie);g=erba(G,seme+20,.85,.68);a=np.where(e[...,None],g,b)
    su=lambda m,j,i:np.roll(np.roll(m,j,0),i,1)
    o=(~e)&(su(e,1,0)|su(e,1,1)|su(e,0,1)|su(e,0,-1));o[0]=o[-1]=False if not gira else o[0];a[o]*=.80
    steli(a,np.where(e,.42,0)+.4*(e&~(su(e,0,-1)&su(e,0,1)&su(e,1,0)&su(e,-1,0))),ciuffi*w//64,seme+40,gira,(2,4.6));return riporta(a,ref,2.6,quanto,gira)
def campo(ref,seme,spighe):
    C=morbido(ref,5.);a=erba(C,seme,.62 if spighe is None else .55,1.1);r=np.random.default_rng(seme+8)
    for _ in range(420 if spighe else 260):
        x,y=r.integers(0,64,2);k=r.random()
        if spighe:                                                                                                       # barley: an ear, its beard, its shadow
            c=np.array(spighe)*(.84+.30*k);a[y,x]=c;a[(y-1)%64,x]=c*1.06;a[(y+1)%64,(x+1)%64]*=.80
        else:a[y,x]=C[y,x]*((1.22,1.16,1.25) if k<.5 else (.72,.86,.55));a[(y-1)%64,x]=C[y,x]*((1.14,1.14,1.1) if k<.5 else (.8,.95,.6))
    return riporta(a,ref,7.,.6,'xy')
def acqua(ref):
    """the ford: shallow water over stones: long ripples, broken glints, the bed showing through"""
    C=morbido(ref,6.);z=rumore(64,64,300,.75,2.3)+.6*rumore(64,64,301,.55,1.1);r=rilievo(z);f=rumore(64,64,302,1.8)
    a=C*(1+.03*z+.03*np.clip(r,-2,2)+.035*f)[...,None]+rumore(64,64,303,3)[...,None]*np.array((2.4,.4,-1.8));q=np.clip((z-1.7)*1.1,0,1)[...,None]*.20;a=a*(1-q)+np.array((132,150,150.))*q;q=np.clip((-z-1.4)*1.1,0,1)[...,None]*.20;return riporta(a*(1-q)+np.array((40,54,46.))*q,ref,7.,.8,'xy')
def cima_muro(ref):
    """the top of the village wall: flat stones laid side by side, worn pale in the middle, moss in the joints; it runs along v"""
    r=np.random.default_rng(310);C=np.repeat(sfuma(ref.mean(0)[None].repeat(64,0),1.6,'y')[:1],64,0);a=C.copy();q=rumore(64,64,311,2.5)*.8;L=np.cumsum(r.uniform(4.4,7.4,20));L=L[:np.searchsorted(L,64)+1]*64/L[np.searchsorted(L,64)];y0=0
    for y1 in L:
        t=sorted(r.uniform(12,52,int(r.integers(1,3))));b=[0,*t,64]
        for x0,x1 in zip(b,b[1:]):
            k=r.uniform(.86,1.13);c=np.array((1+r.uniform(-.03,.05),1,1+r.uniform(-.06,.05)))
            for y in range(int(y0),int(y1)):
                for x in range(int(x0),int(x1)):
                    Y,X=y,x;u,v=y-int(y0),int(y1)-1-y;s=x-int(x0) if x0 else 9;kk=k*(1.08 if u==0 else .72 if v==0 else 1)*(.78 if s==0 else 1.05 if s==1 else 1);a[int(Y+q[Y,X])%64,X]=C[Y,X]*c*kk
        y0=y1
    a*=(1+.055*rumore(64,64,312,.6)+.05*rilievo(rumore(64,64,313,1.))+.04*rumore(64,64,314,3))[...,None];m=np.clip((rumore(64,64,315,1.6)-.9)*1.2,0,.6)[...,None];a=a*(1-m)+np.array((82,94,56.))*m;m=(rumore(64,64,316,.9)>2.1);a[m]=a[m]*.5+np.array((150,154,138))*.5;return riporta(a,np.repeat(ref.mean(0)[None],64,0),2.,.7,'y')
def gradini(ref):
    """three steps: a birch log on each, white bark with its dark marks, round light; the shaded riser under it; grass between"""
    C=liscio(ref,.8);a=erba(np.broadcast_to(np.array((52,62,10.)),(64,64,3)).copy(),330,1.1);r=np.random.default_rng(331)
    for n,(y0,y1,y2) in enumerate(((2,15,19),(24,37,41),(46,59,64))):
        o=np.clip(liscio(ref[y0:y2],.7)@LUMA/150,.55,1.12)
        for y in range(y0,y2):
            for x in range(64):
                yy=y+int(round(.6*np.sin(x*.13+n*2)))
                if y<y1:u=(y-y0)/(y1-y0);k=(.80+.30*np.sin(np.pi*min(1,u*1.05+.12)))*(1.0 if u<.85 else .82);c=np.array((186,184,172.))*k*(.45+.55*o[y-y0,x])
                else:c=np.array((104,104,98.))*(1.05-.09*(y-y1))*(.92 if (x+n*9)%23 else .6)
                if 0<=yy<64:a[yy,x]=c*(1+.035*r.normal())
        for _ in range(15):                                                                                               # bark marks, short and across the log
            x=int(r.integers(1,62));y=int(r.integers(y0+1,y1-3));l=int(r.integers(2,5));a[y:min(y+l,y1),x]*=.50;a[y:min(y+l,y1),x+1]*=.86
        for _ in range(1):x=int(r.integers(3,56));y=int(r.integers(y0+3,y1-3));a[y:y+2,x:x+int(r.integers(3,7))]=np.array((112,98,84.))*r.uniform(.8,1.1)
        for _ in range(22):x=int(r.integers(0,64));l=int(r.integers(1,4));a[max(0,y0-1):y0-1+l,x]=np.array((66,82,18.))*r.uniform(.7,1.3)
    return riporta(a,ref,3.,.7,'')
TAGLI={'bordo_fango':(400,'y',1.5,240),'bordo_asfalto':(400,'y',1.5,240),'incrocio':(430,'',1.6,260),'viottolo':(440,'x',1.6,300),'bordo_misto':(460,'',1.6,300),'fosso_a':(500,'y',1.2,60),'fosso_b':(510,'y',1.2,120),'fosso_c':(520,'y',1.2,120),'fosso_d':(520,'y',1.2,120),
 'cortile_a':(540,'',1.1,330),'cortile_b':(560,'y',1.1,330),'cortile_c':(580,'',1.1,330),'fango_asfalto':(600,'',1.5,420),'asfalto_fango':(620,'y',.8,420)}
def cella(ref,nome,w,h):
    ref_=liscio(ref,2.5)
    if nome=='prato':a=prato(ref)
    elif nome in('fango','asfalto'):a=strada(ref,nome)
    elif nome=='campo_a':a=campo(ref,340,None)
    elif nome=='campo_b':a=campo(ref,360,(118,105,32))
    elif nome=='guado':a=acqua(ref)
    elif nome=='muro_cima':a=cima_muro(ref)
    elif nome=='gradini':a=gradini(ref)
    else:
        s,g,b,p=TAGLI[nome]
        if g=='x':a=misto(ref.transpose(1,0,2),s,'y',b,p).transpose(1,0,2)
        else:a=misto(ref,s,g,b,p,scaglie=nome in('bordo_fango','fango_asfalto','bordo_misto'),grana=.03 if nome[:7]=='cortile' else .05)
    if nome in('cortile_a','cortile_c'):                                                                                  # the marks of the tyres, two and two, bending in from the lane
        for x0,y0,x1,y1 in((14,7,31,50),(47,12,56,42)):
            for t in np.arange(0,1,.006):
                x=x0+(x1-x0)*t**.85+1.2*np.sin(t*3);y=y0+(y1-y0)*t;q=.34*np.sin(np.pi*min(1,t*1.02))**.6
                for i,f in((0,1),(1,.7),(4,.45)):Y,X=int(y),int(x)+i;a[Y,X]=ref_[Y,X]*(1-q*f*(.75 if Y%3==0 else 1))
    a=np.clip(a,2,250);return np.dstack([a,np.full(a.shape[:2],255.)])
