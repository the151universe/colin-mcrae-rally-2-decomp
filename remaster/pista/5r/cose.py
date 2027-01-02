"""cose.py: all that people built: the slanting pole fence, the board fence, wire fences, guardrails, the halls by the yard; and the skin of the granite boulders.
Each part lies where the disc's triangles look for it."""
from comune import *
F={}
def fig(w,h):
    def d(f):F[f.__name__]=(w,h,f);return f
    return d
LEGNO=(104,86,64);PALO=(74,64,50);GRIGIO=(100,108,112);ZINCO=(112,132,144)
def ritto(t,x0,y0,x1,y1,c,seme=1):
    """a post: lit at the left, long cracks"""
    r=t.r;c=np.array(c,float);w=x1-x0
    for x in range(x0,x1):
        k=np.interp((x-x0+.5)/w,(0,.3,1),(1.14,1.06,.56)) if w>1 else .9
        for y in range(y0,y1):t.px(x,y,c*k*(1+.07*np.sin(y*.4+x*2)))
    for _ in range(int((y1-y0)*w*.05)):
        x,y=int(r.integers(x0,x1)),int(r.integers(y0,y1));n=int(r.integers(3,8));t.a[y:min(y+n,y1),x,:3]*=r.choice([.72,1.16])
def vecchio(t,seme,quanto=.05,macchie=.06):
    m=t.a[...,3]>0;z=1+quanto*rumore(t.h,t.w,seme,.7)+macchie*rumore(t.h,t.w,seme+1,5,1.6);t.a[m,:3]*=z[m][:,None]
# ---- fences
@fig(64,64)
def steccato_storto(t):
    """split poles all leaning on one another, tied to thin stakes: rise 9 dots for 16, five in a picture's width, so it tiles"""
    r=t.r;P=7.2;S=36/64
    for x0,x1,y in((0,2,0),(61,64,2)):ritto(t,x0,y,x1,64,PALO)
    ritto(t,30,1,32,64,np.array(PALO)*.85)
    K=[(k,r.uniform(.8,1.16),(-3,5,0,8,2)[k%5]+15,r.uniform(4.3,5.4),r.uniform(-.5,.5),r.integers(0,3)) for k in range(5)]
    for giro_ in range(-1,4):                                                                       # the same five poles, one picture further each time
        for k,luce,alto,sp,dy,tin in K:
            c0=64+(k+giro_*5-5)*P+dy;c=np.array(((112,88,62),(92,74,56),(128,104,76))[tin])*luce
            for x in range(64):
                y=c0+36-S*x
                if y<alto-1:continue
                fine=y<alto+1.2
                for j in range(int(round(sp))):
                    Y=int(y+j)
                    if 0<=Y<64:v=(j+.5)/sp;t.px(x,Y,c*(1.2 if fine else np.interp(v,(0,.3,.65,1),(1.24,1.06,.8,.42)))*(1+.08*np.sin(x*.5+k*2+j*2.4)))
    for x0,x1 in((2,5),(32,33)):                                                                        # the second stake, before the poles, and its ties of twisted twig
        ritto(t,x0,8,x1,64,np.array(PALO)*1.12)
    for y in(22,42):t.rect(0,y,5,y+2,(134,110,78));t.rect(0,y+2,5,y+3,(40,32,24));t.rect(29,y+1,34,y+3,(134,110,78));t.rect(29,y+3,34,y+4,(40,32,24));t.rect(61,y,64,y+2,(134,110,78))
@fig(64,64)
def staccionata(t):
    """grey weathered boards, pointed, on two rails"""
    r=t.r
    for y0,y1 in((14,21),(40,48)):
        for y in range(y0,y1):t.rect(0,y,64,y+1,np.array(GRIGIO)*np.interp(y,(y0,y0+1,y1-1),(.78,.52,.32)))
    ritto(t,7,14,9,64,np.array(GRIGIO)*.62);ritto(t,62,14,64,64,np.array(GRIGIO)*.62)
    for i in range(19):
        x0=int(round(i*64/18.86));w=2 if x0+2<=64 else 1;top=int(8+r.integers(-1,3));fondo=int(51+r.integers(-1,2));c=np.array(((108,117,121),(96,104,108),(116,122,122),(102,108,104))[r.integers(4)])*r.uniform(.86,1.1)
        for x in range(x0,min(64,x0+w)):
            for y in range(top+(x!=x0+(i%2)),fondo):t.px(x,y,c*(1.1 if x==x0 else .82)*(1+.08*np.sin(y*.5+i*2)+.05*np.sin(y*1.7+i)))
        for y in(17,44):t.px(x0,y,(54,50,46));t.px(x0,y+1,c*.7)
        if r.random()<.4:y=int(r.integers(22,38));t.a[y:y+5,x0:x0+w,:3]*=.72
