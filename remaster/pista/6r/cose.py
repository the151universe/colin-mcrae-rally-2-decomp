"""cose.py: all that people built: guardrails, wire fences, dry-stone walls, the chapel, the barn, the farmhouse with its tiles, the shed, the light-blue van; and the skin of the boulders.
Each part lies where the disc's triangles look for it."""
from comune import *
F={}
def fig(w,h):
    def d(f):F[f.__name__]=(w,h,f);return f
    return d
PALO=(92,76,54);ZINCO=(120,133,146)
def vecchio(t,seme,quanto=.05,macchie=.06,y0=0,y1=None,x0=0,x1=None):
    q=np.s_[y0:y1,x0:x1];z=1+quanto*rumore(t.h,t.w,seme,.7)+macchie*rumore(t.h,t.w,seme+1,5,1.6);t.a[q][...,:3]*=z[q][...,None]
def fascia(t,y0,y1,c,k0=1.,k1=1.,x0=0,x1=None):
    for y in range(y0,y1):t.rect(x0,y,t.w if x1 is None else x1,y+1,np.array(c,float)*np.interp(y,(y0,max(y0+1,y1-1)),(k0,k1)))
# ---- walls of rough stone
def sassi_muro(t,x0,y0,x1,y1,tinte,alto=(3,5),lungo=(4,9),malta=(70,64,46),seme=1,var=.12,gira=False):
    """courses of rough stones: each its own tone, lit on top and at the left, dark joints, no two courses alike; gira = the courses wrap left-right"""
    r=np.random.default_rng(seme);T=np.array(tinte,float);t.rect(x0,y0,x1,y1,malta);y=y0;w=x1-x0
    while y<y1:
        h=int(r.integers(alto[0],alto[1]+1));h=min(h,y1-y);x=int(r.integers(0,lungo[1])) if gira else -int(r.integers(0,lungo[1]));fine=x+w if gira else w
        while x<fine:
            l=int(r.integers(lungo[0],lungo[1]+1));l=fine-x if fine-x<l+lungo[0]//2 else l;c=T[r.integers(len(T))]*r.uniform(1-var,1+var);d=int(r.integers(0,2)) if h>3 else 0
            for i in range(l-1 if l>2 else l):
                for j in range(max(1,h-1)):
                    X=x+i
                    if gira:X%=w
                    if not 0<=X<w or (j==0 and i in(0,l-2) and h>3 and l>4 and r.random()<.55):continue
                    k=1+(.13 if j==0 else 0)+(.05 if i==0 else 0)-(.12 if j==h-2 and h>3 else 0)-(.09 if i==l-2 and l>3 else 0)+.05*r.normal();t.px(x0+X,min(y1-1,y+j+(d if j==h-2 else 0)),c*k)
            x+=l
        y+=h
def erba_ai_piedi(t,y,n,seme,tinte=((74,78,34),(60,66,26),(90,90,46),(52,56,24)),alto=(3,8),x0=0,x1=None,base=None):
    """grass against the foot of a wall: blades from row base up, wrapping"""
    r=np.random.default_rng(seme);T=np.array(tinte,float);x1=t.w if x1 is None else x1;base=t.h if base is None else base
    for x in range(x0,x1):
        z=y+1.3*np.sin(x*.7+seme)+r.normal()*.7
        for Y in range(int(z),base):t.px(x,Y,T[3]*r.uniform(.8,1.2))
    for _ in range(n):
        x=r.uniform(x0,x1);h=int(r.integers(*alto));b=r.uniform(y+2,base+1);s=r.normal()*.3;c=T[r.integers(3)]*r.uniform(.85,1.12)
        for j in range(h):
            X=int(x+s*j);X=x0+(X-x0)%(x1-x0);Y=int(b-j)
            if Y<base:t.px(X,Y,c*(.65+.5*j/h))
def a_secco(t,T,malta,seme,a=6.6,b=4.3,y0=0,y1=None,storto=.16,var=.13):
    """stones wedged together with no courses: every one its own size, tone and tilt, lit on top, thin dark gaps; wraps on 4 sides"""
    r=t.r;h,w=t.h,t.w;y1=h if y1 is None else y1;y,x=np.mgrid[:h,:w];T=np.array(T,float);P=[]
    for _ in range(4000):
        c,d=r.uniform(0,w),r.uniform(y0,y1+1);k=r.uniform(.55,1.3)
        if all(((abs(c-e)if abs(c-e)<w/2 else w-abs(c-e))/(a*(k+q)/2))**2+(min(abs(d-f),h-abs(d-f))/(b*(k+q)/2))**2>1 for e,f,q in P):P.append((c,d,k))
    P=np.array(P);an=r.normal(size=len(P))*storto;X,Y=(x+.5+.9*rumore(h,w,seme+5,1.8))[...,None],(y+.5+.7*rumore(h,w,seme+6,1.8))[...,None];dx=(X-P[:,0]+w/2)%w-w/2;dy=(Y-P[:,1]+h/2)%h-h/2;u,v=dx*np.cos(an)+dy*np.sin(an),dy*np.cos(an)-dx*np.sin(an)
    d=np.hypot(u/a,v/b)/P[:,2];i=np.argsort(d,2)[...,:2];g=lambda q,k:np.take_along_axis(q,i[...,k:k+1],2)[...,0];orlo=g(d,1)-g(d,0);n=i[...,0];tono=T[r.integers(len(T),size=len(P))]*r.uniform(1-var,1+var,(len(P),1))
    giu=np.clip(g(v,0)/(b*.7),-1,1);lato=np.clip(g(u,0)/(a*.76),-1,1);c=tono[n]*(1-.15*giu-.07*lato+.05*rumore(h,w,seme+7,.6)+.05*rilievo(rumore(h,w,seme+8,1.2)))[...,None];q=orlo<.12;c=np.where((orlo<.26)[...,None]&(giu>.2)[...,None],c*.80,c);c[q]=np.array(malta)*(1+.15*rumore(h,w,seme+9,.8))[q][:,None]
    m=(y>=y0)&(y<y1);t.a[m,:3]=c[m];t.a[m,3]=255
