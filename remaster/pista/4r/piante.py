"""piante.py: all that grows, seen from the side: gum trees (pale smooth trunks, crowns in separate clouds at the ends of the branches), she-oaks and cypress pines in the place of the
disc's conifers, saltbush, wattle, spinifex, the woods. Tufts of leaves from the back to the front, lit from the upper left. Alpha only 0 or 255."""
from comune import *
F={}
def fig(w,h):
    def d(f):F[f.__name__]=(w,h,f);return f
    return d
GOMMA=[(18,24,12),(38,50,23),(62,78,36),(92,106,55),(130,138,86)]             # gum leaves: grey-green, warm in the light
GOMMAG=[(22,24,10),(46,52,20),(70,84,29),(100,112,46),(140,144,80)]           # the same, yellower
GOMMAB=[(17,25,17),(36,50,32),(60,78,50),(92,108,76),(134,144,110)]           # bluer
CASUARINA=[(12,20,9),(24,38,16),(40,56,24),(62,76,36),(92,100,54)]            # she-oak: dark, fine
CIPRESSO=[(11,21,9),(20,38,14),(33,56,20),(52,76,30),(80,100,46)]
MULGA=[(19,23,10),(38,46,19),(60,71,31),(88,97,47),(126,128,76)]
SALINA=[(26,30,20),(50,56,38),(78,84,58),(108,112,82),(142,142,110)]          # saltbush
VERDE=[(16,24,8),(34,48,16),(58,74,26),(88,102,42),(122,130,66)]
SCURO=[(11,18,8),(22,35,13),(36,54,20),(55,74,31),(84,98,50)]
BIANCA=(168,158,138);ROSATA=(158,128,100);BRUNA=(96,72,50);NERA=(66,52,40)
def ordina(c,r,q=3.):return sorted(c,key=lambda z:z[1]+r.normal()*q)
def ramo(t,p,q,l,c,curva=.0):
    m=((p[0]+q[0])/2+curva*abs(q[1]-p[1]),(p[1]+q[1])/2);tronco(t,[p,m,q],l,c,.05)
def gomma_(t,nubi,rami,tronchi,R,c=BIANCA,seme=600,base=NERA,fitto=20,tufo=(4.6,3.6),frange=.42,luce=.08):
    """a gum tree: tronchi = [(points, widths)], rami = [(from, to, widths)], nubi = [(x,y,rx,ry)] clouds of leaves; some behind the branches, most before. Bark dark at the foot"""
    r=t.r;H=t.h
    top=min(y-b for x,y,a,b in nubi);alto=max(y+b for x,y,a,b in nubi)-top
    def nube(x,y,a,b,k):return folla(r,max(6,int(fitto*a*b/90*k)),ellisse(x,y,a*.86,b*.8),*tufo,luce-.10*(y-top)/alto)
    dietro=[q for n in nubi for q in nube(*n,.45)];chioma(t,[(x,y,a,b,l-.2) for x,y,a,b,l in ordina(dietro,r)],R,seme=seme,frange=frange,grana=.7)
    for p,l in tronchi:tronco(t,p,(l[0]*.74,l[1]*.8),c,.05)
    for p,q,l in rami:ramo(t,p,q,l,np.array(c)*.86,r.normal()*.08)
    m=t.a[...,3]>0;y=np.arange(H)[:,None]
    if base is not None:
        k=np.clip((y-(H-20)+3*rumore(H,t.w,seme+9,1.2))/14,0,1)*.7*m*(y>H*.6);t.a[...,:3]=t.a[...,:3]*(1-k[...,None])+np.array(base)*.8*k[...,None]
    for n in sorted(nubi,key=lambda q:q[1]):chioma(t,ordina(nube(*n,1.),r),R,seme=seme+3,frange=frange,grana=.7)