def lamiera_(t,cima):
    """the galvanised beam: cima(x) = its upper edge; two waves, bolts, a little rust"""
    V=np.array((1.62,1.36,1.02,.74,.58,.72,.98,1.12,.9,.62,.5,.62,.86,.98,.76,.5,.34));z=rumore(64,64,31,2.,5.)
    for x in range(64):
        y0=int(round(cima(x)))
        for j,k in enumerate(V):
            q=np.clip((z[(20+j)%64,x]-1.2)*.7,0,.5);t.px(x,y0+j,(np.array(ZINCO)*(1-q)+np.array((118,84,58))*q)*k*(1+.05*z[(j*3)%64,x]))
    for x in(4,59):
        y=int(round(cima(x)));[t.px(x,y+j,(196,206,210)) for j in(5,11)];[t.px(x,y+j+1,(40,46,50)) for j in(5,11)]
@fig(64,64)
def guardrail(t):ritto(t,0,24,2,64,(66,76,80));ritto(t,62,24,64,64,(66,76,80));lamiera_(t,lambda x:24)
@fig(64,64)
def guardrail_sin(t):ritto(t,62,26,64,64,(66,76,80));lamiera_(t,lambda x:47.5-23.5*x/63)
@fig(64,64)
def guardrail_des(t):ritto(t,0,26,2,64,(66,76,80));lamiera_(t,lambda x:24+23.5*x/63)
def fili_(t,Y,x1):
    for i,y in enumerate(Y):
        for x in range(x1):t.px(x,y,np.array((60,56,48))*(.8 if (x*3+i*5)%11<4 else .4))      # dark, as today: a lighter wire is lost against the ground
        for x in(1,31):t.px(x,y-1,(120,116,104))
@fig(64,64)
def rete(t):
    """field fence: six wires stapled to thin grey posts"""
    ritto(t,0,1,2,64,(76,68,54));ritto(t,30,1,32,64,(70,62,50));ritto(t,63,1,64,64,(60,54,44));fili_(t,(4,13,24,37,48,58),64)
@fig(64,64)
def rete_fine(t):ritto(t,0,1,2,64,(54,50,40));ritto(t,32,1,34,64,(50,46,38));ritto(t,58,0,64,64,(62,54,42));fili_(t,(5,12,22,34,46,56),59)
# ---- granite: broad rounded faces, cracks, lichen; no outline of its own, the triangles give the shape
def pelle(t,seme,c,facce,lic,contrasto=1.):
    """facce = [(points, light)]: the broad faces of the stone, as the disc's light has them"""
    h,w=t.h,t.w;y,x=np.mgrid[:h,:w];wx=np.rint(1.6*rumore(h,w,seme,3)+.7*rumore(h,w,seme+1,.9)).astype(int);wy=np.rint(1.6*rumore(h,w,seme+2,3)+.7*rumore(h,w,seme+3,.9)).astype(int);L=np.ones((h,w))*.8
    for p,l in facce:m=Image.new('L',(w,h));ImageDraw.Draw(m).polygon(p,fill=255);L[np.array(m)>0]=l
    L=L[np.clip(y+wy,0,h-1),np.clip(x+wx,0,w-1)];b=liscio(L,2.2);crepa=np.clip((np.abs(L-liscio(L,.8))-.055)*4,0,.5);v=(.62*L+.38*b)*(1+.05*rumore(h,w,seme+4,.6)+.085*rilievo(rumore(h,w,seme+5,1.5))+.05*rumore(h,w,seme+6,5))*(1-crepa)
    a=np.array(c,float)*v[...,None];g=rumore(h,w,seme+7,.5);a[g>2.]*=1.22;a[g<-2.1]*=.66
    q=rumore(h,w,seme+8,2.4)+.5*rumore(h,w,seme+9,.9);m=np.clip((q+1.6*(b-1.)-lic)*1.3,0,.5)[...,None];a=a*(1-m)+np.array((146,146,140))*m*np.clip(v,.5,1.15)[...,None]
    q=rumore(h,w,seme+10,2.)+.6*rumore(h,w,seme+11,.8);m=np.clip((q-1.35)*1.4,0,.7)[...,None];a=a*(1-m)+np.array((92,84,44))*m*np.clip(v,.4,1.)[...,None];t.a[...,:3]=a;t.a[...,3]=255
