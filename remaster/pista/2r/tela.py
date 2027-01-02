"""brushes: everything on the dot, no smoothing. A picture is an RGBA array; colours are (r,g,b)."""
import numpy as np
from PIL import Image,ImageDraw
import zlib
N3,N2,N1,N0=(252,253,255),(216,226,238),(164,182,208),(96,114,148)      # snow: lit, soft, shade, deep
BUIO=(44,50,66)
_O=[(2,0),(6,0),(8,2),(8,12),(6,14),(2,14),(0,12),(0,2),(2,0)]
LETTERE={'N':(8,[[(0,0),(0,14)],[(8,0),(8,14)],[(0,1),(8,13)]]),'O':(8,[_O]),'0':(8,[_O]),'Ö':(8,[_O,[(1.5,-4),(2,-4)],[(6,-4),(6.5,-4)]]),
 'R':(8,[[(0,0),(0,14)],[(0,0),(6,0),(8,2),(8,5),(6,7),(0,7)],[(4,7),(8,14)]]),'D':(8,[[(0,0),(0,14)],[(0,0),(5,0),(8,3),(8,11),(5,14),(0,14)]]),
 'A':(8,[[(0,14),(0,4),(4,0),(8,4),(8,14)],[(0,9),(8,9)]]),'L':(7,[[(0,0),(0,14)],[(0,14),(7,14)]]),'Y':(8,[[(0,0),(4,6.5),(8,0)],[(4,6.5),(4,14)]]),
 'M':(10,[[(0,0),(0,14)],[(10,0),(10,14)],[(0,0),(5,8),(10,0)]]),'I':(0,[[(0,0),(0,14)]]),'1':(4,[[(4,0),(4,14)],[(0,3.5),(4,0)]]),
 '5':(8,[[(8,0),(0,0)],[(0,0),(0,6)],[(0,6),(6,6),(8,8),(8,12),(6,14),(0,14)]]),'3':(8,[[(0,0),(6,0),(8,2),(8,5),(6,7),(8,9),(8,12),(6,14),(0,14)],[(2,7),(6,7)]]),
 'S':(8,[[(8,1),(6,0),(2,0),(0,2),(0,5),(2,7),(6,7),(8,9),(8,12),(6,14),(2,14),(0,13)]]),'K':(8,[[(0,0),(0,14)],[(8,0),(1,7.5),(8,14)]]),
 'G':(8,[[(8,2),(6,0),(2,0),(0,2),(0,12),(2,14),(6,14),(8,12),(8,8)],[(4.5,8),(8,8)]]),'B':(8,[[(0,0),(0,14)],[(0,0),(6,0),(8,2),(8,5),(6,7),(8,9),(8,12),(6,14),(0,14)],[(0,7),(6,7)]]),
 'J':(7,[[(7,0),(7,12),(5,14),(2,14),(0,12)]]),'C':(8,[[(8,2),(6,0),(2,0),(0,2),(0,12),(2,14),(6,14),(8,12)]])}