@fig(64,128)
def albero_32(t):
    """river gum: full drooping crown almost to the ground"""
    gomma_(t,[(32,16,16,12),(19,34,14,14),(45,36,14,15),(31,46,16,13),(16,60,12,13),(48,64,12,14),(32,72,17,14),(20,86,11,11),(43,90,12,11)],[((32,96),(18,62),(3,1.5)),((32,90),(47,64),(3,1.5))],[([(31,127),(32,100),(32,40)],(6,2.5))],GOMMAB,ROSATA,610)
@fig(64,128)
def albero_33(t):
    gomma_(t,[(31,14,14,11),(20,30,13,12),(43,32,14,13),(31,46,16,12),(18,58,11,10),(46,60,12,11),(32,72,13,10)],[((32,92),(16,56),(2.5,1.2)),((32,88),(48,56),(2.5,1.2)),((32,80),(22,30),(2,1))],[([(31,127),(32,96),(31,30)],(5,2))],GOMMAB,BIANCA,620)
@fig(64,128)
def albero_34(t):
    """flat umbrella crown on a long bent trunk"""
    gomma_(t,[(30,12,18,8),(16,22,13,8),(46,20,14,8),(32,28,20,8),(50,31,10,6),(12,31,9,5)],[((37,50),(18,28),(3,1.5)),((37,46),(50,26),(3,1.5))],[([(42,127),(39,98),(41,78),(36,54),(33,24)],(6,3))],VERDE,ROSATA,630)
def conica(t,R,cima,base,largo,seme,piani=0,passo=3.,tufo=(3.6,3.),fusto=BRUNA,rado=0.,grana=.7):
    """she-oak and cypress pine: a pointed crown of short drooping shoots, uneven, here and there a gap"""
    r=t.r;cx=t.w/2;tronco(t,[(cx,t.h-1),(cx,cima+8)],(3.6*t.w/64+.6,1),fusto);c=[];f=r.uniform(0,6.28,3)
    for y in np.arange(cima+2,base,passo):
        q=(y-cima)/(base-cima);w=largo*(q**.72)*(1-.35*max(0,q-.86)/.14)
        if piani:w*=.66+.34*((y-cima)/(base-cima)*piani%1)
        for s in(-1,1):
            b=w*(1+.13*np.sin(q*17+f[0]*s)+.12*np.sin(q*31+f[1]*s))
            n=max(1,int(b/2.6))
            for i in range(n):
                if r.random()<rado:continue
                d=(i+r.random())/n*b;c.append((cx+s*d,y+d*.22+r.normal(),tufo[0],tufo[1],.12-.10*s*d/largo-.05*q+r.uniform(-.1,.1)))
    chioma(t,ordina(c,r,2),R,seme=seme,frange=.44,grana=grana,allunga=.6)
@fig(64,128)
def albero_35(t):conica(t,CIPRESSO,2,113,28,640,7)
@fig(64,128)
def albero_36(t):conica(t,CASUARINA,2,122,29,650,0,3.2,(4.2,4.2))
@fig(64,128)
def albero_37(t):
    gomma_(t,[(30,12,13,9),(20,24,12,9),(41,26,12,9),(29,38,15,9),(15,50,10,8),(46,48,12,9),(32,56,11,7),(17,68,8,5),(46,66,8,5)],[((32,84),(15,60),(2,1)),((32,80),(48,54),(2,1)),((32,66),(20,28),(1.8,1)),((32,62),(42,28),(1.8,1))],[([(33,127),(32,90),(31,30)],(4,1.8))],GOMMA,BIANCA,660,fitto=16)
@fig(32,64)
def giovane_a(t):conica(t,VERDE,1,59,15,670,6,1.9,(1.8,1.5),rado=.25,grana=.45)
@fig(32,64)
def giovane_b(t):conica(t,CIPRESSO,1,60,15,680,6,2.,(1.8,1.5),rado=.3,grana=.45)
@fig(64,128)
def eucalipto_40(t):
    """round crown on a long bare trunk"""
    gomma_(t,[(33,12,15,9),(18,24,13,10),(47,25,14,11),(32,34,18,11),(13,40,11,9),(51,42,11,9),(33,52,16,10),(19,58,9,6),(47,58,9,6)],[((34,80),(16,48),(2.8,1.2)),((34,76),(50,48),(2.8,1.2))],[([(34,127),(34,84),(33,34)],(4.6,2.2))],GOMMAG,ROSATA,690)
