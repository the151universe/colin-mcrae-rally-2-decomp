"""piante.py: all that grows, seen from the side: Scots pines (long bare trunk, rust-orange above), spruces in hanging boughs, white birches, the woods they make, the undergrowth of bilberry,
fern and heather. Painted from the back to the front, lit from the upper left. Alpha only 0 or 255."""
from comune import *
F={}
def fig(w,h):
    def d(f):F[f.__name__]=(w,h,f);return f
    return d
PINO=[(18,22,8),(38,44,16),(64,70,28),(94,98,42),(126,126,64)]                # pine: olive, warm in the light
PINOB=[(16,22,12),(34,44,22),(58,70,36),(86,98,54),(116,126,80)]              # the same, bluer
ABETE=[(12,17,8),(27,34,15),(48,56,25),(72,80,38),(100,106,56)]
ABETES=[(10,14,8),(22,28,14),(38,46,24),(58,67,36),(84,92,54)]                # deep in the wood
ABETEB=[(12,18,14),(26,36,27),(44,57,42),(66,80,60),(94,108,84)]              # blue-green
BET=[(20,24,8),(44,50,16),(74,80,28),(106,108,42),(138,136,66)]               # birch leaves
BETS=[(16,20,8),(34,40,15),(58,64,25),(84,88,38),(112,112,58)]
BETG=[(18,26,14),(38,50,26),(62,78,40),(92,106,58),(126,136,90)]            # the same, cooler
BETO=[(28,24,8),(58,50,18),(92,82,30),(126,112,46),(156,140,72)]              # the first yellow of late summer
BETV=[(22,32,8),(46,62,18),(76,98,32),(106,130,50),(136,154,78)]
MIRTO=[(20,24,10),(42,46,20),(68,72,32),(94,94,46),(120,114,64)]              # bilberry, scrub
FELCE=[(22,28,8),(48,56,16),(80,88,28),(112,118,46),(142,142,74)]
ARANCIO=(158,120,92);GRIGIO=(112,100,88);BIANCO=(196,194,184);BRUNO=(78,62,48)
def ordina(c,r,q=3.):return sorted(c,key=lambda z:z[1]+r.normal()*q)
def nuvola(t,x,y,a,b,n,luce,tufo=(4.8,3.8)):return folla(t.r,n,ellisse(x,y,a,b),*tufo,luce)
def giro(t,c,R,seme,q=2,**k):k.setdefault('grana',.7);chioma(t,ordina(c,t.r,q),R,giro=True,seme=seme,**k)
def fusto(t,P,l,basso,alto=None,cambio=.5,betulla=False,ombra=1.):
    """a trunk through P, foot first, wrapping: basso = its colour at the foot, alto = above cambio (0-1 of its height). betulla: white bark, black bands, dark rough foot"""
    P=np.array(P,float);L=np.r_[0,np.cumsum(np.hypot(*np.diff(P,axis=0).T))];r=t.r;f=r.uniform(0,6.28);segni=[(r.random(),r.choice([-1,1]),r.uniform(.3,1.)) for _ in range(int(L[-1]/4.5))]
    for q in np.arange(0,L[-1],.5):
        x,y=np.interp(q,L,P[:,0]),np.interp(q,L,P[:,1]);u=q/L[-1];w=np.interp(u,(0,.05,1),(l[0]*1.3,l[0],l[1]));Y=int(y)
        if not 0<=Y<t.h:continue
        c=np.array(basso,float)
        if alto is not None:k=np.clip((u-cambio)/.14+.5+.3*np.sin(q*.4+f),0,1);c=c*(1-k)+np.array(alto)*k
        n=max(1,int(round(w)));x0=int(round(x-n/2))
        for i in range(n):
            v=(i+.5)/n;s=np.interp(v,(0,.35,1),(1.1,1.04,.56)) if n>1 else .95;k=c*s*ombra
            if betulla:
                if u<.07:k=k*(.38+.45*r.random()**2)
                else:
                    for a,lato,g in segni:
                        if abs(a-u)*L[-1]<.8 and (v<g if lato<0 else v>1-g):k=np.array((52,48,44))*ombra
            elif (Y*2+i*3+int(f*5))%7<2:k=k*.76
            t.a[Y,(x0+i)%t.w]=(*k,255)
def velo(t,y0,y1,k):
    """dark towards the foot"""
    q=np.interp(np.arange(t.h),(y0,y1),(1,k))[:,None,None];t.a[...,:3]*=q