@fig(64,64)
def masso_a(t):
    """dark granite, a leaning slab, a rust-stained cleft at the right"""
    pelle(t,300,(76,79,82),[([(0,0),(64,0),(64,18),(40,10),(0,22)],1.25),([(0,22),(24,14),(10,40),(0,44)],.72),([(24,14),(42,8),(38,40),(24,62),(6,46),(10,36)],.88),([(42,8),(56,6),(56,40),(48,56),(40,54)],.5),([(56,6),(64,14),(64,48),(56,42)],1.0),([(0,46),(24,62),(0,64)],.52),([(40,56),(52,48),(64,52),(64,64),(38,64)],1.1)],1.25)
    y,x=np.mgrid[:64,:64];m=(np.clip(1-np.abs(x-48)/7,0,1)*np.clip((y-6)/8,0,1)*np.clip((56-y)/8,0,1)*(.6+.25*rumore(64,64,320,1.2)))[...,None];t.a[...,:3]=t.a[...,:3]*(1-m)+np.array((72,48,36))*m
@fig(64,64)
def masso_b(t):pelle(t,330,(100,102,98),[([(0,0),(64,0),(64,26),(44,20),(20,26),(0,16)],1.35),([(16,8),(36,6),(38,24),(20,30)],1.1),([(0,16),(20,28),(26,40),(8,50),(0,44)],.92),([(24,28),(38,24),(40,44),(30,64),(24,50)],.42),([(40,26),(64,28),(64,46),(46,50)],.9),([(0,48),(22,48),(28,64),(0,64)],.52),([(34,60),(44,50),(64,48),(64,64)],.4)],.95)
@fig(64,64)
def masso_c(t):
    pelle(t,360,(116,119,125),[([(0,0),(64,0),(64,12),(36,8),(0,18)],1.28),([(0,18),(36,8),(58,14),(60,34),(40,50),(12,44)],1.),([(44,14),(56,18),(58,32),(48,30)],1.3),([(0,24),(12,44),(20,58),(0,64)],.7),([(12,44),(40,50),(60,34),(64,44),(48,56),(24,58)],.74),([(48,58),(64,44),(64,64),(30,64)],.22),([(0,58),(26,58),(30,64),(0,64)],.9)],.95)
# ---- the halls by the yard
MURO=(130,146,151)
def assito(t,seme,c=MURO,piede=True):
    """wall of grey boards lying: faint joints every 6 dots, rain streaks, a darker plinth"""
    for y in range(64):t.rect(0,y,64,y+1,np.array(c)*{0:1.07,5:.86}.get(y%6,1.))
    for y in range(0,64,6):
        x=int(t.r.integers(0,64));t.rect(x,y,x+1,min(64,y+5),np.array(c)*.86)
    vecchio(t,seme,.02,.03);z=rumore(64,64,seme+3,6,.7)[32];t.a[:56,:,:3]*=(1-.05*np.clip(z,0,2))[None,:,None]
    if piede:
        for y in range(56,64):t.rect(0,y,64,y+1,np.array((108,122,122))*(1.12 if y==56 else 1-.014*(y-56)))
def tubo_(t,x):
    for i,k in enumerate((.98,.72,.5)):t.rect(x+i,0,x+i+1,58,np.array((112,124,130))*k)
    for y in(8,30,52):t.rect(x,y,x+3,y+1,(66,74,78))
def fessura(t,x,y0=22,y1=59):t.rect(x-1,y0-1,x+2,y1+1,(92,104,108));t.rect(x,y0,x+1,y1,(16,20,20));t.rect(x+1,y0,x+2,y1,(150,164,168));t.rect(x,y0+5,x+1,y0+8,(70,88,96))
def fasce(t,x0,x1):
    for y in range(5,55,6):t.rect(x0,y,x1,y+1,(156,138,112));t.rect(x0,y+1,x1,y+2,(112,108,98))
def vetro(t,x0,y0,x1,y1):
    """dark glass, a slanting gleam, things seen inside"""
    t.rect(x0-1,y0-1,x1+1,y1+1,(98,112,114));t.rect(x0,y0,x1,y1,(20,25,25))
    for y in range(y0,y1):
        for x in range(x0,x1):
            q=(x-x0)+(y-y0)*.55
            if 5<=q<8:t.px(x,y,(58,74,78))
            elif y>y1-10 and (x*5+y*3)%13<3:t.px(x,y,(66,76,72))