@fig(64,128)
def eucalipto_41(t):
    """ghost gum: white trunk, clouds of leaves one over the other"""
    gomma_(t,[(28,9,14,7),(47,17,13,7),(14,21,12,7),(33,28,16,7),(51,36,11,6),(19,40,14,7),(37,48,12,6),(26,59,7,4)],[((32,70),(16,42),(3,1.4)),((32,64),(50,36),(3,1.4)),((32,48),(16,22),(2.2,1)),((32,42),(46,18),(2.2,1))],[([(31,127),(32,92),(34,64),(30,14)],(6.5,2))],GOMMA,(196,186,164),700,fitto=16)
@fig(64,128)
def eucalipto_42(t):
    """great gum leaning right, pale forked limbs"""
    gomma_(t,[(27,11,15,9),(14,24,11,8),(38,22,13,9),(28,36,14,8),(51,42,12,8),(12,42,9,6),(45,56,14,8),(57,56,7,6)],[((27,58),(14,32),(2.6,1.2)),((28,54),(36,24),(2.4,1.2)),((27,82),(46,56),(3.4,1.6)),((40,64),(54,44),(2,1))],[([(27,127),(25,94),(28,62),(27,18)],(5.5,2))],GOMMA,(188,176,152),710,fitto=16)
@fig(64,128)
def eucalipto_43(t):
    """mallee: several trunks from one foot, airy crown"""
    gomma_(t,[(22,10,12,8),(41,14,14,9),(12,26,11,9),(30,28,14,9),(52,32,10,9),(18,44,13,9),(42,46,13,9),(9,56,8,7),(54,56,8,7),(29,58,10,6)],[((22,70),(10,42),(2,1)),((44,74),(54,46),(2,1))],[([(31,127),(28,104),(20,72),(20,16)],(3.6,1.4)),([(32,127),(33,96),(31,60),(32,22)],(3.4,1.4)),([(33,127),(38,102),(45,70),(44,20)],(3.6,1.4))],VERDE,ROSATA,720,fitto=15)
@fig(64,128)
def eucalipto_44(t):
    """thin trunk, small airy crown"""
    gomma_(t,[(28,9,13,6),(45,14,11,6),(13,20,10,6),(31,24,13,6),(51,29,10,6),(15,35,11,6),(36,40,13,6),(22,51,11,6),(46,50,9,5)],[((32,68),(16,38),(2,1)),((32,62),(50,32),(2,1)),((32,46),(15,22),(1.6,1)),((32,40),(45,16),(1.6,1))],[([(32,127),(33,86),(32,14)],(3.6,1.5))],GOMMAG,(150,134,110),730,fitto=17)
@fig(64,128)
def eucalipto_45(t):
    gomma_(t,[(32,10,11,8),(20,24,13,10),(45,25,13,10),(32,34,17,11),(13,42,11,9),(51,42,11,9),(32,52,18,10),(22,63,10,6),(43,62,10,6)],[((33,80),(18,54),(2.4,1.2)),((33,76),(47,54),(2.4,1.2))],[([(33,127),(33,84),(32,34)],(4,2))],MULGA,BRUNA,740)
@fig(64,128)
def eucalipto_46(t):
    """very tall: flat crown, straight trunk"""
    gomma_(t,[(28,8,16,7),(46,15,14,7),(13,17,11,6),(32,23,19,8),(51,28,10,6),(17,31,12,6),(40,36,13,6)],[((36,56),(16,30),(2.6,1.2)),((36,50),(50,28),(2.4,1.2))],[([(37,127),(36,80),(35,22)],(4.6,2.6))],GOMMA,ROSATA,750)