class Tela:
    def __init__(s,nome,w,h,c=None):
        s.w,s.h=w,h;s.a=np.zeros((h,w,4),float);s.r=np.random.default_rng(zlib.crc32(nome.encode()))
        if c is not None:s.rect(0,0,w,h,c)
    def rect(s,x0,y0,x1,y1,c):
        s.a[max(0,y0):max(0,y1),max(0,x0):max(0,x1)]=(*c,255);return s
    def px(s,x,y,c):
        if 0<=x<s.w and 0<=y<s.h:s.a[y,x]=(*c,255)
    def poly(s,p,c):
        m=Image.new('L',(s.w,s.h));ImageDraw.Draw(m).polygon([tuple(q) for q in p],fill=255);s.a[np.array(m)>0]=(*c,255)
    def line(s,x0,y0,x1,y1,c,w=1):
        m=Image.new('L',(s.w,s.h));ImageDraw.Draw(m).line((x0,y0,x1,y1),fill=255,width=w);s.a[np.array(m)>0]=(*c,255)
    def ell(s,x0,y0,x1,y1,c):
        yy,xx=np.mgrid[:s.h,:s.w]+.5;m=((xx-(x0+x1)/2)/((x1-x0)/2))**2+((yy-(y0+y1)/2)/((y1-y0)/2))**2<=1;s.a[m]=(*c,255)
    def mul(s,x0,y0,x1,y1,k):
        s.a[y0:y1,x0:x1,:3]*=k
    def assi_v(s,x0,y0,x1,y1,c,passo=4,fuga=.42,luce=1.16,var=.10,vecchio=.0):
        """standing boards: each its own tone, a dark joint, a lit edge beside it"""
        x=x0
        while x<x1:
            k=1+s.r.uniform(-var,var);e=min(x+passo,x1);s.rect(x,y0,e,y1,np.array(c)*k)
            if vecchio:
                for _ in range(int((y1-y0)*vecchio)):
                    xx=s.r.integers(x,e);yy=s.r.integers(y0,y1);n=s.r.integers(3,9);s.rect(xx,yy,xx+1,min(yy+n,y1),np.array(c)*k*s.r.choice([.78,1.2]))
            s.rect(x,y0,x+1,y1,np.array(c)*fuga)
            if passo>3 and x+1<x1:s.rect(x+1,y0,x+2,y1,np.array(c)*k*luce)
            x+=passo
    def assi_o(s,x0,y0,x1,y1,c,passo=4,fuga=.5,luce=1.15,var=.07,giunti=1):
        y=y0
        while y<y1:
            k=1+s.r.uniform(-var,var);e=min(y+passo,y1);s.rect(x0,y,x1,e,np.array(c)*k);s.rect(x0,y,x1,y+1,np.array(c)*k*luce)
            if e-y==passo:s.rect(x0,e-1,x1,e,np.array(c)*fuga)
            for _ in range(giunti):
                x=s.r.integers(x0,x1);s.rect(x,y,x+1,e-1,np.array(c)*k*.72)
            y+=passo
    def neve_sopra(s,x0,x1,y,alto=3,c=(N3,N2,N1)):
        """snow lying on an edge at row y: rounded top, soft underside, one row of shade below"""
        t=0
        for x in range(x0,x1):
            if s.r.random()<.35:t=int(np.clip(t+s.r.integers(-1,2),0,1))
            d=min(x-x0,x1-1-x);a=max(1,alto-t-(1 if d==0 and alto>1 else 0))
            for j in range(a):s.px(x,y-1-j,c[0] if j>0 or a==1 else c[1])
    def ombra(s,x0,x1,y,n=2,k=(.45,.7)):
        for j in range(n):s.a[y+j,x0:x1,:3]*=k[min(j,len(k)-1)]
    def ghiaccioli(s,x0,x1,y,lungo=5,ogni=4):
        x=x0+s.r.integers(0,3)
        while x<x1:
            n=int(s.r.integers(2,lungo+1))
            for j in range(n):s.px(x,y+j,(N3 if j<n-1 else N2))
            x+=int(s.r.integers(2,ogni+2))
    def piede(s,x0,x1,alto=5,c=(N3,N2,N1)):
        """snow drifted against the foot of a wall, uneven"""
        p=s.r.uniform(0,6.28,3)
        for x in range(x0,x1):
            a=alto*(.62+.24*np.sin(x*.21+p[0])+.16*np.sin(x*.55+p[1]));a=max(1,int(round(a)))
            for j in range(a):s.px(x,s.h-1-j,c[0] if j>=a-2 else c[1] if j>=a-4 else c[2])
    def finestra(s,x,y,w,h,tel=(236,238,234),vetro=(26,36,50),luce=False,oriz=1,vert=1,neve=2,ombra=True):
        """window: white frame, dark glass with one slanted gleam (or a lamp behind), bars, snow on the sill"""
        s.rect(x-1,y-1,x+w+1,y+h+1,np.array(tel)*.36)
        s.rect(x,y,x+w,y+h,tel)
        gx0,gy0,gx1,gy1=x+1,y+1,x+w-1,y+h-1;L=(255,196,92)
        s.rect(gx0,gy0,gx1,gy1,L if luce else vetro)
        if luce:
            s.rect(gx0,gy0,gx1,gy0+1,(168,100,40));s.rect(gx0,gy1-max(1,(gy1-gy0)//3),gx1,gy1,(214,136,52))
        else:
            for yy in range(gy0,gy1):
                for xx in range(gx0,gx1):
                    q=(xx-gx0)*1.0+(yy-gy0)*.8;d=(gx1-gx0)*.9
                    if d*.75<=q<d*1.15:s.px(xx,yy,(110,142,168))
                    elif q>d*1.9:s.px(xx,yy,(14,18,28))
        for i in range(1,vert+1):s.rect(x+round(w*i/(vert+1)),gy0,x+round(w*i/(vert+1))+1,gy1,tel)
        for i in range(1,oriz+1):s.rect(gx0,y+round(h*i/(oriz+1)),gx1,y+round(h*i/(oriz+1))+1,tel)
        if neve:
            s.rect(x-1,y+h-1,x+w+1,y+h+neve-1,N3);s.rect(x-1,y+h+neve-1,x+w+1,y+h+neve,BUIO)
    def scritta(s,t,x0,y0,x1,y1,c,stretto=False,ombra=None,soglia=118):
        """our own letters (LETTERE: strokes of a square pen on a 10x14 grid) cut to fit the box exactly, hard edges"""
        K=16;pen=2.6 if stretto else 3.2;W=0;P=[]
        for ch in t:
            w,L=(6,[]) if ch==' ' else LETTERE[ch];P.append((W,L));W+=w+pen+(1.6 if stretto else 1.3)
        W-=1.6 if stretto else 1.3;H=14+pen+(4 if 'Ö' in t else 0);up=H-14-pen/2;m=Image.new('L',(int(W*K),int(H*K)));d=ImageDraw.Draw(m)
        for ox,L in P:
            for l in L:
                q=[((ox+pen/2+x)*K,(up+y)*K) for x,y in l];d.line(q,fill=255,width=int(pen*K));r=pen*K/2
                for x,y in q:d.rectangle((x-r,y-r,x+r,y+r),fill=255) if len(l)==2 and (l[0][0]==l[1][0] or l[0][1]==l[1][1]) else d.ellipse((x-r,y-r,x+r,y+r),fill=255)
        m=np.array(m.resize((x1-x0,y1-y0),Image.BOX))>soglia
        for o,k in ((1,ombra),(0,c)):
            if k is None:continue
            for yy,xx in zip(*np.nonzero(m)):s.px(x0+xx+o,y0+yy+o,k)
    def rgba(s):
        o=np.clip(np.rint(s.a),0,255).astype(np.uint8);o[...,3]=np.where(o[...,3]>127,255,0);return o
# ---------------------------------------------------------------- added for Greece (pista/3r); nothing above changes
_U=[(0,0),(0,12),(2,14),(6,14),(8,12),(8,0)]
LETTERE.update({'E':(7,[[(7,0),(0,0)],[(0,0),(0,14)],[(0,14),(7,14)],[(0,7),(6,7)]]),'T':(8,[[(0,0),(8,0)],[(4,0),(4,14)]]),'H':(8,[[(0,0),(0,14)],[(8,0),(8,14)],[(0,7),(8,7)]]),
 'P':(8,[[(0,0),(0,14)],[(0,0),(6,0),(8,2),(8,5),(6,7),(0,7)]]),'U':(8,[_U]),'V':(8,[[(0,0),(4,14),(8,0)]]),'F':(7,[[(7,0),(0,0)],[(0,0),(0,14)],[(0,7),(6,7)]]),
 '2':(8,[[(0,2),(2,0),(6,0),(8,2),(8,5),(0,14)],[(0,14),(8,14)]]),'4':(8,[[(6,14),(6,0),(0,9)],[(0,9),(8,9)]]),'7':(8,[[(0,0),(8,0)],[(8,0),(3,14)]])})
def morbido(a,s,sx=None):
    """gaussian that wraps round the picture's edges; s down, sx across"""
    sx=s if sx is None else sx;f=np.fft.fft2(a,axes=(0,1));h,w=a.shape[:2];y,x=np.fft.fftfreq(h)[:,None],np.fft.fftfreq(w)[None]
    g=np.exp(-2*np.pi**2*(s*s*y*y+sx*sx*x*x));return np.real(np.fft.ifft2(f*(g[...,None] if a.ndim==3 else g),axes=(0,1)))
def rumore(h,w,seme,s,sx=None):
    """noise of one size, mean 0, spread 1, that wraps"""
    z=morbido(np.random.default_rng(seme).normal(size=(h,w)),s,sx);return (z-z.mean())/z.std()
def rilievo(z):
    """a height seen with the light from the upper left, spread 1"""
    d=z-np.roll(np.roll(z,1,0),1,1);return d/d.std()
def ciottoli(a,r,n,r0,r1,tinte,dove=None,ombra=.62,forte=.34):
    """n irregular stones on the picture a (h,w,3 floats), wrapping: each its own tone, lit from the upper left, a shadow at the lower right.
    dove = 0-1 map: the chance that a stone stays"""
    h,w=a.shape[:2];tinte=np.array(tinte,float)
    for _ in range(n):
        cx,cy=r.uniform(0,w),r.uniform(0,h);q=r.random();ra=r0+(r1-r0)*q**3;t=r.uniform(0,3.14);sch=r.uniform(.55,.95);f=r.uniform(0,6.28,2);k=r.random();c=tinte[r.integers(len(tinte))]*r.uniform(.88,1.1)
        if dove is not None and k>dove[int(cy)%h,int(cx)%w]:continue
        m=int(ra*1.8+2);y,x=np.mgrid[int(cy)-m:int(cy)+m+1,int(cx)-m:int(cx)+m+1];dx,dy=x+.5-cx,y+.5-cy
        def dentro(dx,dy):
            u,v=dx*np.cos(t)+dy*np.sin(t),(dy*np.cos(t)-dx*np.sin(t))/sch;g=np.arctan2(v,u);return np.hypot(u,v)/ra*(1+.13*np.sin(3*g+f[0])+.08*np.sin(5*g+f[1]))
        o=max(.7,ra*.45);s=dentro(dx-o,dy-o)<1;a[y[s]%h,x[s]%w]*=ombra
        s=dentro(dx,dy)<1;a[y[s]%h,x[s]%w]=c*np.clip(1-forte*(dx+dy)[s,None]/ra,.6,1.2)
def blocchi(h,w,r,n,angolo=0.,lungo=1.):
    """broken blocks that wrap: which block each dot is in, how far from the crack (0 = in it), and where it lies inside the block (dx,dy)"""
    p=np.stack([r.uniform(0,w,n),r.uniform(0,h,n)],1);y,x=np.mgrid[:h,:w]+.5;c,s=np.cos(angolo),np.sin(angolo)
    dx=(x[...,None]-p[:,0]+w/2)%w-w/2;dy=(y[...,None]-p[:,1]+h/2)%h-h/2;d=np.hypot((dx*c+dy*s)/lungo,(dy*c-dx*s));i=np.argsort(d,2)[...,:2]
    g=lambda q,k:np.take_along_axis(q,i[...,k:k+1],2)[...,0];return i[...,0],g(d,1)-g(d,0),g(dx,0),g(dy,0)
# ---------------------------------------------------------------- added for Australia (pista/4r): what Greece already used and both need (pista/3r still holds its own copies); nothing above changes
LETTERE.update({'X':(8,[[(0,0),(8,14)],[(8,0),(0,14)]]),'W':(11,[[(0,0),(2.5,14)],[(2.5,14),(5.5,4)],[(5.5,4),(8.5,14)],[(8.5,14),(11,0)]]),'Z':(8,[[(0,0),(8,0)],[(8,0),(0,14)],[(0,14),(8,14)]]),
 '6':(8,[[(8,1),(6,0),(2,0),(0,2),(0,12),(2,14),(6,14),(8,12),(8,8),(6,6),(0,6)]]),'8':(8,[_O,[(1,7),(7,7)]])})
def grande(z,s=0,W=None):
    """64-dot map -> 128, smooth"""
    f=np.array(Image.fromarray(np.pad(z,4,mode='edge').astype(np.float32)).resize(((z.shape[1]+8)*2,(z.shape[0]+8)*2),Image.BICUBIC))[8:-8,8:-8];return f
def liscio(z,s):
    """blur that does not wrap"""
    p=int(4*s+2);q=np.pad(z,((p,p),(p,p))+((0,0),)*(z.ndim-2),mode='edge');return morbido(q,s)[p:-p,p:-p]
def battuta(a,b,k,s=.36):
    """the stones a pressed into the earth b: k of their strength, edges softened. The game shows a dot of the road ten times as big at the car's wheels: hard stones read as confetti"""
    return morbido(b+k*(a-b),s)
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
TUBO=(94,95,92)
def tubo(t,x0,y0,x1,y1,k=1.,w=3):
    """steel tube, lit on the left or on top"""
    c=np.array(TUBO)*k
    if x0==x1:
        for i,q in enumerate((1.25,1.,.58)[:w]):t.rect(x0+i,y0,x0+i+1,y1,c*q)
    elif y0==y1:
        for i,q in enumerate((1.25,1.,.58)[:w]):t.rect(x0,y0+i,x1,y0+i+1,c*q)
    else:t.line(x0,y0,x1,y1,c*.55,2);t.line(x0,y0-1,x1,y1-1,c*1.05,1)
def torre(t,h=128):
    t.a[:]=0;tubo(t,0,0,0,h);tubo(t,29,0,29,h)
def nodi(t,Y):
    for y in Y:
        for x in(0,28):t.rect(x,y-1,x+4,y+4,(92,92,88));t.rect(x,y-1,x+4,y,(168,168,160))
def fili(a,seme,n,tinte,dove=None,l=(3,7)):
    """dry blades on a ground, wrapping: short, bent, light on top, dark at the foot; dove = 0-1 map: the chance that a blade stays"""
    r=np.random.default_rng(seme);T=np.array(tinte,float);h,w=a.shape[:2]
    for _ in range(n):
        x,y=r.uniform(0,w),r.uniform(0,h);k=r.random();c=T[r.integers(len(T))]*r.uniform(.85,1.12);m=int(r.integers(*l));d=r.normal()*.45
        if dove is not None and k>dove[int(y),int(x)]:continue
        a[int(y+1)%h,int(x+1)%w]*=.72
        for j in range(m):a[int(y-j*.8)%h,int(x+d*j)%w]=c*(.7+.42*j/m)
def semina(r,n,specie,quota,lato):
    """n bushes over a square, wrapping: [(x,y,radius,colour,phases)], back to front; specie = [(colour,(least,most radius))], quota = the share of each"""
    c=[]
    for _ in range(n):
        q,(a,b)=specie[r.choice(len(specie),p=quota)];c.append((r.uniform(0,lato),r.uniform(0,lato),r.uniform(a,b),np.array(q,float)*r.uniform(.88,1.12),r.uniform(0,6.28,3)))
    return sorted(c,key=lambda q:q[1])
def dall_alto(a,m,cespi,foglia,luce=1.,soglia=.36,scuro=.42):
    """bushes seen from above on the ground a: those whose middle lies where m (0-1) says; a middle over the edge is read at the edge"""
    N=a.shape[0];b=a*(1-scuro*np.clip(m*1.5-.45,0,1)[...,None])
    for cx,cy,ra,c,f in cespi:
        for ox in(-N,0,N):
            for oy in(-N,0,N):
                x0,y0=cx+ox,cy+oy;q=int(ra*1.5+4)
                if not(-q<x0<N+q and -q<y0<N+q):continue
                w=m[int(np.clip(y0,0,N-1)),int(np.clip(x0,0,N-1))]
                if w<soglia+.2*np.sin(f[0]):continue
                R=ra*(.62+.38*min(1,w*1.25));y,x=np.mgrid[max(0,int(y0)-q):min(N,int(y0)+q+1),max(0,int(x0)-q):min(N,int(x0)+q+1)]
                if not y.size:continue
                dx,dy=x+.5-x0,y+.5-y0;g=np.arctan2(dy,dx);bordo=1+.14*np.sin(3*g+f[0])+.1*np.sin(5*g+f[1])+.08*np.sin(9*g+f[2]);d=np.hypot(dx,dy)/R*bordo+.1*foglia[y,x]
                s=np.hypot(dx-R*.38,dy-R*.38)/R*bordo<1;b[y[s],x[s]]*=.66
                s=d<1;v=.78-.5*(dx+dy)/R*.72-.3*np.clip(d-.55,0,1)+.2*foglia[y,x];b[y[s],x[s]]=(c*np.clip(v*luce,.24,1.72)[...,None])[s]
    return b
LUMA=np.array((.3,.59,.11))
def alla_luce(a,ref,s=6.,quanto=.75):
    """the broad light of a ground goes back to that of the reference (half its size); the colour stays ours"""
    t=grande(liscio(ref@LUMA,s/2));o=liscio(a@LUMA,s);return a*(1+quanto*(np.clip(t/np.maximum(o,1),.6,1.6)-1))[...,None]