def lastre(t,T,malta,l0,l1,h0,h1,var=.09):
    """the pieces laid on top: uneven, one a little higher than the next"""
    r=t.r;T=np.array(T,float);a=0
    while a<t.w:
        l=int(r.integers(l0,l1));l=t.w-a if t.w-a<l+l0-1 else l;h=int(r.integers(h0,h1));o=int(r.integers(0,2));k=T[r.integers(len(T))]*r.uniform(1-var,1+var);t.rect(a,0,a+l,h+1,malta)
        for m in range(l-1):
            for j in range(o,h-(m in(0,l-2))):t.px(a+m,j,k*(1.12 if j==o else .80 if j==h-1 else 1.-.02*j)*(1+.05*r.normal()))
        if o:t.rect(a,0,a+l,1,k*.62)
        a+=l
def rustico(t,y0,y1,T,malta,seme,a=5.,b=2.9):
    """a house wall of field stones: small, flat, more or less level but in no courses, the lime between them near their own colour"""
    m=np.array(malta,float)*.75+np.array(T,float).mean(0)*.18;a_secco(t,T,m,seme,a,b,y0,y1,storto=.09,var=.12)
def muschio_(t,seme,soglia,c=(92,92,52),y0=0):z=rumore(t.h,t.w,seme,1.3);m=(z>soglia)&(np.arange(t.h)[:,None]>=y0);t.a[m,:3]=t.a[m,:3]*.6+np.array(c)*.4
CALCARE=[(150,143,128),(132,127,112),(160,153,137),(118,114,101),(143,134,120),(126,122,112)]
@fig(64,32)
def muretto(t):
    """THE dry-stone wall: limestone as it came from the field, no courses and no mortar; rough slabs on top; dry grass at the foot"""
    a_secco(t,CALCARE,(58,54,40),500);lastre(t,CALCARE[:3],(60,56,42),6,14,4,7);vecchio(t,502,.04,.05);muschio_(t,503,1.55,y0=4);erba_ai_piedi(t,28,54,504,alto=(3,7))
@fig(64,32)
def muro_terra(t):
    """red-brown rough stones, narrow ones set upright on top"""
    T=[(134,108,90),(118,94,78),(146,120,102),(126,100,78),(108,90,78)];a_secco(t,T,(66,50,38),510,5.6,3.6);lastre(t,T,(80,62,46),3,8,6,11);vecchio(t,512,.05,.06)
@fig(16,64)
def muretto_cima(t):a_secco(t,CALCARE,(88,82,68),520,5.2,4.6,storto=.5);vecchio(t,521,.05,.05);muschio_(t,523,1.3,(92,96,56))
@fig(16,64)
def muro_terra_cima(t):a_secco(t,[(132,128,116),(122,120,106),(140,136,124)],(92,90,74),530,5.2,4.6,storto=.5);vecchio(t,531,.05,.05);muschio_(t,533,.9,(92,96,56))
# ---- fences
def lamiera(t,x0,x1,sin=False,des=False):
    """the galvanised beam: two waves, bolts, a little rust; rows 1-14 as today"""
    V=(1.55,1.62,1.34,1.02,.80,.62,.60,.78,1.08,1.26,1.10,.82,.60,.42);r=t.r;z=rumore(32,64,540,1.2,6.)
    for x in range(x0,x1):
        cala=max(0,3-(x-x0)) if sin else max(0,3-(x1-1-x)) if des else 0
        for j,k in enumerate(V):
            if cala and (j<cala or j>=len(V)-cala):continue
            q=np.clip((z[(j+6)%32,x]-1.5)*.7,0,.45);t.px(x,1+j,(np.array(ZINCO)*(1-q)+np.array((126,92,66))*q)*k*(1+.04*z[(j*3)%32,x]))
def paletto(t,x):
    for y in range(14,31):t.px(x,y,np.array((78,88,94))*(1.1-.02*(y-14)));t.px(x+1,y,(40,48,52))
    for y in(5,10):t.px(x,y,(204,212,218));t.px(x+1,y+1,(38,44,50))
def bulloni(t,X):
    for x in X:
        for y in(5,10):t.px(x,y,(206,214,220));t.px(x,y+1,(44,50,56))
@fig(64,32)
def guardrail(t):lamiera(t,0,64);[(t.px(0,y,(40,48,52)),t.px(63,y,np.array((78,88,94))*(1.1-.02*(y-14)))) for y in range(14,31)];bulloni(t,(1,62,31))
def capo(t,x,catarifrangente):
    paletto(t,x);t.rect(x,7,x+1,10,(196,62,40))
@fig(64,32)
def guardrail_sin(t):lamiera(t,0,64,sin=True);capo(t,14,1);[t.px(63,y,np.array((78,88,94))*(1.1-.02*(y-14))) for y in range(14,31)];bulloni(t,(62,31))
@fig(64,32)
def guardrail_des(t):lamiera(t,0,63,des=True);capo(t,48,1);[t.px(0,y,(40,48,52)) for y in range(14,31)];bulloni(t,(1,31))
def filo_(t,P,x0,x1,seme):
    """a slack barbed wire through P: dark and light by turns, as today, so it is seen against ground and sky"""
    r=np.random.default_rng(seme);X,Y=np.array(P,float).T
    for x in range(x0,x1):
        y=int(round(np.interp(x,X,Y)));q=(x+seme)%6;t.px(x,y,np.array((150,146,120) if q<2 else (104,98,72) if q<4 else (72,66,48))*r.uniform(.9,1.1))
        if q==0:t.px(x,y-1,(128,122,98))
def palino(t,x,y0,y1,seme,w=1):
    r=np.random.default_rng(seme)
    for y in range(y0,y1):
        for i in range(w):t.px(x+i,y,np.array(PALO)*(1.12-.35*i)*r.uniform(.86,1.14)*(.72 if (y+seme)%9==0 else 1))
@fig(64,64)
def filo(t):
    for i,(x,y) in enumerate(((0,1),(25,0),(45,1),(63,1))):palino(t,x,y,64,550+i)
    for y in range(9,64):x=int(round(np.interp(y,(9,63),(1,14))));t.px(x,y,np.array(PALO)*(1.15 if y%5 else .8));t.px(x+1,y,np.array(PALO)*.62)
    filo_(t,((0,18),(14,21),(32,20),(46,21),(64,19)),0,64,555);filo_(t,((0,36),(12,37),(25,42),(45,40),(64,37)),0,64,556);filo_(t,((0,44),(10,49),(25,52),(40,54),(50,52),(64,50)),0,64,557)