# ---- bushes
def cuscino(t,cx,cy,ax,ay,R,seme,n=70,tufo=(5.5,4.6),frange=.38,luce=-.02,piede=True,grana=.7):
    c=folla(t.r,n,ellisse(cx,cy,ax-tufo[0]*.7,ay-tufo[1]*.7),*tufo,luce)
    if piede:c+=[(x,t.h-3,tufo[0],tufo[1],-.16) for x in np.arange(cx-ax*.72,cx+ax*.72,tufo[0]*.9)]
    chioma(t,ordina(c,t.r,2),R,seme=seme,frange=frange,grana=grana)
@fig(64,64)
def arbusto_a(t):
    """mulga: forked grey trunk, crown in flat sprays"""
    gomma_(t,[(34,9,14,7),(18,20,12,7),(47,21,13,8),(32,28,16,7),(9,30,8,5),(55,36,7,5),(38,38,10,5)],[((33,48),(12,28),(2.4,1)),((34,46),(52,32),(2.4,1))],[([(38,63),(35,50),(30,24)],(4,1.6)),([(38,63),(40,48),(44,20)],(3,1.4))],MULGA,(112,92,72),760,base=None)
@fig(64,64)
def arbusto_b(t):
    gomma_(t,[(41,9,13,7),(24,15,12,7),(48,23,12,8),(12,29,11,6),(32,28,14,7),(56,35,7,4),(26,38,9,5),(43,37,9,5)],[((30,48),(10,30),(2.4,1)),((36,46),(54,34),(2.4,1))],[([(33,63),(30,48),(24,18)],(3.4,1.4)),([(34,63),(38,46),(44,14)],(3.6,1.5))],MULGA,(120,96,72),770,base=None)
@fig(64,64)
def cespuglio_a(t):cuscino(t,32,35,31,31,GOMMA,780,96)
@fig(32,32)
def cespuglio_b(t):cuscino(t,16,17,16,15,GOMMA,790,80,(2.4,2.1),.5,grana=.45)
@fig(64,64)
def cespuglio_c(t):
    """wattle: narrower at the top, a few yellow heads"""
    r=t.r;c=[]
    for _ in range(105):
        q=r.random();w=26*(.34+.66*q**.7);c.append((32+r.uniform(-1,1)*(w-4),4+q*55,5,4.4,.1-.12*q+r.uniform(-.09,.09)))
    chioma(t,ordina(c,r,2),GOMMAG,seme=800,frange=.4,grana=.7)
    for _ in range(46):
        x,y=int(r.uniform(8,56)),int(r.uniform(5,46))
        if t.a[y,x,3]:t.px(x,y,np.array((168,140,44))*r.uniform(.8,1.05))
@fig(64,32)
def cespuglio_d(t):cuscino(t,32,17,32,15,GOMMAG,810,86,(4.6,3.6),.42)
@fig(64,64)
def cespuglio_e(t):
    """bush in tiers"""
    r=t.r;tronco(t,[(32,63),(32,20)],(4,2),BRUNA);c=[]
    for y,w in((8,11),(19,18),(31,23),(43,28),(54,27)):c+=[(32+u*w+r.normal(),y+abs(u)*4+r.normal()*1.4,5.4,4,.14-.0035*y-.08*u+r.uniform(-.07,.07)) for u in np.linspace(-.86,.86,int(w*.75))]
    chioma(t,ordina(c,r,1.5),MULGA,seme=820,frange=.42,grana=.7)
@fig(32,32)
def cespuglio_f(t):cuscino(t,16,17,16,15,SCURO,830,80,(2.4,2.1),.56,grana=.45)
@fig(32,32)
def cespuglio_g(t):
    cuscino(t,17,20,15,12,CASUARINA,840,70,(2.4,2.1),.5,grana=.45);chioma(t,nuvola(t,10,7,5,7,16,.02,(2.3,2.)),CASUARINA,seme=845,frange=.5,grana=.45)
