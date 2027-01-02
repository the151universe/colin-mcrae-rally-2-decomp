"""suoli.py: the 61 grounds of Greece. Everything is painted here from noise, stones and bushes; the disc's own picture is only measured: where the scrub, the grass, the
rock and the loose stones lie in the cell (blurred), and its broad light, so the pieces still meet at their edges. One master for each ground, so neighbours share it."""
from comune import *
N=128
ROSSA=(180,126,97);BRUNA=(128,105,80);ERBA=(104,98,62);OCRA=(158,122,88);PIETRA=(140,142,134);GRIGIA=(143,133,120);BUIA=(98,68,50);PALLIDA=(158,141,116)
def base(c,seme,largo=.05,grana=.03,bozzi=.03):
    """earth: broad stains, soft lumps, a fine even grain (weak: stones and blades do the talking)"""
    v=largo*rumore(N,N,seme,13)+.75*largo*rumore(N,N,seme+1,4)+grana*rumore(N,N,seme+2,.6)+bozzi*rilievo(rumore(N,N,seme+3,1.8));t=rumore(N,N,seme+4,8)
    return np.array(c,float)*(1+v[...,None])+t[...,None]*np.array((2.6,-.2,-2.4))
def gruppi(seme,s=5.,k=.55):
    """where loose stones gather"""
    return np.clip(.42+k*rumore(N,N,seme,s),0,1)
def fili(a,seme,n,tinte,dove=None,l=(3,7)):
    """dry blades: short, bent, light on top, dark at the foot"""
    r=np.random.default_rng(seme);T=np.array(tinte,float)
    for _ in range(n):
        x,y=r.uniform(0,N,2);k=r.random();c=T[r.integers(len(T))]*r.uniform(.85,1.12);m=int(r.integers(*l));d=r.normal()*.45
        if dove is not None and k>dove[int(y),int(x)]:continue
        a[int(y+1)%N,int(x+1)%N]*=.72
        for j in range(m):a[int(y-j*.8)%N,int(x+d*j)%N]=c*(.7+.42*j/m)
def battuta(a,b,k,s=.36):
    """the stones a pressed into the earth b: k of their strength, edges softened. The game shows a dot of the road ten times as big at the car's wheels: hard stones read as confetti"""
    return morbido(b+k*(a-b),s)
def rossa(d):
    """the road: beaten red-ochre earth, pale fine gravel gathered where d says"""
    a=base(ROSSA,10,.06,.035,.03);b=a.copy();r=np.random.default_rng(11);g=gruppi(12);ciottoli(a,r,1500,.6,1.3,[(156,108,84),(196,146,116),(202,158,130),(164,134,116)],g*(.15+.8*d),.8,.2)
    ciottoli(a,r,560,.9,2.4,[(200,162,136),(186,140,112),(158,116,94),(184,150,126)],g*np.clip(d*1.3-.15,0,1),.64,.26);return battuta(a,b,.8)
def grigia(d):
    a=base(GRIGIA,20,.06,.035,.03);b=a.copy();r=np.random.default_rng(21);g=gruppi(22);ciottoli(a,r,2600,.6,1.4,[(122,114,106),(158,150,140),(168,162,152),(146,126,108),(132,134,136)],g*(.25+.75*d),.8,.22)
    ciottoli(a,r,620,1.,2.5,[(170,166,158),(150,146,140),(126,122,116),(160,142,122)],g*np.clip(d*1.3-.1,0,1),.6,.28);return battuta(a,b,.8)
def bruna():
    a=base(BRUNA,30,.07);r=np.random.default_rng(31);ciottoli(a,r,300,.6,1.9,[(152,134,112),(140,114,90),(164,150,130)],gruppi(33),.72,.24);fili(a,32,420,[(160,140,92),(146,126,84),(118,108,66)],gruppi(34,6));return a