def fronda(t,x0,y0,dx,cade,alto,R,luce,punta=0.):
    """a spruce bough from the trunk outwards: falls, its tip a little up; needles in uneven tassels, lit along the top, dark beneath; wraps"""
    r=t.r;n=max(2,int(abs(dx)));s=1 if dx>0 else -1;f=r.uniform(0,6.28);T=np.array(R,float);g=r.uniform(.45,1.25,n+3);g=.6*g+.4*np.roll(g,1);tono=r.normal()*.07
    for i in range(n+1):
        u=i/n;X=int(x0+s*i)%t.w;Y=y0+cade*u**1.2-punta*max(0,u-.55)*2.5+.7*np.sin(i*.7+f);h=alto*(1-.8*u**1.3)*g[i]+.4
        for j in range(int(round(h))+1):
            v=luce+tono+.70-.62*j/max(alto*.8,1)-.12*s*u+.10*u+r.normal()*.06;q=np.clip(v,0,1)*(len(T)-1);k=min(int(q),len(T)-2);y=int(Y+j)
            if 0<=y<t.h:t.a[y,X]=(*(T[k]*(1-(q-k))+T[k+1]*(q-k)),255)
def abete(t,cx,cima,base,largo,R,passo=3.4,alto=5.5,cade=.34,luce=0.,rado=0.,forma=.85,punta=.0,scuro=.0,giu=.5):
    """a spruce: boughs at uneven heights, the lower ones first, so each hangs over the one beneath; the few that come towards us lie in the middle"""
    r=t.r;H=base-cima;f=r.uniform(0,6.28,2);B=[]
    for s in(-1,1):
        y=base
        while y>cima+3:
            q=(y-cima)/H;w=largo*q**forma*(1-.35*max(0,q-.86)/.14)*(1+.16*np.sin(q*23+f[0]*s)+r.normal()*.13);B.append((y,s,max(1.5,w),0,q));y-=passo*(.35+.75*q)*r.uniform(.7,1.4)
    y=base-1
    while y>cima+8:
        q=(y-cima)/H;w=largo*q**forma;B.append((y+1,r.choice([-1,1]),w*r.uniform(.3,.6),r.normal()*w*.2,q));y-=passo*(.35+.75*q)*r.uniform(.6,1.2)*20/max(8,w+6)
    for y,s,w,o,q in sorted(B,key=lambda k:-k[0]):
        if r.random()<rado:continue
        c=luce+.05-.10*q
        if o:fronda(t,cx+o,y,s*w,w*(cade+giu*.5),alto*(.4+.6*q)*.85,R,c+.05+scuro,0)
        else:fronda(t,cx,y-w*cade*.4,s*w,w*cade,alto*(.4+.6*q),R,c-.04*s,punta*(.3+.7*q))
    for i in range(6):t.px(int(cx),int(cima+i),R[2])
    for i in(3,5):t.px(int(cx)-1,int(cima+i),R[3]);t.px(int(cx)+1,int(cima+i+1),R[1])
def bucato(t,x0,y0,x1,y1,n,seme):
    """bits of trunk seen through the crown are painted after it: where the noise opens"""
    return rumore(t.h,t.w,seme,1.6)>n
def attraverso(t,P,l,soglia,seme,**k):
    """the trunk again over the crown, only where the leaves open"""
    g=Tela('tr%d'%seme,t.w,t.h);fusto(g,P,l,**k);m=(g.a[...,3]>0)&(rumore(t.h,t.w,seme,1.7)>soglia);t.a[m]=g.a[m]
# ---- single trees
@fig(64,64)
def abetino(t):fusto(t,[(32,63),(32,20)],(3.4,1),BRUNO);abete(t,32,1,57,29,ABETE,5.4,8.5,.16,.10,forma=.72,punta=2.)
@fig(32,64)
def giovane(t):
    """a birch sapling with its first yellow leaves"""
    r=t.r;fusto(t,[(16,63),(15,40),(16,4)],(2.2,1),(84,62,44))
    for y,s in((40,-1),(35,1),(29,-1),(24,1),(18,-1),(13,1)):fusto(t,[(16,y),(16+s*7,y-8)],(1,1),(84,62,44))
    chioma(t,ordina([q for x,y,a,b in((16,7,5,6),(10,16,6,6),(22,17,6,6),(15,27,9,7),(8,35,5,5),(24,35,5,5)) for q in nuvola(t,x,y,a,b,int(a*b*.36),.12,(1.9,1.6))],r),[(40,34,12),(80,68,30),(122,106,52),(158,142,76),(186,172,106)],seme=600,grana=.5,frange=.5)