@fig(64,32)
def cespuglio_h(t):cuscino(t,32,22,30,21,GOMMAG,850,104,(4.4,3.6),.34)
# ---- the woods: they tile left-right, so all wraps
def giro(t,c,R,seme,q=2,**k):chioma(t,ordina(c,t.r,q),R,giro=True,seme=seme,grana=.7,**k)
def fusto(t,x,y0,y1,l,c,storto=2.):
    r=t.r;P=[(x,y1),(x+r.normal()*storto,(y0+y1)/2),(x+r.normal()*storto,y0)]
    for d in(-t.w,0,t.w):
        if -8<x+d<t.w+8:tronco(t,[(a+d,b) for a,b in P],l,c,.05)
def nuvola(t,x,y,a,b,n,luce,tufo=(4.8,3.8)):return folla(t.r,n,ellisse(x,y,a,b),*tufo,luce)
def fondo(t,y0,c,alto=1.1,basso=.45):
    for y in range(y0,t.h):t.rect(0,y,t.w,y+1,np.array(c)*np.interp(y,(y0,t.h),(alto,basso)))
@fig(128,128)
def bosco(t):
    """THE wood: gum crowns in clouds over a dark inside, pale trunks here and there, bushes at the foot"""
    r=t.r;fondo(t,40,(30,37,16),1.15,.6)
    c=[]
    for x,y in((14,22),(44,14),(74,24),(104,13),(122,28)):c+=nuvola(t,x,y,17,12,26,-.1,(6,4.6))
    giro(t,c,GOMMAB,860)
    for x in(24,58,90,118):fusto(t,x,24,128,(3.6,2.2),(136,124,102))
    for x in(8,40,74,104):fusto(t,x,46,128,(2.8,1.8),(92,76,56))
    giro(t,[(x,y+9*np.sin(x*.147+1)+4*np.sin(x*.34),6.5,5.5,-.12-.05*np.sin(x*.2+y*.1)) for x,y in zip(r.uniform(0,128,84),r.uniform(66,106,84))],GOMMAG,865)
    y,x=np.mgrid[:128,:128];k=np.clip((y-62)/60,0,.42)[...,None]*(t.a[...,3:]>0);t.a[...,:3]*=1-k
    for (x,y,a,b),R in zip(((30,34,17,11),(62,38,16,12),(92,32,17,11),(4,42,16,11),(46,58,16,10),(80,60,17,10),(112,56,16,11),(16,66,15,9)),(GOMMA,GOMMAG,GOMMA,GOMMAG,GOMMAB,GOMMA,GOMMAG,GOMMA)):giro(t,nuvola(t,x,y,a,b,34,.05-.0022*y,(5.4,4.2)),R,870)
    giro(t,[(x,84+9*np.sin(x*.0982+2)+r.normal()*5,7,5,-.12) for x in r.uniform(0,128,34)],MULGA,880)
    for x,a in((25,62),(59,56),(91,66),(119,60)):fusto(t,x,a,122,(3.6,2.6),(116,106,86),1.)
    giro(t,[(r.uniform(0,128),114+5*np.sin(i)+r.normal()*3,7,5.5,-.06) for i in range(46)],GOMMAG,885)
    giro(t,[(r.uniform(0,128),r.uniform(122,128),6,4,-.1) for _ in range(30)],MULGA,888)