def erba():
    a=base(ERBA,40,.08);fili(a,41,1300,[(118,112,68),(98,100,56),(88,90,50),(132,122,76)],gruppi(43,4));fili(a,42,330,[(164,148,98),(150,136,86)],gruppi(44,7),(4,8));return a
def ocra():
    a=base(OCRA,50,.075,.03,.045);r=np.random.default_rng(51);ciottoli(a,r,460,.6,2.4,[(178,148,116),(142,106,76),(184,160,134),(160,122,88)],gruppi(53),.7,.26);fili(a,52,90,[(170,148,92)]);return a
def calcare(fine=False):
    """pale limestone in slanting beds: broken shelves, each its own tilt, lit on the upper edge, dark only under the shelf; a little rust"""
    r=np.random.default_rng(61);wx,wy=3*rumore(N,N,67,5),2.2*rumore(N,N,68,3);y,x=np.mgrid[:N,:N];i,g,dx,dy=blocchi(N,N,r,120 if fine else 64,-.42,4.2)
    X,Y=(x+np.rint(wx)).astype(int)%N,(y+np.rint(wy)).astype(int)%N;i,g,dx,dy=(q[Y,X] for q in(i,g,dx,dy));n=i.max()+1
    v=r.uniform(.84,1.13,n)[i]-dy*r.uniform(.012,.04,n)[i]+.035*rumore(N,N,62,.6)+.05*rilievo(rumore(N,N,63,1.8))+.05*rumore(N,N,64,1.3,6);a=np.array(PIETRA,float)*np.clip(v,.5,1.35)[...,None]
    giu=np.roll(i,-1,0)!=i;a[giu&(dy>0)]*=.5;a[np.roll(giu&(dy>0),1,0)]*=1.12;a[np.roll(giu&(dy>0),-1,0)]*=.78
    m=np.clip(rumore(N,N,66,4)-.6,0,1)[...,None];return a*(1+m*np.array((.03,-.05,-.2)))
def buia():
    """the overhang of a cut bank: damp dark earth, roots hanging"""
    a=base(BUIA,70,.12,.05,.1)*(1+.1*rilievo(rumore(N,N,72,3.5,1.1)))[...,None];r=np.random.default_rng(71);ciottoli(a,r,200,.8,2.6,[(112,80,60),(98,70,54),(132,104,82)],None,.55,.34);return a
def pallida():
    """crumbling pale marl: blocks and runnels, stones coming out"""
    r=np.random.default_rng(81);i,g,dx,dy=blocchi(N,N,r,170,1.25,2.6);n=i.max()+1;v=r.uniform(.86,1.12,n)[i]-(dx+dy)*.022+.035*rumore(N,N,82,.6)+.05*rilievo(rumore(N,N,85,1.8))+.07*rumore(N,N,83,7,1.2)
    a=np.array(PALLIDA,float)*np.clip(v,.5,1.35)[...,None];a[(np.roll(i,-1,0)!=i)&(dy>0)]*=.82;ciottoli(a,r,240,.8,2.8,[(186,172,148),(150,128,102),(196,186,168)],None,.72,.22);return morbido(a,.45)
# ---- the scrub, bush by bush: the same bushes at the same places in every piece, so the pieces meet
_r=np.random.default_rng(90)
SPECIE=[((74,84,38),(5,10)),((92,100,56),(5,9)),((58,70,34),(6,11)),((120,120,90),(3.5,8)),((110,100,48),(3.5,6))]
CESPI=[]
for _ in range(330):
    k=_r.choice(5,p=[.32,.22,.18,.18,.10]);c,(a0,a1)=SPECIE[k];CESPI.append((_r.uniform(0,N),_r.uniform(0,N),_r.uniform(a0,a1),np.array(c,float)*_r.uniform(.86,1.14),_r.uniform(0,6.28,3)))
