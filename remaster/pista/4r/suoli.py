"""suoli.py: the 27 grounds of Australia: red outback earth, the packed road, saltbush and spinifex seen from above, cut banks. Painted from noise, stones and bushes; the disc's
own picture is only measured (blurred): where bush, grit, furrows and the road's edge lie, and its broad light. One earth, the same dots in every cell, so all pieces meet."""
from comune import *
N=128
TERRA=(112,64,5);STRADA=(146,93,16);SPALLA=(108,65,9);TAGLIO=(116,65,6);PRATO=(84,92,13)
PAGLIA=[(150,122,66),(132,104,54),(166,138,82),(118,96,50)]
def base(c,seme,largo=.035,grana=.05,bozzi=.022,tinta=1.):
    """earth: stains so faint that the repeat does not show, soft lumps, a fine even grain"""
    v=largo*rumore(N,N,seme,9)+.8*largo*rumore(N,N,seme+1,3.5)+grana*rumore(N,N,seme+2,.7)+bozzi*rilievo(rumore(N,N,seme+3,1.7));t=rumore(N,N,seme+4,7)*tinta
    return np.array(c,float)*(1+v[...,None])+t[...,None]*np.array((2.4,-.3,-1.6))
def terra():
    """the red earth: small stones pressed in, a few dry blades"""
    a=base(TERRA,10);b=a.copy();r=np.random.default_rng(11);g=np.clip(.45+.3*rumore(N,N,12,5),0,1)
    ciottoli(a,r,620,.6,1.3,[(136,82,22),(88,48,8),(148,98,36),(122,70,14)],g,.84,.18);ciottoli(a,r,70,1.,2.2,[(142,94,36),(126,76,22)],None,.76,.24);a=battuta(a,b,.72)
    fili(a,13,60,[(140,106,56),(126,92,46)],None,(2,5));return a
def strada():
    """the road: packed ochre dirt, worn along its length, hardly a stone where the wheels run"""
    a=base(STRADA,20,.025,.034,.024);v=.022*rumore(N,N,21,9,1.5)+.018*rumore(N,N,22,5,.8);a*=(1+v)[...,None];b=a.copy();r=np.random.default_rng(23)
    ciottoli(a,r,300,.6,1.2,[(166,112,40),(120,72,16),(174,124,54)],np.clip(.3+.3*rumore(N,N,24,5),0,1),.86,.16);return battuta(a,b,.7)
def spalla():
    """its edge: loose dark earth, small stones thrown there by the wheels"""
    a=base(SPALLA,30,.04,.035,.045);b=a.copy();r=np.random.default_rng(31);ciottoli(a,r,900,.7,1.9,[(136,86,26),(148,102,42),(88,50,10),(120,72,20)],None,.76,.24);return battuta(a,b,.8)
def ghiaia():
    a=terra();b=a.copy();r=np.random.default_rng(41);ciottoli(a,r,1700,.6,1.5,[(148,110,44),(130,92,32),(164,130,66),(112,72,16),(140,114,60)],np.clip(.62+.3*rumore(N,N,42,3.5),0,1),.76,.22);return battuta(a,b,.8)
def taglio(rotta=False):
    """a bank cut into the hill: rills washed down by the rain, lit ridges, crumbs of earth"""
    y,x=np.mgrid[:N,:N];wx=5*rumore(N,N,51,8)+1.5*rumore(N,N,52,2.5);z=rumore(N,N,53,7,1.8);z=z[y,(x+np.rint(wx)).astype(int)%N];f=rilievo(morbido(z,.7))
    a=base(TAGLIO,55,.05,.03,.05)*(1+.115*np.clip(f,-2.4,2.2))[...,None];r=np.random.default_rng(56);b=a.copy();ciottoli(a,r,240,.8,2.6,[(148,94,30),(130,76,16),(96,52,8)],None,.7,.28);return battuta(a,b,.8)
# ---- seen from above: dry grass and low green scrub, soft, no outline and no shadow of its own (the disc's look: green that melts into the earth)
def prato():
    """grass from above, around 1: soft clumps, then many short blades, light and dark"""
    a=np.ones((N,N,3))*100*(1+.10*rumore(N,N,91,4)+.12*rilievo(rumore(N,N,92,1.5))+.06*rumore(N,N,94,.8))[...,None]
    fili(a,95,2300,[(104,106,84),(120,120,96),(88,94,72),(134,128,120)],np.clip(.55+.3*rumore(N,N,96,3),0,1),(3,6));a=morbido(a,.42);return a/a.mean((0,1))