@fig(64,64)
def filo_b(t):
    for i,(x,y) in enumerate(((4,0),(26,1),(46,1))):palino(t,x,y,64,560+i)
    filo_(t,((0,19),(20,20),(40,20),(64,19)),0,64,565);filo_(t,((0,37),(8,37),(26,42),(46,40),(64,37)),0,64,566);filo_(t,((0,50),(14,51),(26,53),(40,54),(50,52),(64,50)),0,64,567)
@fig(64,64)
def nastro(t):
    """red and yellow tape in the wind, twisted here and there"""
    X=(0,4,8,14,20,28,34,40,46,52,58,63);Y=(3,8,13,15,14,14,10,7,5,6,8,9)
    for x in range(64):
        y=np.interp(x,X,Y);l=(3,3,2,3)[(x//11)%4];c=np.array((206,44,30) if (x//5)%2 else (226,206,52),float)
        for j in range(l):t.px(x,int(round(y))+j,c*(1.08,.94,.7)[j]*(1 if l==3 else .72))
    for y in range(0,64):t.px(62,y,np.array((214,204,176))*(1 if y%8 else .7));t.px(63,y,(132,122,100))
def rete_(t,alto):
    """wire mesh: lozenges of 4 dots, one wire lighter than the other, a rope along the top; today's holes and sag"""
    for y in range(64):
        for x in range(64):
            a=(x+y)%4==0;b=(x-y)%4==0
            if y<alto(x) or not(a or b) or t.r.random()<(.12 if a and b else .30):continue
            k=1.18 if a and b else 1.;t.px(x,y,np.array((108,108,90) if a and not b else (72,70,60) if b and not a else (44,42,38))*k*(1+.12*np.sin(x*1.7+y*.9)))
    for x in range(64):y=int(alto(x));t.px(x,y,(128,124,102) if x%3 else (82,78,62))
@fig(64,64)
def rete(t):rete_(t,lambda x:5+2.2*np.sin(x*np.pi/32-.6)*(1 if 6<x<58 else .4)+.5);[palino(t,x,0,64,570+x) for x in(0,63)]
@fig(64,64)
def rete_fine(t):
    rete_(t,lambda x:5);palino(t,0,0,64,580);palino(t,62,0,64,581,2)
    for y in range(24,64):x=int(round(np.interp(y,(24,63),(63,37))));[t.px(x+i,y,np.array((102,96,70))*k) for i,k in enumerate((1.2,.95,.6))]
# ---- the boulders: broad rounded faces, cracks, lichen
def pelle(t,seme,c,facce,lic,crepe=()):
    h,w=t.h,t.w;y,x=np.mgrid[:h,:w];wx,wy=(np.rint(1.5*rumore(h,w,seme+i,3)+.6*rumore(h,w,seme+i+1,.9)).astype(int) for i in(0,2));L=np.ones((h,w))*.9
    for p,l in facce:m=Image.new('L',(w,h));ImageDraw.Draw(m).polygon(p,fill=255);L[np.array(m)>0]=l
    L=L[np.clip(y+wy,0,h-1),np.clip(x+wx,0,w-1)];b=liscio(L,2.);crepa=np.clip((np.abs(L-liscio(L,.8))-.05)*4,0,.45);v=(.62*L+.38*b)*(1+.05*rumore(h,w,seme+4,.6)+.08*rilievo(rumore(h,w,seme+5,1.4))+.05*rumore(h,w,seme+6,5))*(1-crepa)
    a=np.array(c,float)*v[...,None];q=rumore(h,w,seme+8,2.6)*4;a+=q[...,None]*np.array((1,-.2,-.9));g=rumore(h,w,seme+7,.5);a[g>2.1]*=1.18;a[g<-2.1]*=.68
    q=rumore(h,w,seme+9,2.2)+.6*rumore(h,w,seme+10,.8);m=np.clip((q-lic)*1.2,0,.45)[...,None];a=a*(1-m)+np.array((112,106,72))*m*np.clip(v,.4,1.1)[...,None]
    for P in crepe:
        for(x0,y0),(x1,y1) in zip(P,P[1:]):
            for q in np.linspace(0,1,int(np.hypot(x1-x0,y1-y0)*2)):
                X,Y=int(x0+(x1-x0)*q+wx[int(y0)%h,int(x0)%w]*.3),int(y0+(y1-y0)*q)
                if 0<=X<w and 0<=Y<h:a[Y,X]*=.5;a[Y,min(w-1,X+1)]*=1.1
    t.a[...,:3]=a;t.a[...,3]=255
@fig(64,64)
def masso_a(t):
    """the small boulders: grey-violet stone, the top brown with earth and dry moss, faint blocks"""
    pelle(t,600,(130,126,132),[([(0,13),(30,14),(28,36),(0,38)],1.03),([(31,13),(64,13),(64,34),(33,36)],.93),([(0,38),(30,36),(32,64),(0,64)],1.),([(32,36),(64,34),(64,64),(32,64)],.97),([(2,17),(11,17),(10,30),(1,30)],1.16),([(10,48),(28,42),(30,52),(14,58)],1.07),([(40,20),(56,18),(58,28),(44,30)],1.05)],1.7)
    z=rumore(64,64,620,1.8);y,x=np.mgrid[:64,:64];m=y<12.5+1.2*z;k=(1+.10*rilievo(rumore(64,64,621,1.1))+.06*z)[...,None];t.a[...,:3]=np.where(m[...,None],np.array((122,104,84))*k,t.a[...,:3]);m2=(y>=12.5+1.2*z)&(y<14+1.2*z);t.a[m2,:3]*=.62
    m=(rumore(64,64,622,2.6)>.9)&(y>32);t.a[m,:3]*=(1.08,.98,.93)
@fig(64,64)
def masso_b(t):
    """the great boulders: grey-brown limestone, a deep slanting cleft, broken faces, a slanting grain"""
    pelle(t,630,(130,121,116),[([(0,0),(64,0),(64,10),(30,14),(18,12),(0,20)],1.24),([(0,20),(16,14),(20,30),(28,44),(16,54),(0,46)],1.),([(30,12),(52,6),(60,24),(52,44),(40,40),(28,20)],1.10),([(52,6),(64,10),(64,40),(58,34)],.80),([(0,46),(16,54),(30,58),(30,64),(0,64)],.70),([(28,46),(40,60),(64,58),(64,64),(28,64)],.68),([(40,40),(52,44),(64,40),(64,58),(42,58)],1.04),([(2,24),(12,20),(15,30),(5,34)],1.15),([(4,36),(16,34),(20,44),(8,46)],.80),([(33,22),(44,17),(47,25),(36,30)],.86),([(42,28),(54,24),(53,34),(45,37)],1.22),([(16,18),(20,15),(24,24),(33,40),(40,54),(38,57),(26,44),(17,28)],.24)],1.6)
    y,x=np.mgrid[:64,:64];z=rumore(64,64,640,4.5,.75);w=1/(1+np.exp((x-30-.35*y)/4.));su=z[y,(x+y)%64];giu=z[y,(x-y//2)%64];st=su*w+giu*(1-w);f=rilievo(rumore(64,64,641,.8));k=1+.13*st+.07*f;k[(st<-1.55)]*=.72                     # the grain of the rock: it climbs to the right on one side of the cleft, falls with it on the other
    b=np.array(Image.open(Q+'4_29.png').convert('RGB')).astype(float)@LUMA;b=np.array(Image.fromarray(b.astype(np.float32)).resize((64,64),Image.BICUBIC));a=t.a[...,:3]*np.clip(k,.5,1.45)[...,None];t.a[...,:3]=a*(np.clip(liscio(b,2.2)/np.maximum(liscio(a@LUMA,2.2),1),.5,1.8)**.8)[...,None]
# ---- the houses. The disc's triangles look for each part exactly there: eaves, gables, doors
PAG=[(158,132,106),(138,112,88),(170,146,120),(124,102,82),(146,116,94),(132,116,92)]                        # the barn: golden rubble
GRI=[(124,112,92),(108,98,80),(138,126,106),(98,88,72),(118,104,84),(130,112,94)]                        # the farmhouse: greyer
def buco(t,x0,y0,x1,y1,c=(30,24,20),telaio=(164,140,114),persiana=None):
    """an opening: stone surround, the dark inside with the shade of the lintel, a sill"""
    t.rect(x0-1,y0-1,x1+1,y1+1,telaio);t.rect(x0,y0,x1,y1,c);t.rect(x0,y0,x1,y0+1,np.array(c)*.4);t.rect(x1,y0,x1+1,y1,np.array(telaio)*.72);t.rect(x0-1,y1,x1+2,y1+1,np.array(telaio)*1.12);t.rect(x0-1,y1+1,x1+2,y1+2,(66,54,42))
def porta(t,x0,y0,x1,y1,c=(74,50,36),telaio=(158,134,110)):
    if telaio is not None:t.rect(x0-1,y0-2,x1+1,y1,telaio);t.rect(x0-1,y0-1,x1+1,y0,np.array(telaio)*.8)
    for x in range(x0,x1):t.rect(x,y0,x+1,y1,np.array(c)*((.6 if (x-x0)%3==2 else 1.)))
    t.rect(x0,y0,x1,y0+1,np.array(c)*.4)
    for y in(y0+5,y1-6):t.rect(x0,y,x1,y+1,np.array(c)*.55)
def coppi(t,x0,y0,x1,y1,tinte,passo=4,seme=1,fila=5,ombra=.42):
    """Roman tiles: rounded rows running down the slope, a dark gutter between, each tile its own fire, the lip of each course"""
    r=np.random.default_rng(seme);T=np.array(tinte,float)
    for i,x in enumerate(range(x0,x1,passo)):
        s=int(r.integers(0,2));
        for y in range(y0,y1):
            j=(y+s)//fila
            if y==y0 or (y+s)%fila==0:c=T[r.integers(len(T))]*r.uniform(.9,1.1)
            for k in range(passo):
                if x+k<x1:t.px(x+k,y,c*((1.10,1.02,.80,ombra) if passo==4 else (1.08,.92,ombra))[k]*(.74 if (y+s)%fila==fila-1 else 1.08 if (y+s)%fila==0 else 1.)*(1+.03*r.normal()))
def macchia(t,seme,soglia,c,forza,x0,y0,x1,y1,s=3.):
    z=rumore(t.h,t.w,seme,s)+.5*rumore(t.h,t.w,seme+1,.9);m=np.zeros((t.h,t.w));m[y0:y1,x0:x1]=np.clip((z-soglia)*2,0,forza)[y0:y1,x0:x1];t.a[...,:3]=t.a[...,:3]*(1-m[...,None])+np.array(c,float)*m[...,None]
INT=(136,82,66);GES=(150,132,120)                                                                                      # the chapel: red plaster, bare lime
def facciata(t,porte):
    """rows 26-63: gable with its cornice, corner stones, red plaster fallen in places"""
    t.rect(0,26,64,64,(50,58,24));cor=np.array((140,128,116))
    for x in range(64):
        d=abs(x-31.5);y=int(round(27+d*.38))
        for Y in range(y,64):t.px(x,Y,np.array(INT)*(1+.02*np.sin(Y*1.1)))
    vecchio(t,640,.035,.05,26);macchia(t,642,.45,GES,.6,4,30,60,60)
    for x in range(64):
        y=int(round(27+abs(x-31.5)*.38))
        for j,k in enumerate((1.12,.95,.5)):t.px(x,y+j,cor*k)
    for x0,x1 in((0,4),(60,64)):
        for i,y in enumerate(range(40,64,4)):
            l=(0 if i%2 else 1);a,b=(x0,x1+l) if x0==0 else (x0-l,x1);t.rect(a,y,b,min(64,y+4),cor*(.92 if i%2 else 1.02));t.rect(a,y+3,b,y+4,cor*.62)
    for y in range(57,64):t.rect(0,y,64,y+1,np.array((112,102,94))*(1.18 if y==57 else .98-.02*(y-57)))
    for x in range(3,64,9):t.rect(x,58,x+1,64,(82,74,66))
    for x0,x1,y0 in porte:
        cx=(x0+x1)/2;R=(x1-x0)/2
        for y in range(int(y0-3),62):
            for x in range(int(x0-2),int(x1+2)):
                d=np.hypot(x+.5-cx,min(0,y+.5-(y0+R)))
                if d<R:t.px(x,y,np.array((22,18,14))*(.5 if y<y0+R+3 else 1.1))
                elif d<R+1.9:t.px(x,y,cor*(1.10 if x<cx else .84)*(.78 if (y//3)%2 and y>y0+R else 1))
        t.rect(int(x0),61,int(x1),62,(96,88,80))
def tetto_cappella(t,muschio):
    for y in range(0,26):
        for x in range(64):t.px(x,y,(104,80,66))
@fig(64,64)
def cappella_a(t):
    """above: the plastered side with its stains; below: the front with three arches"""
    fascia(t,0,26,(122,112,102),1.02,.94);vecchio(t,650,.03,.06,0,26);macchia(t,652,.75,(96,92,86),.6,0,0,64,24,2.4);macchia(t,654,1.15,(150,84,62),.6,2,2,62,24,2.)
    t.rect(0,0,3,26,(146,132,120));t.rect(61,0,64,26,(146,132,120));t.rect(3,0,4,26,(88,80,72));t.rect(60,0,61,26,(88,80,72));fascia(t,21,24,INT,.95,.8);t.rect(0,24,64,26,(92,72,60))
    for x,y,n in((9,0,7),(24,0,10),(38,0,13),(52,0,8)):[t.a[y+j,x:x+2,:3].__imul__(.82) for j in range(n)]
    for x in range(1,9):[t.px(x,y,(74,78,38)) for y in range(0,int(5-abs(x-5)*.8))]
    for x in range(20,29):[t.px(x,y,(70,46,36)) for y in range(0,int(6-abs(x-24)))]
    facciata(t,((8,15,43.5),(27.5,35.5,40.5),(48,55.5,43.5)))
@fig(64,64)
def cappella_b(t):
    """above: old brown tiles; below: the blind back"""
    coppi(t,0,0,64,26,[(112,76,60),(96,64,52),(126,92,74),(88,72,62),(104,86,60)],4,660,5,.45);macchia(t,661,1.1,(78,80,42),.6,0,0,64,26,1.6);t.rect(0,24,64,26,(52,38,30));t.rect(62,0,64,26,(126,108,94));facciata(t,())
def cotto(t,y1,seme):coppi(t,0,0,64,y1,[(150,112,88),(132,98,80),(164,128,102),(120,92,78),(142,106,74)],4,seme,4,.48)
@fig(64,62)
def fienile_a(t):
    """the long side of the barn: tiles above, the eaves with their holes, golden rubble, a small window, grass"""
    cotto(t,25,670);t.rect(0,25,64,27,(44,34,18));rustico(t,27,62,PAG,(94,76,54),671);t.a[27:32,:,:3]*=np.linspace(.62,.9,5)[:,None,None]
    for x in(35,52):t.rect(x,28,x+2,31,(26,18,14));t.rect(x-1,31,x+3,32,(170,146,118))
    vecchio(t,672,.03,.05,27);buco(t,37,39,48,50,(38,28,22));t.rect(42,40,43,50,(84,64,46));t.rect(37,44,48,45,(84,64,46));erba_ai_piedi(t,56,60,673,((112,104,58),(88,84,40),(132,120,74),(70,66,32)))
def frontone(t,lato,seme,h):
    """half of the gable: lato -1 the left half (the wall climbs to the right), 1 the right one"""
    rustico(t,0,h,PAG,(94,76,54),seme);vecchio(t,seme+1,.03,.05)
    for x in range(64):
        y=int(round(1+(63-x if lato<0 else x)*.375))
        for Y in range(0,y):t.px(x,Y,(42,33,17))
        t.px(x,y,(182,140,110));t.px(x,y+1,(112,76,58));t.px(x,y+2,np.array(t.a[y+2,x,:3])*.62)
@fig(64,63)
def fienile_b(t):
    frontone(t,-1,680,63);porta(t,60,36,64,59,(48,38,32),None);t.rect(59,35,60,59,(168,144,116));erba_ai_piedi(t,55,80,682,((112,104,58),(88,84,40),(132,120,74),(74,68,34)),(3,9),0,58,61);t.rect(0,61,64,63,(44,36,20))
@fig(64,64)
def fienile_c(t):
    frontone(t,1,690,64);t.rect(5,9,14,11,(164,140,112));porta(t,5,11,13,23,(58,44,36),None);t.rect(5,23,14,24,(172,148,120));porta(t,0,36,7,60,(48,38,32),None);t.rect(0,34,9,36,(166,142,114));t.rect(7,36,8,60,(150,126,100))
    buco(t,40,36,51,47,(36,26,20));t.rect(45,37,46,47,(80,60,44));t.rect(40,41,51,42,(80,60,44));erba_ai_piedi(t,60,40,692,((112,104,58),(88,84,40),(132,120,74),(74,68,34)),(2,6),0,64,62);t.rect(0,62,64,64,(44,36,20))
@fig(64,64)
def casa_a(t):
    """the farmhouse gable: the shade of the eaves under the slope"""
    rustico(t,0,64,GRI,(72,64,48),700);vecchio(t,701,.03,.05)
    for x in range(64):
        y=int(round(abs(x-31.5)*.34))
        for Y in range(0,y):t.px(x,Y,(134,124,126))
        for j in range(12):
            if y+j<64:t.a[y+j,x,:3]*=(.95,.5,.5,.55,.6,.64,.70,.76,.82,.88,.92,.96)[j]
        t.px(x,y,(150,112,88))
    macchia(t,703,1.,(84,80,44),.5,0,44,64,64,2.);erba_ai_piedi(t,62,24,704,alto=(2,5))
@fig(64,63)
def casa_b(t):
    rustico(t,0,63,GRI,(72,64,48),710);vecchio(t,711,.03,.05);t.a[4:13,:,:3]*=np.linspace(.45,.95,9)[:,None,None]
    for x in range(0,64,4):t.rect(x,0,x+3,1,(150,118,94));t.rect(x+3,0,x+4,1,(36,28,20))
    t.rect(0,1,64,4,(48,40,24));[t.rect(x,1,x+2,4,(92,72,48)) for x in range(3,64,9)]
    buco(t,25,17,31,32,(48,36,26),(150,130,104));[t.rect(25,y,28,y+1,(92,84,66)) for y in range(18,32,2)];t.rect(28,17,29,32,(104,92,70));macchia(t,713,1.,(84,80,44),.5,0,44,64,63,2.);erba_ai_piedi(t,61,24,714,alto=(2,5))
TEG=[(206,130,98),(188,112,84),(220,148,112),(176,108,86),(198,138,108)]
def tetto(t,seme,lic,forza):
    """the farm's tiles: ridge tiles above, orange rows, lichen, the dark edge of the eaves"""
    w=t.w;coppi(t,0,6,w,62,TEG,4,seme,6,.50);macchia(t,seme+1,lic,(140,130,114),forza,0,6,w,62,2.4);macchia(t,seme+3,1.5,(104,100,66),.6,0,30,w,62,1.4)
    for x in range(0,w,8):
        c=np.array((208,146,114))*t.r.uniform(.92,1.08)
        for i in range(8):
            if x+i<w:[t.px(x+i,y,c*(1.12,1.12,1.04,.96,.84,.58)[y]*(.66 if i==7 else 1.08 if i==0 else 1)) for y in range(6)]
    for x in range(w):t.rect(x,62,x+1,64,(44,30,22) if x%4==3 else (128,82,62));t.a[63,x,:3]*=.5
@fig(64,64)
def casa_tetto_a(t):tetto(t,720,1.1,.5)
@fig(56,64)
def casa_tetto_b(t):tetto(t,730,.25,.75)
@fig(64,64)
def casa_porta(t):
    """the front: gutter, deep shade, bigger stones, the door"""
    rustico(t,5,64,GRI,(66,56,42),740,6.,3.4);vecchio(t,741,.03,.06);t.a[8:30,:,:3]*=np.linspace(.55,.92,22)[:,None,None]
    t.rect(0,0,64,2,(162,146,126));t.rect(0,2,64,3,(96,84,70));[t.rect(x,2,x+1,3,(56,46,36)) for x in range(0,64,4)];t.rect(0,3,64,5,(136,120,104));t.rect(0,5,64,9,(38,28,22));[t.rect(x,5,x+2,8,(74,56,42)) for x in range(4,64,10)]
    porta(t,39,33,49,64,(78,50,38),(156,130,110));t.px(47,49,(176,160,128));t.rect(38,63,50,64,(130,116,100));macchia(t,743,1.,(88,82,46),.5,0,46,38,64,2.)
@fig(32,30)
def casa_legno(t):
    """old boards lying, black in the shade above"""
    for i,y in enumerate(range(0,30,4)):
        c=np.array([(92,80,74),(78,70,66),(98,86,74),(84,72,66)][i%4],float)*t.r.uniform(.92,1.08)
        for j in range(4):
            for x in range(32):t.px(x,y+j,c*(1.18,1.02,.92,.42)[j]*(1+.09*np.sin(x*.7+i*2+j)+.05*t.r.normal()))
        x=int(t.r.integers(3,29));t.rect(x,y,x+1,y+3,(44,36,32));t.px(x-1,y+1,(140,128,112))
    t.a[0:9,:,:3]*=np.linspace(.32,.85,9)[:,None,None];t.rect(0,0,32,1,(74,64,42));t.a[:,31,:3]=np.array((112,104,78));t.rect(0,28,32,30,(116,102,78));t.a[2:28,0,:3]*=.7
@fig(8,32)
def casa_spigolo(t):
    for i,(y0,y1) in enumerate(((0,7),(7,13),(13,20),(20,26),(26,32))):
        c=np.array([(166,146,128),(148,126,110),(160,142,126),(154,130,108),(168,148,132)][i]);t.rect(0,y0,8,y1,c);t.rect(0,y0,8,y0+1,c*1.1);t.rect(0,y1-1,8,y1,c*.58);t.rect(7,y0,8,y1-1,c*.82);t.rect(0,y0,1,y1-1,c*1.06)
    vecchio(t,760,.045,.04)
@fig(16,32)
def casa_scale(t):
    """stone steps: lit treads, dark risers, moss at the sides"""
    for i in range(8):
        c=np.array([(152,140,118),(142,128,104),(164,152,130)][i%3])
        for j,k in enumerate((1.22,1.02,.62,.40)):
            for x in range(16):t.px(x,i*4+j,c*k*(1+.05*t.r.normal()))
        x=int(t.r.integers(3,13));t.rect(x,i*4,x+1,i*4+3,c*.6)
    macchia(t,770,.2,(84,82,50),.6,0,0,3,32,1.4);macchia(t,772,.4,(84,82,50),.6,13,0,16,32,1.4)
@fig(32,64)
def traliccio(t):
    """the bell frame, lying on its side: beam, iron plates, struts, three bolts; the holes as today"""
    ref=np.array(Image.open(Q+'4_21.png').convert('RGBA'))[...,3]>127
    t.rect(0,0,5,64,(98,76,46));[t.rect(0,y,5,y+1,(58,44,26)) for y in range(3,64,5)];[t.rect(3,y,5,y+3,(40,32,20)) for y in range(0,64,5)];t.rect(0,0,1,64,(126,100,64));t.rect(5,0,23,64,(24,46,38))
    for x in range(5,23):
        for y in range(64):
            d=min(abs(abs(y-31.5)-(27-(x-7)*1.35)+6),9)
            if d<1:t.px(x,y,(58,88,74))
            elif (x*3+y)%11==0:t.px(x,y,(34,58,48))
    t.rect(5,0,6,64,(50,76,64));t.rect(22,0,25,64,(92,106,92));t.rect(22,0,23,64,(136,148,130));t.rect(24,0,25,64,(52,64,54));t.rect(5,28,17,36,(112,88,48));t.rect(5,28,17,29,(150,122,72));t.rect(5,35,17,36,(60,46,24));t.rect(13,30,16,34,(16,16,14))
    for y in(3,32,61):t.ell(25,y-3,32,y+3,(86,106,92));t.ell(26,y-2,30,y+1,(134,152,134));t.ell(28,y-1,30.5,y+1.5,(40,50,44))
    t.a[~ref]=0
@fig(64,64)
def capanno_a(t):
    """above: felted roof with its hem; below: pale plaster, a dead tree's shade painted by damp"""
    fascia(t,0,33,(138,134,128),1.02,.96);vecchio(t,780,.035,.03,0,33);[t.rect(x,3,x+1,31,(112,108,102)) for x in(15,31,47)];[t.rect(x+1,3,x+2,31,(156,152,146)) for x in(15,31,47)];t.rect(0,0,64,2,(52,50,42));t.rect(0,2,64,3,(104,104,86))
    r=np.random.default_rng(781)
    for x in range(64):
        if r.random()<.6:t.px(x,31,(92,82,72))
        if x%2:t.a[33,x]=0;t.a[0,x]=0
    t.rect(0,32,64,33,(74,66,58));[t.a.__setitem__((32,x),0) for x in range(1,64,4)]
    fascia(t,34,64,(162,152,142),1.03,.95);t.rect(0,33,64,34,(30,28,24));vecchio(t,783,.025,.035,34);macchia(t,785,1.1,(136,128,118),.6,0,35,64,64,2.4);t.rect(0,34,64,36,(118,110,102))
    for x,y0,l in((36,50,2),(39,47,3),(43,41,4),(48,48,3),(52,43,4),(56,50,2),(33,57,3),(59,56,2)):                                   # the dark shrub against it
        for y in range(y0,64):
            for i in range(l):t.px(x+i+(y%5==0),y,np.array((58,64,50) if i<l-1 else (30,34,26))*r.uniform(.8,1.25))
    for x in range(33,62):[t.px(x,y,np.array((46,52,38))*r.uniform(.7,1.3)) for y in range(int(58+2*np.sin(x)),64)]
@fig(64,64)
def capanno_b(t):
    """above: a shutter of grey boards in its frame, rough stone beside; below: corrugated iron, rain-stained"""
    sassi_muro(t,0,0,64,33,[(104,102,82),(92,90,72),(116,112,92),(84,84,70)],(3,4),(3,7),(60,58,44),790);t.rect(0,0,47,31,(52,58,54))
    for i,y in enumerate(range(3,29,4)):
        c=np.array((146,148,146))*(1,.94,1.04,.97)[i%4]
        for x in range(2,44):[t.px(x,y+j,c*(1.08,1.,.94,.66)[j]*np.interp(x,(2,12,44),(.80,.96,1.02))*(1+.04*np.sin(x*.8+i*3))) for j in range(4) if y+j<29]
    for x in(7,37):t.rect(x,3,x+2,29,(116,118,114));t.rect(x+2,3,x+3,29,(82,86,82));[t.px(x,y,(60,58,50)) for y in(5,13,21,27)]
    t.rect(0,29,48,31,(134,134,118));t.rect(0,31,64,33,(108,108,94));t.rect(0,33,64,35,(40,50,52))
    r=np.random.default_rng(792);z=rumore(64,64,793,1.1,.5)[10]
    for x in range(64):
        for y in range(35,64):t.px(x,y,np.array((98,114,122))*(1.24,1.06,.82,.64)[x%4]*(1+.05*z[x])*np.interp(y,(35,40,63),(.55,.88,1.06)))
    macchia(t,795,1.2,(118,96,72),.55,0,38,64,64,1.8);[t.rect(x,50,x+1,51,(48,56,60)) for x in range(1,64,8)]
# ---- the van: an old light-blue delivery van; no badge, our own plate
AZ=(150,176,194)
def lamierato(t,m,y0,y1,k0=1.12,k1=.80):
    """painted sheet: light on the shoulder, a reflection of the road low down"""
    for y in range(64):
        k=np.interp(y,(y0,y0+(y1-y0)*.25,y0+(y1-y0)*.45,y0+(y1-y0)*.55,y1),(k0,1.02,.98,.86,k1));t.a[y,m[y],:3]=np.array(AZ)*k;t.a[y,m[y],3]=255
def ruota(t,cx,cy,R=9.4):
    y,x=np.mgrid[:64,:64]+.5;d=np.hypot(x-cx,y-cy);g=np.arctan2(y-cy,x-cx)
    m=d<R+2.4;m&=(y<cy+2);t.a[m]=(12,16,18,255);m=d<R;t.a[m]=(28,30,32,255);t.a[(d<R)&(d>R-1.2)&(g<-1.2)&(g>-2.9)]=(58,62,64,255);m=d<R*.62;t.a[m]=(116,124,126,255);t.a[m&(x+y>cx+cy+1)]=(78,86,88,255);t.a[(d<R*.62)&(d>R*.48)]=(156,166,170,255);t.a[(d<R*.42)&(d>R*.3)]=(54,60,62,255);t.a[d<R*.22]=(170,178,180,255)
    for a in np.arange(0,6.28,1.05):X,Y=int(cx+np.cos(a)*R*.42),int(cy+np.sin(a)*R*.42);t.px(X,Y,(26,30,32))
def vetro(t,p,seme=1,c=(46,54,62)):
    m=Image.new('L',(64,64));ImageDraw.Draw(m).polygon(p,fill=255);m=np.array(m)>0;y,x=np.mgrid[:64,:64];Y0,Y1=np.nonzero(m)[0].min(),np.nonzero(m)[0].max();v=np.interp(y,(Y0,Y1),(1.35,.78));X0=np.nonzero(m)[1].min();q=(x-X0)+(y-Y0)*.7
    a=np.array(c)*v[...,None];a[(q>=5)&(q<8)]=(112,132,142);a[(q>=10)&(q<11)]=(92,110,120);t.a[m,:3]=a[m];t.a[m,3]=255
    o=m&~(np.roll(m,1,0)&np.roll(m,-1,0)&np.roll(m,1,1)&np.roll(m,-1,1));t.a[o,:3]=(26,32,36)
def sagoma(k):return np.array(Image.open(Q+k+'.png').convert('RGBA'))[...,3]>127
@fig(64,64)
def furgone_a(t):
    """its side, the front half: bonnet, wing, windscreen pillar, door"""
    m=sagoma('4_24');b=m.copy();b[:12,:30]=False;b[54:]=False;lamierato(t,b,24,54);y,x=np.mgrid[:64,:64]
    for X in(0,35):
        for i in range(5):t.rect(X+i,0,X+i+1,10,np.array((38,40,42))*(1.5,1.,.8,.6,1.2)[i])
    alto=b&~np.roll(b,1,0);t.a[alto,:3]=(206,224,234);t.a[np.roll(alto,1,0)&b,:3]=(182,204,216)
    vetro(t,[(48,26),(56,11),(63,10),(63,26)]);t.line(47,27,56,9,(170,192,204),1);t.rect(46,27,64,28,(196,214,224));t.rect(46,28,64,29,(96,114,126))
    t.line(41,28,41,53,(58,72,82),1);t.line(42,28,42,53,(178,200,212),1);t.line(0,33,40,33,(104,126,140),1);t.line(0,34,40,34,(182,204,216),1);t.line(30,46,38,35,(62,74,82),2);t.line(31,47,39,36,(26,32,36),1)
    t.rect(0,51,64,54,(74,88,98));t.rect(0,50,64,51,(176,196,206));t.rect(0,40,3,43,(214,150,60));ruota(t,16,54);t.a[~m]=0
@fig(64,64)
def furgone_b(t):
    """the back half: the tall box, a side window, a sign-writer's panel we left unreadable"""
    m=sagoma('4_25');b=m.copy();b[54:]=False;lamierato(t,b,0,54);t.rect(0,8,64,9,(86,104,116));t.rect(0,7,64,8,(204,222,232));t.a[0:1,:,:3]=(198,218,228)
    vetro(t,[(0,10),(8,10),(8,25),(0,25)]);vetro(t,[(13,10),(23,10),(23,25),(13,25)]);t.rect(9,9,10,54,(48,60,68));t.rect(10,9,11,54,(182,204,216));t.rect(2,31,7,32,(48,56,62));t.rect(2,30,7,31,(206,220,228))
    t.rect(31,12,48,24,(196,220,232));t.rect(31,23,48,24,(120,142,156));[t.rect(x,y,x+l,y+1,(96,122,142)) for x,y,l in((33,14,4),(38,14,3),(42,14,4),(35,16,9),(38,19,4),(33,21,3),(37,21,6),(44,21,2))]
    t.rect(11,28,64,29,(176,198,210));t.rect(11,29,64,30,(108,130,144));t.rect(11,42,64,43,(116,136,150));t.rect(0,51,64,54,(74,88,98));t.rect(0,50,64,51,(176,196,206));t.rect(62,9,63,50,(108,128,142));ruota(t,42,54);t.a[~m]=0
def targa(t,x0,y0,x1,y1,c,righe):
    t.rect(x0-1,y0-1,x1+1,y1+1,(20,22,24));t.rect(x0,y0,x1,y1,c);r=np.random.default_rng(800);k=(214,214,204)
    for y in righe:
        for x in range(x0+1,x1-2,4):
            g=r.integers(0,2,(4,3));g[:,0]|=g[::-1,0];g[0]=1
            for j in range(4):[t.px(x+i,y+j,k) for i in range(3) if g[j,i] and x+i<x1-1]
@fig(64,64)
def furgone_c(t):
    """its face: windscreen, bonnet, black grille with two round lamps, bumper"""
    lamierato(t,np.ones((64,64),bool),0,64,1.14,.74);t.rect(0,0,64,2,(196,216,228));t.rect(0,8,64,9,(92,110,122));t.rect(0,0,1,64,(108,128,142));t.rect(63,0,64,64,(96,114,128))
    P=[(5,11),(58,11),(62,15),(62,23),(58,26),(5,26),(1,23),(1,15)];vetro(t,P,1,(58,64,70));[t.px(x,y,(84,92,98)) for x in range(36,46) for y in range(15,24) if (x+y)%3];t.line(10,17,20,25,(16,18,20),1);t.line(24,19,35,25,(16,18,20),1);t.rect(4,20,8,23,(60,140,200));t.rect(5,17,7,19,(196,214,222))
    t.rect(16,27,48,29,(30,36,40));[t.rect(x,27,x+1,28,(90,104,112)) for x in range(17,48,3)];t.rect(1,26,63,27,(206,222,230))
    for y in range(30,40):t.a[y,6:58,:3]=np.array(AZ)*np.interp(y,(30,33,39),(1.12,1.24,1.02))
    t.rect(5,30,6,41,(104,124,138));t.rect(58,30,59,41,(104,124,138));t.rect(6,40,58,41,(100,118,130));t.rect(3,42,61,54,(24,28,30));[t.rect(17,y,47,y+1,(66,74,78)) for y in range(43,53,2)];t.rect(3,42,61,43,(142,154,160))
    for cx in(11,53):t.ell(cx-5.4,42,cx+5.4,53,(152,162,166));t.ell(cx-4.2,43.2,cx+4.2,51.8,(196,208,214));t.ell(cx-2.6,45,cx+3,51,(126,140,148));t.ell(cx-3,44,cx,47,(244,248,250));t.line(cx-3,49,cx+3,49,(160,172,178),1)
    t.rect(31,46,33,49,(176,186,190));fascia(t,54,59,(120,124,124),1.25,.72);t.rect(3,55,7,57,(206,96,40));t.rect(57,55,61,57,(206,96,40));targa(t,21,54,43,58,(24,24,26),(54,));t.rect(0,59,64,64,(96,112,122));t.rect(0,59,64,60,(40,46,50));[t.rect(x,60,x+3,64,(26,28,30)) for x in(16,46)]
@fig(64,64)
def furgone_d(t):
    """its back: one tall door"""
    lamierato(t,np.ones((64,64),bool),0,64,1.10,.78);t.rect(0,8,64,9,(80,96,108));t.rect(0,7,64,8,(196,214,224))
    for x in(8,55):t.rect(x,2,x+1,60,(62,76,86));t.rect(x+1,2,x+2,60,(182,204,214))
    t.rect(8,1,56,2,(70,84,94));t.rect(8,60,56,61,(62,76,86));vetro(t,[(16,13),(47,13),(49,16),(49,28),(47,30),(16,30),(14,28),(14,16)],1,(56,60,72));t.rect(17,24,20,27,(60,140,200));t.rect(14,31,50,32,(200,216,224));t.rect(0,34,64,35,(112,132,146));t.rect(0,35,64,36,(176,198,208))
    for x,y in((5,15),(5,34),(5,48)):t.rect(x,y,x+4,y+3,(110,128,140));t.rect(x,y,x+4,y+1,(196,212,220))
    t.rect(14,36,21,38,(40,46,50));t.rect(14,35,21,36,(208,220,226));t.rect(0,41,64,42,(74,90,100));t.rect(21,39,43,42,(176,192,200));t.rect(24,41,40,43,(86,82,76));t.rect(31,41,34,43,(40,46,50));targa(t,26,45,38,54,(26,28,32),(45,50))
    for x in(3,59):t.rect(x-1,44,x+3,57,(58,66,72));t.rect(x,45,x+2,49,(212,120,44));t.rect(x,49,x+2,53,(176,34,34));t.rect(x,53,x+2,56,(196,196,188))
    fascia(t,61,64,(96,108,116),1.1,.7);t.a[:,0,:3]*=.8;t.a[:,63,:3]*=.75