CESPI.sort(key=lambda q:q[1]);FOGLIA=.62*rilievo(rumore(N,N,91,.75))+.5*rilievo(rumore(N,N,92,1.5))
def cespugli(a,m,luce=1.):
    """on a, the bushes whose middle lies where m says scrub; a middle over the edge is read at the edge"""
    b=a*(1-.42*np.clip(m*1.5-.45,0,1)[...,None])
    for cx,cy,ra,c,f in CESPI:
        for ox in(-N,0,N):
            for oy in(-N,0,N):
                x0,y0=cx+ox,cy+oy;q=int(ra*1.5+4)
                if not(-q<x0<N+q and -q<y0<N+q):continue
                w=m[int(np.clip(y0,0,N-1)),int(np.clip(x0,0,N-1))]
                if w<.36+.22*np.sin(f[0]):continue
                R=ra*(.62+.38*min(1,w*1.25));y,x=np.mgrid[max(0,int(y0)-q):min(N,int(y0)+q+1),max(0,int(x0)-q):min(N,int(x0)+q+1)]
                if not y.size:continue
                dx,dy=x+.5-x0,y+.5-y0;g=np.arctan2(dy,dx);bordo=1+.14*np.sin(3*g+f[0])+.1*np.sin(5*g+f[1])+.08*np.sin(9*g+f[2]);d=np.hypot(dx,dy)/R*bordo+.1*FOGLIA[y,x]
                s=np.hypot(dx-R*.38,dy-R*.38)/R*bordo<1;b[y[s],x[s]]*=.66
                s=d<1;v=.78-.5*(dx+dy)/R*.72-.3*np.clip(d-.55,0,1)+.2*FOGLIA[y,x];b[y[s],x[s]]=(c*np.clip(v*luce,.24,1.72)[...,None])[s]
    return b
# ---- each cell: what lies in it, read from today's picture (blurred), then painted again
CL=dict(macchia=(68,74,40),erba=(100,94,67),bruna=(131,110,90),ocra=(160,124,94),rossa=(192,140,116),roccia=(142,150,146),buia=(82,48,36),pallida=(170,152,128))
MAESTRI=dict(erba=erba,bruna=bruna,ocra=ocra,roccia=lambda:calcare(True),buia=buia,pallida=pallida)
_fatti={}
def maestro(n):
    if n not in _fatti:_fatti[n]=MAESTRI[n]()
    return _fatti[n].copy()
def grande(z,s=0,W=None):
    """64-dot map -> 128, smooth"""
    f=np.array(Image.fromarray(np.pad(z,4,mode='edge').astype(np.float32)).resize(((z.shape[1]+8)*2,(z.shape[0]+8)*2),Image.BICUBIC))[8:-8,8:-8];return f
def liscio(z,s):
    """blur that does not wrap"""
    p=int(4*s+2);q=np.pad(z,((p,p),(p,p))+((0,0),)*(z.ndim-2),mode='edge');return morbido(q,s)[p:-p,p:-p]
def pesi(ref,quali,s=1.7,T=420.):
    q=liscio(ref,s);d=np.stack([((q-np.array(CL[k]))**2*(1.,1.3,.8)).sum(2) for k in quali],2);e=np.exp(-(d-d.min(2,keepdims=True))/T);e/=e.sum(2,keepdims=True);return {k:np.clip(grande(e[...,i]),0,1) for i,k in enumerate(quali)}
def ruvido(ref):
    l=ref.mean(2);z=np.sqrt(np.maximum(liscio((l-liscio(l,1.6))**2,3.2),0));return np.clip((grande(z)-3.2)/9.,0,1)
def luce(rgb):
    """in the sun the game doubles what is above 128: the pale earths come down a little, all by the same rule"""
    l=rgb@np.array((.3,.59,.11));return rgb*(1-.03*np.clip((l-110)/50,0,1))[...,None]