def pino(t,x,cima,sotto,nubi,l,seme,R=PINO,piega=1.5,rami=(),alto=ARANCIO,basso=GRIGIO,cambio=.38,fitto=.27,tufo=(3.6,2.1)):
    """a Scots pine: bare trunk, crown in flat clouds; a few dead stubs under it"""
    r=t.r;P=[(x,127),(x+r.normal()*piega,90),(x+r.normal()*piega,sotto),(x+r.normal()*piega,cima+5)]
    die=[q for a in nubi for q in nuvola(t,*a,int(a[2]*a[3]*fitto*.6),-.2,tufo)];chioma(t,ordina(die,r),R,seme=seme,frange=.6,grana=.55)
    for a,b,c,d in rami:fusto(t,[(a,b),((a+c)/2,(b+d)/2+1.5),(c,d)],(2,1),np.array(alto)*.8)
    fusto(t,P,l,basso,alto,cambio)
    for _ in range(5):y=int(r.uniform(sotto+4,sotto+34));s=r.choice([-1,1]);n=int(r.integers(2,5));[t.px(int(x+s*(j+1.5)),y-j//3,np.array(BRUNO)) for j in range(n)]
    for a in sorted(nubi,key=lambda q:q[1]):chioma(t,ordina(nuvola(t,*a,int(a[2]*a[3]*fitto*1.25),.04,tufo),r),R,seme=seme+3,frange=.6,grana=.55)
    attraverso(t,P,(l[0]*.8,l[1]),1.05,seme+5,basso=basso,alto=alto,cambio=cambio)
@fig(64,128)
def conifera_3(t):
    """old pine: thin flat branches in tiers, the light between them"""
    r=t.r;fusto(t,[(31,127),(32,80),(31,3)],(3.2,1.2),(96,88,72),(134,92,60),.45)
    for i,y in enumerate(np.arange(6,90,5.2)):
        w=4+24*min(1,(y/66))**.8*(1 if y<78 else .7)
        for s in(-1,1):
            q=w*r.uniform(.62,1.05);yy=y+r.uniform(-1.5,1.5);fusto(t,[(32,yy),(32+s*q,yy+q*.10)],(1,1),(72,54,36));fronda(t,32+s*2,yy-1.2,s*q,q*.12,2.6,PINO,.05,1.);
            if r.random()<.6:fronda(t,32+s*q*.35,yy-2.6,s*q*.4,.5,2.4,PINO,.12)
    abete(t,31.5,1,12,5,PINO,3,3,.2)
    for y in(98,106,113):s=r.choice([-1,1]);[t.px(32+s*(j+1),y+j//2,BRUNO) for j in range(4)]
@fig(64,128)
def conifera_4(t):pino(t,33,1,50,[(32,7,13,6),(18,16,12,5),(46,15,12,5),(32,24,17,6),(10,30,8,4),(53,29,9,4),(22,37,14,5),(44,39,14,5),(12,46,9,4),(54,48,8,4),(32,49,9,4)],(4.4,2.6),610,rami=((33,52,16,44),(33,48,50,42),(33,38,14,30),(33,34,51,28)))
@fig(64,128)
def conifera_5(t):pino(t,32,1,42,[(32,6,10,5),(22,14,10,5),(43,14,9,5),(32,22,15,5),(12,27,9,4),(53,29,8,4),(26,34,12,4),(41,38,8,4),(24,45,6,3),(38,52,6,3)],(3.8,2.2),620,rami=((32,40,13,29),(32,37,52,30),(32,56,38,52)))
@fig(64,128)
def conifera_6(t):fusto(t,[(32,127),(32,20)],(4.2,1),(104,90,72));abete(t,32,2,117,28,ABETE,5.2,8.5,.26,.10,forma=.84,punta=1.)
@fig(64,128)
def conifera_7(t):fusto(t,[(32,127),(32,20)],(4.2,1),BRUNO);abete(t,32,3,121,30,PINO,8.6,8,.44,-.06,.0,forma=.95,punta=7.)
@fig(32,64)
def conifera_8(t):
    g=Tela('conifera_8',64,128);fusto(g,[(33,127),(32,60),(32,5)],(4.2,1.2),(98,84,68));abete(g,32,1,86,29,ABETEB,5.8,6,.14,.0,.05,forma=.62,punta=1.)
    for y in(92,97):fronda(g,33,y,-7,2,3,ABETEB,-.1)
    metti(t,g)
def betulla(t,x,nubi,l,R,seme,rami=(),soglia=.35,fitto=.34,tufo=(2.5,2.1),luce=.04,pende=(),c=BIANCO):
    """a birch: white trunk with black bands, showing here and there through small leaves; thin twigs that hang"""
    r=t.r;P=[(x,127),(x+r.normal()*1.2,86),(x+r.normal()*1.5,48),(x+r.normal()*1.5,6)]
    chioma(t,ordina([q for a in nubi for q in nuvola(t,*a,int(a[2]*a[3]*fitto*.55),-.24+luce,tufo)],r),R,seme=seme,frange=.62,grana=.5)
    for a,b,u,v in rami:fusto(t,[(a,b),((a+u)/2,(b+v)/2+1),(u,v)],(1.4,1),np.array((120,112,102)))
    fusto(t,P,l,c,betulla=True)
    H=max(a[1]+a[3] for a in nubi)
    for a in sorted(nubi,key=lambda q:q[1]):chioma(t,ordina(nuvola(t,*a,int(a[2]*a[3]*fitto*1.15),.06+luce-.10*a[1]/H,tufo),r),R,seme=seme+3,frange=.62,grana=.5)
    for a,y,n in pende:
        for j in range(n):
            if r.random()<.8:t.px(int(a+.8*np.sin(j*.5)),y+j,np.array(R[2+(j%3==0)])*r.uniform(.85,1.1))
    attraverso(t,P,(l[0]*.85,l[1]),soglia,seme+5,basso=c,betulla=True)
def ricadute(r,cx,w,y,n):return [(cx+r.uniform(-w,w),int(y+r.uniform(-8,3)),int(r.integers(5,11))) for _ in range(n)]
@fig(32,64)
def betulla_2(t):
    g=Tela('betulla_2',64,128);betulla(g,32,[(33,9,9,8),(27,23,13,10),(42,28,13,10),(31,42,17,11),(18,56,11,10),(46,58,12,10),(32,68,16,11),(24,83,11,9),(40,84,10,8),(32,95,7,7)],(3.2,1.4),BET,640,soglia=.9,c=(150,148,130));metti(t,g)
@fig(64,128)
def betulla_9(t):betulla(t,33,[(34,8,9,7),(25,19,11,8),(43,22,11,9),(32,34,15,10),(17,43,9,8),(47,46,11,9),(29,56,14,9),(20,66,9,6),(42,66,10,7)],(4.4,2),BETS,650,((33,60,18,44),(33,56,48,42),(33,40,44,24)),.15,pende=ricadute(np.random.default_rng(651),32,17,70,9))
@fig(64,128)
def betulla_10(t):betulla(t,33,[(35,8,11,7),(24,18,12,8),(44,22,12,8),(13,32,10,7),(33,34,15,9),(52,38,10,7),(26,48,12,8),(44,52,11,8),(34,61,11,6)],(4.6,2),BETS,660,((33,54,14,34),(33,50,52,40),(33,34,45,22)),.2,luce=-.02,pende=ricadute(np.random.default_rng(661),32,15,64,7))
@fig(64,128)
def betulla_11(t):betulla(t,32,[(33,8,10,7),(24,20,12,9),(43,22,12,9),(32,36,17,10),(15,44,10,9),(49,48,11,9),(30,58,17,10),(13,68,9,8),(47,70,12,8),(28,78,12,7)],(3.8,1.6),BETV,670,((32,66,14,50),(32,60,50,48)),.55,pende=ricadute(np.random.default_rng(671),30,20,80,9))
@fig(64,128)
def betulla_12(t):betulla(t,32,[(32,8,11,7),(20,20,12,9),(43,21,12,9),(31,34,18,10),(14,46,10,10),(50,48,10,10),(32,56,18,11),(15,68,10,9),(48,70,11,9),(30,80,16,9)],(4.,1.7),BETO,680,((32,70,15,52),(32,64,50,50)),.5,pende=ricadute(np.random.default_rng(681),32,22,84,12))
@fig(64,128)
def betulla_13(t):betulla(t,32,[(32,8,6,7),(28,20,9,8),(38,24,10,9),(31,38,15,10),(20,52,12,10),(44,54,12,10),(32,66,19,11),(15,80,12,10),(49,82,13,10),(31,92,18,10),(14,103,11,7),(48,104,12,7)],(3.8,1.4),BETO,690,((32,90,14,72),(32,84,50,70)),.55,luce=-.03,pende=ricadute(np.random.default_rng(691),32,24,106,12))
# ---- the woods: they tile left-right, so all wraps; drawn at 128 and set at the size the list asks
def metti(t,g):
    """the big drawing in t, at the size t asks"""
    if t.w==g.w:t.a[:]=g.a;return
    q=g.w//t.w;z=g.a.reshape(t.h,q,t.w,q,4);p=z[...,3:]/255;n=p.sum((1,3));t.a[...,:3]=(z[...,:3]*p).sum((1,3))/np.maximum(n,1e-6);t.a[...,3]=np.where(n[...,0]>=q*q*.42,255,0)
    m=t.a[...,3]>0;b=t.a[...,:3]*m[...,None];w=morbido(m.astype(float),.9);f=np.dstack([morbido(b[...,i],.9) for i in range(3)])/np.maximum(w,.05)[...,None];t.a[...,:3]=np.where(m[...,None],np.clip(t.a[...,:3]+.35*(t.a[...,:3]-f),4,255),0)
def buio(t,Y,c,seme,alto=1.15,basso=.5):
    """the dark inside of the wood, its upper edge ragged; faint far trunks in it"""
    z=rumore(t.h,t.w,seme,2.4)[64];y=np.arange(t.h)[:,None];m=y>Y+7*z[None]+2*rumore(t.h,t.w,seme+1,.8);k=np.interp(np.arange(t.h),(Y,t.h),(alto,basso))[:,None]*(1+.16*rumore(t.h,t.w,seme+2,5,.8)+.12*rumore(t.h,t.w,seme+3,1.));t.a[m,:3]=(np.array(c,float)*k[...,None])[m];t.a[m,3]=255
def piede(t,R,seme,n=60,y=122,luce=-.12,su=5.):giro(t,[(t.r.uniform(0,t.w),y+3*np.sin(i)+t.r.normal()*2,5.2,su*.8,luce) for i in range(n)],R,seme)
def fila(r,n,scarto=.28):return [(i+.5+r.uniform(-scarto,scarto))*128/n for i in range(n)]
@fig(128,128)
def abetaia(t):
    """THE spruce wood: pointed tops in ranks, almost black at the foot"""
    r=t.r;buio(t,44,(24,25,12),700)
    for n,cima,R,l,w,b in((8,(1,13),ABETES,-.10,20,104),(8,(8,24),ABETES,.0,20,120),(6,(26,50),ABETE,-.03,21,130)):
        for x in r.permutation(fila(r,n)):abete(t,x,r.uniform(*cima),b,w*r.uniform(.85,1.15),R,5.,7.5,.32,l,forma=.62,giu=.6,punta=1.)
    velo(t,60,128,.62);piede(t,MIRTO,706,46,126,-.2,4)
@fig(128,128)
def bosco_scuro(t):
    """spruce and pine, thin grey trunks in a dark foot"""
    r=t.r;buio(t,40,(27,25,20),710,1.1,.42)
    for x in fila(r,6):abete(t,x,r.uniform(2,26),84,14*r.uniform(.85,1.1),ABETEB,4.,6.5,.26,-.04,.06,forma=.66)
    for x in fila(r,22,.4):fusto(t,[(x,128),(x+r.normal(),84),(x+r.normal()*2,58)],(r.choice([1.6,2.2,2.8]),1.4),np.array((112,106,92))*r.uniform(.5,1.05))
    for x in fila(r,5):
        y=r.uniform(12,34);giro(t,[q for a in((0,0,10,5),(-6,9,9,4),(7,11,9,4),(0,19,13,5),(-8,28,8,4),(8,30,8,4)) for q in nuvola(t,x+a[0],y+a[1],a[2],a[3],int(a[2]*a[3]*.24),.02,(4.,2.8))],PINOB,714,frange=.48,grana=.6)
    y=np.arange(128)[:,None];velo(t,70,128,.66);piede(t,MIRTO,716,60,125,-.1,5)
def corona(t,x,y,R,seme,k=1.,luce=.0,tufo=(3.5,2.2),fitto=.28):
    giro(t,[q for a in((0,0,8,5),(-7,8,8,4),(8,9,8,4),(0,16,13,5),(-9,24,8,4),(9,26,8,4),(0,31,9,4)) for q in nuvola(t,x+a[0]*k,y+a[1]*k,a[2]*k,a[3]*k,int(a[2]*a[3]*k*k*fitto),luce-.0025*a[1],tufo)],R,seme,frange=.6,grana=.55)
@fig(128,128)
def pineta(t):
    """tall pines: bare trunks one sees between, crowns in the upper half"""
    r=t.r;T=[(x,(2,17,7,24,3,13,20)[i]+r.uniform(-1,2),r.uniform(2.4,3.6),i%3!=1) for i,x in enumerate(fila(r,7,.22))]
    for x in fila(r,5,.35):fusto(t,[(x,128),(x+r.normal()*2,60)],(1.7,1.4),(74,66,50));corona(t,x,r.uniform(22,30),PINOB,720,.9,-.14)
    for x,y,l,v in T:fusto(t,[(x,128),(x+r.normal()*1.2,84),(x+r.normal()*1.5,y+8)],(l,l*.6),(126,114,92),(172,136,104) if v else (128,112,84),.32)
    for i,(x,y,l,v) in enumerate(T):corona(t,x,y,(PINO,PINOB,PINO)[i%3],724+i,1.08,.05)
    piede(t,MIRTO,729,26,128,-.1,3)
def betulle_(t,n,cime,R,luce,k=1.):
    r=t.r;T=[(x,r.uniform(*cime),r.uniform(1.7,2.9)) for x in fila(r,n,.3)];P=[]
    for i,(x,y,l) in enumerate(T):P.append([(x,128),(x+r.normal()*1.5,86),(x+r.normal()*3,y+10)]);fusto(t,P[-1],(l,l*.5),(182,180,166),betulla=True)
    return T,P
def foglie(t,x,y,nubi,R,seme,luce,tufo=(2.7,2.2),fitto=.30):giro(t,[q for a in nubi for q in nuvola(t,x+a[0],y+a[1],a[2],a[3],int(a[2]*a[3]*fitto),luce-.002*a[1],tufo)],R,seme,frange=.62,grana=.5)
@fig(128,128)
def betulle(t):
    """THE birch wood: many thin white trunks before a dark inside"""
    r=t.r;buio(t,34,(30,36,20),730,1.15,.5)
    for x in fila(r,8):foglie(t,x,r.uniform(4,22),((0,0,8,6),(-5,11,8,6),(6,13,8,6),(0,24,11,7)),BETG,731,-.06)
    for x in fila(r,15,.42):fusto(t,[(x,128),(x+r.normal()*1.5,84),(x+r.normal()*3,46)],(1.8,1.2),np.array((150,150,136))*r.uniform(.5,.85),betulla=True)
    T,P=betulle_(t,11,(4,22),BET,.0)
    for i,(x,y,l) in enumerate(T):
        if i%2==0 or r.random()<.3:foglie(t,x,y+8,((0,0,7,6),(-6,12,7,5),(6,15,7,6),(0,28,9,6)),(BETG,BETS,BETG)[i%3],735,.02,fitto=.2)
    for x in r.uniform(0,128,12):foglie(t,x,r.uniform(58,84),((0,0,7,4),),BETS,739,-.08)
    velo(t,84,128,.8);piede(t,MIRTO,741,52,125,-.05,5)
@fig(128,128)
def betulle_rade(t):
    """open birch wood: the sky between the trunks"""
    r=t.r;T,P=betulle_(t,8,(2,16),BETO,0)
    for x in fila(r,4):fusto(t,[(x,128),(x+r.normal()*3,50)],(1.6,1.2),(120,104,76))
    for i,(x,y,l) in enumerate(T):foglie(t,x,y,((0,0,6,5),(-6,10,8,6),(7,12,8,6),(0,24,12,7),(-8,36,8,6),(8,40,8,6),(0,50,8,5),(-4,61,6,4)),(BETO,BET,BETS,BETO)[i%4],745+i,.0)
    for i,p in enumerate(P):attraverso(t,p,(2.4,1.4),.95,755+i,basso=(196,190,172),betulla=True)
def folte(t):
    r=t.r;T,P=betulle_(t,8,(2,16),BETO,0)
    for i,(x,y,l) in enumerate(T):foglie(t,x,y,((0,0,6,5),(-6,10,8,6),(7,12,8,6),(0,24,12,7),(-8,36,8,6),(8,40,8,6),(0,50,10,6),(-7,62,8,6),(7,68,9,6),(0,80,10,6)),(BETO,BET,BETS,BET)[i%4],745+i,.0,fitto=.27)
    for i,p in enumerate(P):attraverso(t,p,(2.6,1.4),.55,765+i,basso=(196,190,172),betulla=True)
F['betulle_folte']=(128,128,folte)
def siepone(t,lato):
    """low willow and juniper along the road; lato -1 / 1 = a rounded end at the left / right, 0 = goes on"""
    k=Tela('cespugli',128,64);r=k.r
    prof=lambda x:5+5*np.sin(x*.0982+.6)+4*np.sin(x*.245+2)+(0 if lato==0 else 40*np.clip(1-(x if lato<0 else 128-x)/26,0,1)**2.2)
    c=[]
    for _ in range(520):
        x=r.uniform(0,128);y=prof(x)+3+r.random()**.9*(62-prof(x));q=(y-prof(x))/64
        if lato and (x if lato<0 else 128-x)<7:continue
        c.append((x,y,3.8,3.,.10-.34*q+.08*np.sin(x*.4+y*.2)+r.uniform(-.08,.08)))
    for x in range(128):
        y=int(prof(x)+7+2*np.sin(x*1.3))
        if not(lato and (x if lato<0 else 128-x)<9):k.rect(x,y,x+1,64,np.array((30,33,15))*(1+.2*np.sin(x*.7)))
    for R,p in((MIRTO,0),(BETS,1)):chioma(k,ordina([q for i,q in enumerate(c) if (i%3==0)==(p==1)],r),R,giro=lato==0,seme=770+p,frange=.55,grana=.55)
    for _ in range(26):
        x=r.uniform(8,120);y=int(prof(x)+r.uniform(8,40));n=int(r.integers(4,10));[k.px(int(x+j*.3),y-j,(104,88,60)) for j in range(n) if k.a[min(63,max(0,y-j)),min(127,int(x+j*.3)),3]]
    metti(t,k)
for _n,_l in(('cespugli_a',-1),('cespugli_b',0),('cespugli_c',1)):F[_n]=(64,32,lambda t,l=_l:siepone(t,l))
# ---- not on the disc: low plants
def felce(t,x,y,lungo,ang,R,luce=0.):
    """one fern frond: an arching rib, leaflets that shorten to the tip"""
    r=t.r;X,Y=float(x),float(y);n=int(lungo);T=np.array(R,float)
    for i in range(n):
        u=i/n;a=ang+np.sign(np.cos(ang)+1e-6)*-1.25*u*u*(1 if abs(np.cos(ang))>.12 else .3);X+=np.cos(a)*.95;Y-=np.sin(a)*.95;w=3.4*np.sin(np.pi*min(1,.18+.85*u))
        for s in(-1,1):
            for j in np.arange(0,w,.8):
                k=np.clip(luce+.62+(.16 if s>0 else -.14)-.10*j+.10*u+(-.18 if i%2 else .06),0,1)*(len(T)-1);p=min(int(k),len(T)-2);t.px(int(X+s*np.sin(a)*j*.9),int(Y+s*np.cos(a)*j*.9+j*.25),T[p]*(1-(k-p))+T[p+1]*(k-p))
        t.px(int(X),int(Y),T[2])
@fig(64,64)
def siepe(t):
    """undergrowth at the foot of the wood: bilberry, ferns, a few spruce saplings, dead sticks; tiles left-right"""
    r=t.r;z=16+0*r.random();giro(t,[(x,r.uniform(30,62)+3*np.sin(x/64*12.56),5.4,4.4,-.10+r.uniform(-.08,.08)) for x in r.uniform(0,64,64)],MIRTO,780,frange=.5,grana=.55)
    for x,y,w in((11,10,9),(46,17,8),(30,28,7)):abete(t,x,y,58,w,ABETE,3.4,5,.3,.02,forma=.8)
    for _ in range(12):
        x=r.uniform(0,64);h=r.uniform(16,38);s=r.normal()*.3
        for j in np.arange(0,h,.7):t.px(int(x+s*j)%64,int(63-j),np.array((118,100,72))*(.5+.5*j/h))
    giro(t,[(r.uniform(0,64),r.uniform(52,63),5,4,-.02) for _ in range(30)],MIRTO,785,frange=.5,grana=.55)
    for x,a in((22,1.9),(24,1.3),(26,.9),(20,2.4),(55,1.9),(57,1.2),(59,.8),(53,2.4),(2,1.2),(3,.8)):felce(t,x,61+r.integers(0,3),r.uniform(10,19),a+r.normal()*.12,FELCE,-.32)
@fig(64,32)
def ciuffo_a(t):
    """tall grass: green at the foot, straw tips with seeds"""
    lame(t,86,[(82,88,26),(68,76,20),(98,98,36)],23,.34);lame(t,64,[(118,112,52),(104,100,44),(132,122,66)],29,.32,semi=(142,126,78))
@fig(64,32)
def ciuffo_b(t):
    """bilberry with heather in flower: small leaves, dull purple spikes"""
    r=t.r;chioma(t,ordina(nuvola(t,32,23,25,8,120,-.02,(2.8,2.3))+[(x,30,3,2.6,-.2) for x in np.arange(8,57,2.4)],r),MIRTO,seme=790,frange=.5,grana=.5)
    for _ in range(64):
        x=32+r.normal()*13;h=int(r.integers(5,11));y=int(31-(18-abs(x-32)*.35)*r.uniform(.3,1));c=np.array([(124,84,96),(108,72,84),(140,100,106),(110,86,62)][r.integers(4)])*r.uniform(.85,1.1)
        for j in range(h):
            if 0<=y+j<32:t.px(int(x+(j%2)*(j<h*.6)),y+j,c if j<h*.6 else np.array((74,66,36)))
@fig(64,32)
def cespi(t):
    """ferns round a rotten stump"""
    r=t.r;giro_=ordina(nuvola(t,32,25,27,7,110,-.06,(3.,2.5))+[(x,29,3.4,3,-.2) for x in np.arange(6,59,2.2)],r);chioma(t,giro_,MIRTO,seme=795,frange=.55,grana=.5)      # a mound of leaves: bare fronds round a stump read as a cut-out
    t.poly([(27,31),(28,17),(30,15),(33,17),(36,14),(38,17),(39,31)],(84,68,52));t.poly([(28,17),(30,15),(33,17),(36,14),(38,17),(35,19),(31,19)],(112,96,72));t.rect(36,18,39,31,(56,44,34));t.rect(31,20,32,31,(62,50,38))
    for x,y in((28,20),(29,24),(34,22)):t.rect(x,y,x+2,y+2,(92,98,42))
    for x,a,l in((30,2.7,26),(35,.45,26),(31,2.35,27),(34,.8,27),(30,2.,25),(35,1.15,25),(18,2.4,15),(46,.7,15),(20,1.4,16),(45,1.8,15),(24,2.6,17),(41,.55,17)):felce(t,x,31,l*r.uniform(.55,.8),a+r.normal()*.1,FELCE,-.24+r.uniform(-.1,.1))
@fig(64,32)
def sassi(t):
    """granite: grey, pink in the light, lichen and moss, grass at the foot"""
    r=t.r
    for cx,cy,a,b,k in((22,19,17,14,1.),(46,24,13,9,1.08),(33,28,9,5.5,.86),(58,29,5.5,4,1.),(5,29,5,4,.96)):
        f=r.uniform(0,6.28,3);yy,xx=np.mgrid[:32,:64]+.5;dx,dy=(xx-cx)/a,(yy-cy)/b;g=np.arctan2(dy,dx);d=np.maximum(np.abs(dx*.92+dy*.3),np.abs(dy*.95-dx*.25))*.5+np.hypot(dx,dy)*.58+.05*np.sin(3*g+f[0])+.04*np.sin(5*g+f[1]);m=d<1
        z=dy+.35*dx+.10*rumore(32,64,800,3);v=k*np.where(z<-.3,1.22,np.where(dx>.3,.62,.9))*(1+.06*rumore(32,64,801,.6)+.07*rilievo(rumore(32,64,802,1.4)));c=np.array((112,110,110))*v[...,None];l=(rumore(32,64,803,1.5)>1.05)&(z<.2);c[l]=(156,156,146);l=(rumore(32,64,804,2.)-1.2*dy>1.2)&(z<-.2);c[l]=c[l]*.35+np.array((84,88,34))*.65;t.a[m,:3]=c[m];t.a[m,3]=255
    lame(t,34,[(82,84,30),(126,110,62),(98,92,40)],10,.3,folte=2.)