def quattro(t,cespi=0,fitto=False):
    """the row of tall gums, the same trees in the four pictures; cespi: 1 = bushes rising at the left, 2 = all along the foot; fitto: turns into the wood at the right"""
    k=t.w/128;g=Tela('gomme',128,128);r=g.r;T=((26,34,2.8),(68,20,3.2),(100,16,4.))
    for x,y,l in T:fusto(g,x,y,128,(l,l*.55),(150,136,112),1.5)
    for x,y,s in((26,48,-1),(68,44,1),(68,56,-1),(100,42,-1),(100,50,1)):ramo(g,(x,y+22),(x+s*13,y),(2,1),(120,106,84))
    m=(g.a[...,3]>0)*np.clip((np.arange(128)[:,None]-70)/50,0,.55);g.a[...,:3]*=1-m[...,None]
    for (x,y,a,b),R in zip(((26,24,13,8),(16,38,10,7),(36,42,11,7),(24,54,9,5),(68,14,13,7),(54,28,10,6),(80,30,11,7),(66,40,12,6),(56,52,8,5),(100,10,16,7),(88,20,10,6),(116,20,13,7),(100,28,17,7),(120,48,10,7),(2,44,7,7)),(GOMMA,)*4+(GOMMAG,)*5+(GOMMAB,)*4+(GOMMA,)*2):giro(g,nuvola(g,x,y,a,b,int(a*b*.24),.06-.002*y,(4.4,3.4)),R,890,frange=.44)
    if cespi==1:
        c=[(r.uniform(-24,60),0) for _ in range(44)];giro(g,[(x,min(126,128-26*np.exp(-(max(x,-x*.8)/34)**2)*r.random()),6,5,-.02) for x,_ in c],GOMMAG,900);giro(g,nuvola(g,42,88,14,7,24,.02),GOMMA,905);fusto(g,43,96,128,(2,1.4),(70,58,40))
    if cespi==2 or fitto:
        c=[]
        for x,y,a,b in((8,116,16,11),(42,92,14,8),(80,92,12,24),(112,106,15,15)):c+=nuvola(g,x,y,a,b,int(a*b*.22),.0,(5.4,4.4))
        fusto(g,43,98,128,(2,1.4),(70,58,40));giro(g,c,VERDE,910);giro(g,[(r.uniform(0,128),r.uniform(118,128),6,4.5,-.08) for _ in range(40)],GOMMAG,915)
    if fitto:
        b=Tela('bosco',128,128);bosco(b);y,x=np.mgrid[:128,:128];m=(x+9*rumore(128,128,920,4)>62)&(b.a[...,3]>0)&(y>24+6*rumore(128,128,921,3));g.a[m]=b.a[m]
    return g
def metti(t,g):
    """the big drawing in t, at the size t asks"""
    if t.w==g.w:t.a[:]=g.a;return
    q=g.w//t.w;z=g.a.reshape(t.h,q,t.w,q,4);p=z[...,3:]/255;n=p.sum((1,3));t.a[...,:3]=(z[...,:3]*p).sum((1,3))/np.maximum(n,1e-6);t.a[...,3]=np.where(n[...,0]>=q*q*.42,255,0)
for _n,_a in(('eucalipti',(0,)),('eucalipti_a',(1,)),('eucalipti_b',(0,True)),('eucalipti_c',(2,))):F[_n]=(128,128,lambda t,a=_a:metti(t,quattro(t,*a)))
@fig(128,128)
def bosco_scuro(t):
    """dense wood of cypress pines: pointed tops, dark foot"""
    r=t.r;fondo(t,48,(14,24,9),1.1,.45)
    for riga,(Y,n,R,l) in enumerate(((3,7,SCURO,-.05),(16,6,CIPRESSO,.0),(34,6,CIPRESSO,-.03))):
        for i in range(n):
            x0=(i+.5*(riga%2)+r.uniform(-.2,.2))*128/n;top=Y+r.uniform(0,17);c=[];f=r.uniform(0,6.28)
            for y in np.arange(top,min(top+88,126),3.2):
                w=1.5+13*min(1,(y-top)/58)**.8;w*=.72+.28*((y-top)/13%1)
                for s in(-1,1):
                    for d in np.arange(r.uniform(0,3),w,4.):c.append((x0+s*d,y+d*.25,3.8,3.2,.1+l-.004*(y-top)-.09*s*d/14+r.uniform(-.08,.08)))
            giro(t,c,R,930,frange=.42)
    k=np.clip((np.arange(128)-84)/60,0,.6)[:,None,None];t.a[...,:3]*=1-k
    for x in(18,49,83,112):fusto(t,x,100,128,(2.6,2),(84,68,48))
    giro(t,[(r.uniform(0,128),r.uniform(121,128),6,4,-.16) for _ in range(26)],MULGA,935)