def accorda(a,ref,s=6.,quanto=.75):
    """the broad light of the cell goes back towards today's"""
    t=luce(np.stack([grande(liscio(ref[...,k],s/2)) for k in range(3)],2));o=liscio(a,s);return a*(1+quanto*(np.clip(t/np.maximum(o,1),.6,1.6)-1))
def misto(ref,quali,s=1.7,T=420.,sfuma=0.):
    """grounds side by side with a ragged seam: the heavier wins, a grain of noise decides at the border"""
    P=pesi(ref,quali,s,T);k=[q for q in quali if q!='macchia'];z=np.stack([P[q]+.13*rumore(N,N,200+i,1.1)+.1*rumore(N,N,210+i,3.5)+(.12 if q=='buia' else 0) for i,q in enumerate(k)],2);w=z.argmax(2);a=np.zeros((N,N,3))
    for i,q in enumerate(k):a+=(morbido((w==i)*1.,sfuma)[...,None] if sfuma else (w==i)[...,None])*maestro(q)
    return a,P
def cella(nome,w,h):
    raw=np.array(Image.open(Q+'raw_%s.png'%nome).convert('RGB')).astype(float);stretta=raw.shape[1]==32
    ref=np.concatenate([raw,raw[:,::-1]],1) if stretta else raw                       # the narrow ones: painted twice as wide, mirrored measure
    k=nome.split('_')[0]
    if nome=='roccia':a=accorda(calcare(),ref,9,.35)
    elif nome in('macchia','macchia_scura'):
        a=cespugli(maestro('bruna')*.5,np.ones((N,N)));a=accorda(a,ref,12,.45 if nome=='macchia' else .85)
    elif k in('strada','bordo','ghiaia') or nome=='passaggio':
        d=ruvido(ref)
        if nome in('passaggio','bordo_f'):
            q=liscio(ref,1.2);g=grande(np.clip((q[...,0]-q[...,2]-22)/26,0,1))+.16*rumore(N,N,220,1.3)>.5;a=np.where(g[...,None],rossa(d),grigia(np.clip(d+.2,0,1)))
        elif k=='ghiaia':a=grigia(np.clip(d*(1.2 if stretta else .8)+(.15 if stretta else 0),0,1))
        else:a=rossa(np.clip(d*(1.5 if stretta else .85)+(.2 if stretta else 0),0,1))
        a=accorda(a,ref,4,.8)
    elif k=='terra':a=accorda(maestro('ocra'),ref,5,.8)
    elif k=='prato':a,_=misto(ref,['erba','bruna'],2.2,160.);a=accorda(a,ref,8,.6)
    elif k=='taglio':
        a,P=misto(ref,['bruna','buia','rossa'] if nome[-2:] in('49','50','51') else ['ocra' if nome=='taglio_52' else 'bruna','buia','pallida'] if nome[-2:] in('52','55') else ['buia','pallida'],1.1,300.,1.6)
        a=accorda(a,ref,2.2,.85);b=morbido(P['buia'],1.5);a*=(1-.1*np.clip(b*2.4-.5,0,1))[...,None]
    else:
        n=int(nome[-2:]);suolo={37:['ocra'],38:['ocra'],39:['ocra'],46:['ocra'],59:['ocra','bruna'],60:['ocra'],47:['roccia'],48:['roccia']}.get(n,['erba','bruna']);a,P=misto(ref,['macchia']+suolo)
        m=P['macchia'];a=cespugli(accorda(a,np.where((liscio(ref,1)@np.array((.3,.59,.11)))[...,None]>84,ref,np.array(CL[suolo[0]])),9,.4),m)
    if stretta:a=a[:,:64]
    if (w,h)!=(a.shape[1],a.shape[0]):
        a=a.reshape(h,2,w,2,3).mean((1,3));f=liscio(a,1.1);a=a+(a-f)*.35                       # half size keeps its bite
    return np.dstack([a,np.full(a.shape[:2],255.)])
MAESTRI['rossa']=lambda:rossa(np.full((N,N),.35))