@fig(64,64)
def hangar_a(t):assito(t,400);tubo_(t,15);[fessura(t,x) for x in(7,24,40)];fasce(t,48,64);vetro(t,51,32,57,56);vetro(t,59,32,64,56)
@fig(64,64)
def hangar_b(t):
    assito(t,400);fasce(t,0,59)
    for x0,x1 in((4,17),(26,38)):t.rect(x0-1,24,x1+1,31,(90,102,106));t.rect(x0,25,(x0+x1)//2,30,(24,29,30));t.rect((x0+x1)//2+1,25,x1,30,(24,29,30));t.rect(x0+1,26,x0+3,27,(92,108,112))
    for x0,x1 in((3,6),(7,10),(11,16),(26,31),(33,38),(41,43),(46,50)):vetro(t,x0,32,x1,54 if x1<45 else 53)
    for x,y in((14,40),(35,42),(29,46)):t.px(x,y,(196,160,104));t.px(x,y+1,(140,108,70))
    t.rect(0,56,40,57,(150,160,160))
@fig(64,64)
def hangar_c(t):assito(t,400);[tubo_(t,x) for x in(15,47)];[fessura(t,x) for x in(7,24,40,56)]
@fig(64,64)
def hangar_porta(t):
    assito(t,400);t.rect(23,9,38,18,(82,94,96));[t.rect(24,y,37,y+1,(108,122,122) if y%2 else (52,62,62)) for y in range(10,17)]
    t.rect(15,34,46,64,(104,120,124));t.rect(15,34,46,35,(158,172,176));vetro(t,18,36,29,55);vetro(t,32,36,43,55);t.rect(30,35,31,64,(58,68,70));t.rect(28,48,29,52,(186,190,184));t.rect(32,48,33,52,(186,190,184));t.rect(18,57,29,63,(118,132,136));t.rect(32,57,43,63,(118,132,136));t.rect(15,63,46,64,(60,70,72))
@fig(64,64)
def hangar_liscio(t):assito(t,400);[t.px(x,10,(70,82,86)) for x in range(3,64,8)]
@fig(64,64)
def hangar_blu(t):
    """blue sheet: standing ribs, a seam at the right, rain marks at the foot"""
    for x in range(64):
        k=(1.10,1.02,1.,1.,.97,.80)[x%6] if x<60 else .60
        for y in range(64):t.px(x,y,np.array((100,155,182))*k*np.interp(y,(0,40,63),(1.05,1.,.86)))
    for y in(12,36,60):[t.px(x,y,(58,96,116)) for x in range(2,60,6)];[t.px(x,y-1,(150,196,214)) for x in range(2,60,6)]
    t.rect(0,31,60,32,(76,124,148));vecchio(t,420,.02,.03);z=rumore(64,64,423,5,.7)[20];t.a[...,:3]*=(1-.06*np.clip(z,0,2)[None,:,None]*np.linspace(.4,1.4,64)[:,None,None])
@fig(64,64)
def hangar_tetto(t):
    """the ceiling: pale panels above, the dark hall below with its lamps"""
    for y in range(32):t.rect(0,y,64,y+1,np.array((100,120,122))*np.interp(y,(0,31),(1.08,.9)))
    for x in range(0,64,16):t.rect(x,0,x+1,32,(80,98,100));t.rect(x+1,0,x+2,32,(118,138,140))
    for y in range(32,64):t.rect(0,y,64,y+1,np.array((68,77,73))*np.interp(y,(32,63),(.92,1.06)))
    t.rect(0,32,64,33,(48,56,56));[t.rect(0,y,64,y+1,(56,64,62)) for y in(40,48)];[t.rect(x,33,x+1,64,(56,64,62)) for x in range(5,64,11)]
    for x in(11,22,33,44,54):t.rect(x-1,51,x+2,52,(96,100,88));t.rect(x,52,x+1,54,(236,206,160));t.px(x,54,(134,120,96))
    vecchio(t,430,.02,.03)
@fig(64,64)
def hangar_lato(t):
    """a clipped hedge standing before the hall, corrugated iron below"""
    z=.5*rumore(64,64,440,.8)+.5*rumore(64,64,441,1.8);f=rilievo(z);c=np.array([(48,46,20),(80,76,36),(108,102,54),(138,130,78)],float);g=rampa(c,.46+.07*f+.17*z)
    t.a[:29,:,:3]=g[:29];t.a[...,3]=255;t.a[24:29,:,:3]*=np.linspace(.9,.55,5)[:,None,None]
    for y in range(29,64):t.rect(0,y,64,y+1,np.array((96,106,108))*(1.30,1.08,.76,.52,.8)[(y-29)%5])
    for x in(21,42,63):t.rect(x,29,x+1,64,(60,68,70))
    z=rumore(64,64,444,6,1.)[...,None];t.a[29:,:,:3]*=(1+.05*z)[29:]
@fig(16,32)
def palo(t):
    """white painted post, rubbed"""
    for x in range(16):t.rect(x,0,x+1,32,np.array((238,232,226))*np.interp(x,(0,4,15),(1.03,1.02,.9)))
    vecchio(t,450,.012,.022)