@fig(128,128)
def bosco_rado(t):
    """thin wood: slim trunks, airy crowns, the sky between"""
    r=t.r;T=((18,6,60,(140,126,104)),(46,14,64,(108,90,68)),(80,4,80,(146,132,110)),(102,10,62,(108,90,68)),(124,16,56,(140,126,104)))
    for x,y,b,c in T:
        fusto(t,x,y,128,(2.6,1.3),c,1.2)
        for yy in np.arange(y+16,b+12,11):s=r.choice([-1,1]);ramo(t,(x,yy+7),(x+s*r.uniform(6,11),yy),(1.4,1),np.array(c)*.8)
    for i,(x,y,b,_) in enumerate(T):
        c=[]
        for yy in np.arange(y,b,8.5):c+=nuvola(t,x+r.uniform(-7,7),yy+2,r.uniform(6,12),4,9,.05-.002*yy,(4,3))
        giro(t,c,(GOMMA,CASUARINA,GOMMAG,GOMMAB,GOMMA)[i],940+i,frange=.46)
    giro(t,nuvola(t,82,92,11,5,9,-.05,(4,3)),MULGA,950,frange=.46)
# ---- not on the disc: low plants
@fig(64,64)
def siepe(t):
    """undergrowth at the foot of the wood: bracken, low scrub, dry sticks; tiles left-right"""
    r=t.r;fondo(t,46,(30,34,14))
    c=[(x,r.uniform(20,58)+4*np.sin(x/64*12.56),6.4,5.2,0) for x in r.uniform(0,64,56)];giro(t,[(x,y,a,b,.14-.006*y+r.uniform(-.08,.08)) for x,y,a,b,_ in c],GOMMAG,960)
    for _ in range(18):
        x=r.uniform(0,64);h=r.uniform(20,46);s=r.normal()*.25;c=np.array([(150,126,72),(112,104,54),(124,104,66)][r.integers(3)])
        for j in np.arange(0,h,.6):t.px(int(x+s*j)%64,int(63-j),c*(.5+.55*j/h))
@fig(64,32)
def ciuffo_a(t):lame(t,130,[(166,138,76),(146,118,60),(180,156,98),(120,98,48)],30,semi=(184,158,104))
@fig(64,32)
def ciuffo_b(t):
    """spinifex: a cushion of grey-green needles, straw on top"""
    r=t.r;cuscino(t,32,25,27,10,SALINA,970,34,(4.6,3.6),.4)
    for _ in range(210):
        a=r.uniform(-1.35,1.35);x0=32+r.uniform(-1,1)*15;l=r.uniform(9,20);c=np.array([(112,112,74),(136,126,80),(90,94,58),(156,136,88)][r.integers(4)])*r.uniform(.8,1.1)
        for j in np.arange(0,l,.5):t.px(int(x0+np.sin(a)*j),int(31-np.cos(a)*j),c*(.5+.6*j/l))
    lame(t,12,[(170,142,82)],30,.3,14,50)
@fig(64,32)
def cespi(t):cuscino(t,32,20,30,14,SALINA,980,72,(4.4,3.6),.46,0)
@fig(64,32)
def sassi(t):
    """red-brown stones, dry blades at the foot"""
    r=t.r
    for cx,cy,a,b,k in((20,22,14,11,.96),(43,24,13,9,1.04),(31,27,9,6,.9),(56,28,6,4.5,1.),(7,28,6,4,.94)):
        f=r.uniform(0,6.28,3);yy,xx=np.mgrid[:32,:64]+.5;dx,dy=(xx-cx)/a,(yy-cy)/b;g=np.arctan2(dy,dx);d=np.maximum(np.abs(dx*.92+dy*.3),np.abs(dy*.95-dx*.25))*.5+np.hypot(dx,dy)*.58+.05*np.sin(3*g+f[0])+.04*np.sin(5*g+f[1]);m=d<1
        v=k*np.where(dy+.35*dx<-.25,1.2,np.where(dx>.25,.64,.9))*(1+.05*rumore(32,64,990,.7)+.07*rilievo(rumore(32,64,991,1.5)));t.a[m,:3]=(np.array((124,82,34))*v[...,None])[m];t.a[m,3]=255
    lame(t,24,[(166,138,76),(126,108,58),(146,120,66)],10,.3,folte=2.)