_f={}
def maestro(n):
    if n not in _f:_f[n]=globals()[n]()
    return _f[n].copy()
def verde(ref,s=1.5):
    """0-1: how much bush"""
    q=liscio(ref,s);return np.clip(grande(np.clip((q[...,1]-.70*q[...,0]+3)/26,0,1)),0,1)
def verdeggia(ref,forte=1.,filo=.8):
    """the earth where the disc has earth, our grass where it has green, in the disc's own broad colour there; filo = how wide the change is"""
    C=np.dstack([grande(liscio(ref,1.7)[...,i]) for i in range(3)]);m=verde(ref,1.2);C=C*(1-.4*(1-m[...,None]))+np.array(PRATO,float)*.4*(1-m[...,None])
    v=m>.02;k=np.clip((m*1.15+(.17*rumore(N,N,97,2.4)+.13*rumore(N,N,98,.9))*v*(1.25-m)-.12)/filo,0,1);k=(k*k*(3-2*k))[...,None]*np.clip(forte,0,1)
    p=1+(maestro('prato')-1)*(.8+.3*m[...,None]);return maestro('terra')*(1-k)+C*p*k
def cella(ref,nome,w,h):
    if ref.shape[:2]!=(64,64):ref=np.array(Image.fromarray(ref.astype(np.uint8)).resize((64,64),1),float)
    k=nome.split('_')[0]
    if nome=='terra':a=maestro('terra')
    elif nome=='strada_liscia':a=alla_luce(maestro('strada'),ref,9,.7)
    elif k=='strada':
        l=liscio(ref@LUMA,1.);l=np.repeat(l.mean(0)[None],64,0) if nome=='strada' else l;t=l[:,40:].mean()
        m=np.clip(grande((t-l)/(20 if nome=='strada' else 26)),0,1);m=np.clip(m*np.clip((44-np.arange(N))/26,0,1)[None]*1.25,0,1)          # the shoulder lies only at the left
        m=np.clip((m+.26*rumore(N,N,220,1.1)*(m>.02)+.12*rumore(N,N,221,4)*(m>.02)-.12)/.95,0,1);m=.85*morbido(m,.7)[...,None];a=maestro('strada')*(1-m)+maestro('spalla')*m
        a=alla_luce(a,np.repeat(ref.mean(0)[None],64,0) if nome=='strada' else ref,4 if nome=='strada' else 7,.7)
    elif k=='ghiaia':
        q=liscio(ref,3);m=np.clip(grande((q[...,2]-3.5)/8),0,1);m=np.clip(m+.2*rumore(N,N,230,1.2)*(m>.03),0,1);m=morbido(np.clip((m-.25)/.45,0,1),.4)[...,None];a=maestro('terra')*(1-m)+maestro('ghiaia')*m
    elif k in('taglio','rotta'):
        a=maestro('taglio')
        if nome=='taglio_b':a=np.roll(a,(37,53),(0,1))
        if nome=='rotta':
            y,x=np.mgrid[:N,:N];z=rumore(N,N,62,2.,6.5)[(y+x//4+np.rint(2*rumore(N,N,63,6)).astype(int))%N,x];a=(.6*maestro('terra')+.4*np.roll(a,20,1))*(1+.10*np.clip(rilievo(z),-2.6,1.8))[...,None];b=a.copy();l=liscio(ref@LUMA,1.6);m=np.clip(grande((l-74)/14),0,1);r=np.random.default_rng(61);ciottoli(a,r,420,1.,3.4,[(156,122,70),(138,98,46),(170,138,88)],m,.6,.32);a=battuta(a,b,.85)
        a=alla_luce(a,ref,3.5,.8)
        e=np.minimum.reduce(np.broadcast_arrays(*(np.arange(N)[None],np.arange(N)[None,::-1],np.arange(N)[:,None],np.arange(N)[::-1,None])))[...,None]
        if nome=='rotta':p=np.clip(e/14,0,1);a=a*p+maestro('terra')*(1-p)
    else:
        if nome=='macchia':
            C=np.dstack([grande(liscio(ref,1.5)[...,i]) for i in range(3)]);a=C*(1+(maestro("prato")-1)*1.2)
        else:a=verdeggia(ref,1. if nome[-2:].isdigit() and int(nome[-2:])<21 or not nome[-2:].isdigit() else .85)
    if (w,h)!=(N,N):
        a=a.reshape(h,N//h,w,N//w,3).mean((1,3));f=liscio(a,1.1);a=a+(a-f)*.3                    # half size keeps its bite
    return np.dstack([a,np.full(a.shape[:2],255.)])
