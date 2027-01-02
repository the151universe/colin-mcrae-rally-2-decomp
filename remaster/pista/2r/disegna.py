"""disegna.py [name...] : the 53 pictures of Sweden's buildings, signs, cars -> out/<name>.png. Own code; the two men come from pista/gente-inverno (ours)."""
import sys;sys.dont_write_bytecode=True
from tela import *
Q=__import__('os').environ.get('CMR2_ART','/tmp/cmr2-art')+'/arte2/';R=__import__('os').path.dirname(__import__('os').path.abspath(__file__))+'/../../'
ROSSO=(138,44,36);OCRA=(176,120,44);BIANCO=(238,238,232);GRIGIO=(112,106,98);SCURO=(40,38,40);BLU=(18,34,118);GIALLO=(236,186,20)
F={}
def fig(w,h,liv=True):
    def d(f):
        F[f.__name__]=(w,h,f,liv);return f
    return d
def angoli(t,y0,y1,l=3,c=BIANCO):
    t.rect(0,y0,l,y1,c);t.rect(l,y0,l+1,y1,(60,40,36));t.rect(t.w-l,y0,t.w,y1,c);t.rect(t.w-l-1,y0,t.w-l,y1,(60,40,36))
def porta(t,x0,y0,x1,y1,c,tel=BIANCO,vetri=0):
    t.rect(x0-1,y0-1,x1+1,y1,np.array(tel)*.35);t.rect(x0,y0,x1,y1,tel);t.rect(x0+2,y0+2,x1-2,y1,c)
    t.rect(x0+2,y0+2,x0+3,y1,np.array(c)*.55);t.rect(x0+2,y0+2,x1-2,y0+3,np.array(c)*.55)
    a,b=x0+4,x1-4
    if vetri:
        t.rect(a,y0+5,b,y0+vetri,(26,36,50))
        for x in(a+(b-a)//3,a+2*(b-a)//3):t.rect(x,y0+5,x+1,y0+vetri,tel)
        t.rect(a,y0+(5+vetri)//2,b,y0+(5+vetri)//2+1,tel);t.px(a,y0+6,(130,160,180));t.px(a+1,y0+5,(130,160,180))
        y=y0+vetri+3
    else:y=y0+5
    for (p,q) in ((y,(y+y1)//2-1),((y+y1)//2+1,y1-4)):
        if q-p>3:t.rect(a,p,b,q,np.array(c)*.66);t.rect(a+1,p+1,b,q,np.array(c)*1.12)
    t.rect(x1-5,(y0+y1)//2+2,x1-3,(y0+y1)//2+4,(230,190,80))
def tetto(t,x0,y0,x1,y1,passo=8,neve=(N3,N2,N1),labbro=True,sole=False):
    """snow on a seamed roof: soft swells between the seams, seams as blue lines that vanish, thick lip and shade at the eave"""
    t.rect(x0,y0,x1,y1,neve[0]);p=t.r.uniform(0,6.28,4)
    for x in range(x0,x1):
        k=(x-x0)%passo
        for y in range(y0,y1):
            f=np.sin(y*.17+p[0]+np.sin(x*.11+p[1])*1.4)+.6*np.sin(y*.41+x*.07+p[2])
            if k==0 and np.sin(y*.23+x*1.7+p[3])>-.55:t.px(x,y,N0 if sole else N1)
            elif k==1 and np.sin(y*.23+x*1.7+p[3])>.1:t.px(x,y,N2)
            elif f>(1.22 if sole else 1.35):t.px(x,y,N0 if sole else neve[2])
            elif f>.95:t.px(x,y,neve[2] if sole else neve[1])
    if labbro:
        for x in range(x0,x1):
            b=int(round(1.2*np.sin(x*.33+p[1])+.8*np.sin(x*.8)))
            for j,c in ((8,N2),(7,N1),(6,N1),(5,N3),(4,N3),(3,N3),(2,N2),(1,N0),(0,BUIO)):
                y=y1-1-j+(b if j>2 else 0)
                if y>=y0:t.px(x,y,c)
# ---------------------------------------------------------------- the red barn by the road
@fig(64,64)
def fienile(t):
    t.rect(0,0,64,64,(150,40,32));t.assi_v(0,0,64,31,ROSSO,4,vecchio=.03);t.assi_v(0,33,64,64,ROSSO,4,vecchio=.03)
    t.rect(0,30,64,33,BIANCO);t.rect(0,33,64,34,(52,18,18));t.neve_sopra(3,61,30,2)
    P=[(0,31),(11,11),(31,0),(52,11),(63,31)]
    for a,b in zip(P,P[1:]):t.line(*a,*b,(52,18,18),5)
    for a,b in zip(P,P[1:]):t.line(*a,*b,BIANCO,3)
    angoli(t,33,64);t.finestra(25,14,13,13,luce=True);t.finestra(48,18,8,8,oriz=0)
    t.finestra(13,38,11,15);t.finestra(39,38,12,15);t.piede(0,64,5)
@fig(64,64)
def assi_bianche(t):tetto(t,0,0,64,64,8)
@fig(64,64)
def porta_legno(t):
    t.assi_v(0,34,31,64,(134,84,44),4,vecchio=.05);t.rect(0,0,2,64,(196,150,96));t.rect(29,0,31,64,(196,150,96));t.rect(2,0,3,64,(60,36,24))
    t.rect(0,0,31,4,(196,150,96));t.rect(0,3,31,4,(60,36,24));t.a[4:33,2:29]=0;t.rect(28,0,29,4,(60,36,24))
    t.rect(0,33,31,36,(196,150,96));t.neve_sopra(1,30,33,3);t.rect(1,36,30,37,(50,30,22));t.piede(0,31,4)
    t.line(3,38,28,60,(164,112,64),2)
    t.assi_v(33,0,64,64,ROSSO,4,vecchio=.05);t.rect(33,0,64,2,BIANCO);t.rect(33,2,64,3,(50,18,18))
@fig(32,32)
def assi_scure(t):
    t.assi_o(0,0,32,32,(72,72,74),5,fuga=.4)
    for x,y,w in((3,2,8),(18,11,9),(6,22,12),(24,26,8)):t.rect(x,y,x+w,y+2,N1);t.rect(x+1,y,x+w-2,y+1,N3)
@fig(64,64)
def porta_a(t):
    t.assi_v(0,0,64,64,(142,48,38),4,vecchio=.04);t.ombra(0,64,0,4,(.4,.5,.65,.8));porta(t,23,2,50,63,(150,176,168),vetri=30)
    t.rect(7,16,15,26,BUIO);t.rect(8,17,14,25,(255,196,92));t.rect(8,17,14,18,(150,90,40));t.rect(20,61,53,64,(150,150,150));t.rect(20,61,53,62,N3)
    t.piede(0,20,5);t.piede(53,64,5)
# ---------------------------------------------------------------- the two ochre houses, the white one, the garage
@fig(64,64)
def casa_a(t):
    t.assi_o(0,0,64,64,OCRA,4);t.ombra(0,64,0,3,(.45,.6,.8));angoli(t,0,64,2);t.finestra(8,28,11,17);t.finestra(35,27,7,10,oriz=0)
    for x in(23,30):t.rect(x,17,x+1,60,(48,40,36));t.rect(x-1,17,x,60,(96,82,66))
    for y in range(20,60,4):t.rect(23,y,31,y+1,(48,40,36));t.rect(23,y-1,31,y,N3 if y%8 else (150,130,100))
    t.rect(46,46,62,58,(118,72,38))                                   # firewood by the wall
    for y in range(46,58,4):
        for x in range(46+(y//4%2)*2,60,4):t.rect(x,y,x+3,y+3,(206,160,98));t.px(x+1,y+1,(120,76,40))
    t.neve_sopra(45,63,46,3);t.rect(0,58,64,64,(74,74,78));t.piede(0,64,6)
@fig(64,64)
def casa_b(t):
    t.assi_o(0,0,64,64,OCRA,4);P=[(0,18),(32,0),(63,18)]
    for a,b in zip(P,P[1:]):t.line(a[0],a[1]+3,b[0],b[1]+3,(84,54,26),3);t.line(*a,*b,BIANCO,4)
    angoli(t,20,64,2);t.finestra(26,14,12,13);t.finestra(9,39,13,15,luce=True);t.finestra(40,39,13,15);t.rect(0,60,64,64,(74,74,78));t.piede(0,64,5)
@fig(64,64)
def casa_c(t):
    B=(150,150,142);t.assi_v(0,19,64,64,B,5,fuga=.55,var=.05);t.assi_v(0,0,27,19,(58,64,66),4)
    t.rect(30,0,64,19,B);t.a[0:18,27:30]=0;t.ombra(0,64,19,3,(.45,.6,.8));t.rect(0,18,27,19,(30,34,38))
    porta(t,6,27,18,62,(62,92,72));
    for x in(24,36,48):t.finestra(x,28,8,16,vert=0,luce=x==36)
    t.rect(20,59,64,64,(80,82,86));t.piede(0,64,5)
@fig(64,64)
def casa_d(t):
    L=(118,108,96);t.rect(0,0,64,64,(64,52,44));t.assi_v(0,0,64,64,L,4,vecchio=.05)
    t.line(0,64,32,1,(48,38,34),7);t.line(64,64,32,1,(48,38,34),7);t.line(0,63,32,0,BIANCO,3);t.line(63,63,32,0,BIANCO,3)
    t.rect(0,0,23,16,BIANCO);t.rect(0,0,23,5,N3);t.rect(0,5,23,6,N1);t.rect(0,10,23,11,(90,86,84));t.rect(0,14,23,16,(150,146,140))
    t.assi_o(43,0,64,16,(96,76,62),4)
@fig(64,64)
def lamiera(t):
    t.assi_v(0,0,64,64,(122,112,100),4,vecchio=.06);t.ombra(0,64,0,4,(.4,.5,.65,.8));angoli(t,0,64,2);t.piede(0,64,4)
@fig(64,64)
def porta_b(t):
    t.assi_v(0,0,64,64,(122,112,100),4,vecchio=.06);t.ombra(0,64,0,4,(.4,.5,.65,.8));angoli(t,0,64,2);porta(t,21,4,43,61,(120,150,160))
    t.rect(19,59,45,64,(140,142,146));t.rect(19,59,45,60,N3);t.piede(0,19,5);t.piede(45,64,5);t.rect(8,14,14,23,BUIO);t.rect(9,15,13,22,(255,204,110))
@fig(64,64)
def serranda(t):tetto(t,0,0,64,64,10)
@fig(32,32)
def grata(t):
    for r in range(8):
        y=4*r
        for x in range(-4,34,6):
            x0=x+(3 if r%2 else 0);k=t.r.uniform(.8,1.25);c=np.array((74,72,80))*k;t.rect(x0,y,x0+6,y+4,c);t.rect(x0,y,x0+1,y+4,c*.5);t.rect(x0,y+3,x0+6,y+4,(28,28,36));t.rect(x0+1,y+2,x0+6,y+3,c*1.35)
        for x in range(32):
            if np.sin(x*.42+r*1.9)+.5*np.sin(x*1.1+r)>.35:t.px(x,y,N3);t.px(x,y+1,N2)
            elif np.sin(x*.42+r*1.9)>-.2:t.px(x,y,N1)
# ---------------------------------------------------------------- the barn on the slope, the long red house
@fig(64,64)
def granaio(t):
    t.assi_v(0,0,64,64,(150,48,38),4,vecchio=.04)
    for a,b in(((0,19),(33,0)),((33,0),(63,19))):t.line(a[0],a[1]+3,b[0],b[1]+3,(46,18,18),4);t.line(*a,*b,(222,216,206),3)
    t.rect(48,0,64,9,(92,34,28));t.rect(48,0,64,4,N3);t.rect(48,4,64,5,N1);t.rect(48,5,64,6,(40,20,20))
    t.rect(28,10,37,17,(24,20,22));t.rect(27,9,38,10,BIANCO);t.rect(27,17,38,18,N3)
    t.rect(14,22,50,24,(52,46,46));t.rect(14,22,50,23,(170,170,176));t.assi_v(15,24,31,60,(166,56,42),4);t.assi_v(33,24,49,60,(166,56,42),4);t.rect(31,24,33,60,(30,14,14))
    for x in(15,33):
        t.line(x+1,26,x+14,58,BIANCO,1);t.line(x+14,26,x+1,58,BIANCO,1);t.rect(x,24,x+16,25,BIANCO);t.rect(x,59,x+16,60,BIANCO);t.rect(x,24,x+1,60,BIANCO);t.rect(x+15,24,x+16,60,BIANCO)
    t.piede(0,64,5)
@fig(64,64)
def assi_rosse(t):
    t.assi_v(0,0,64,64,(116,38,32),4,fuga=.35,vecchio=.05);t.ombra(0,64,0,6,(.35,.42,.52,.64,.78,.9))
@fig(64,64)
def tetto_a(t):
    for x in range(0,64,4):t.rect(x,0,x+4,64,(120,130,142));t.rect(x,0,x+1,64,(58,66,80));t.rect(x+2,0,x+3,64,(168,178,190))
    p=t.r.uniform(0,6.28,4)
    for x in range(64):
        for y in range(64):
            f=np.sin(x*.13+p[0]+np.sin(y*.1+p[1]))+.8*np.sin(y*.16+p[2]+x*.05)+.35*np.sin(x*1.57)
            if f>.35:t.px(x,y,N3)
            elif f>.12:t.px(x,y,N1)
    t.rect(0,58,64,62,N3);t.rect(0,62,64,63,N1);t.rect(0,63,64,64,BUIO);t.rect(60,0,64,64,(86,60,48));t.rect(60,0,61,64,(40,28,26));t.rect(62,0,64,64,N3)
@fig(64,64)
def casa_l(t):
    t.assi_v(0,0,64,64,(98,34,28),4,fuga=.35,vecchio=.03);t.ombra(0,64,0,3,(.4,.55,.75));t.finestra(8,18,10,19);t.finestra(28,18,10,19,luce=True)
    porta(t,48,19,59,60,(54,80,66),vetri=14);t.rect(0,57,48,61,(66,64,68));t.piede(0,64,5)
@fig(64,64)
def casa_m(t):
    t.rect(0,0,64,64,(70,34,28));tetto(t,0,0,64,32,9,sole=True)
    t.assi_v(0,32,64,64,(104,36,30),4,fuga=.35);t.line(0,63,32,33,(34,14,14),5);t.line(63,63,32,33,(34,14,14),5);t.line(0,62,32,32,BIANCO,2);t.line(63,62,32,32,BIANCO,2);t.finestra(28,46,9,10)
    t.rect(0,32,12,39,(216,210,200));t.rect(0,32,12,34,N3);t.rect(0,37,12,39,(110,96,90));t.rect(0,45,12,53,(92,56,44));t.rect(0,45,12,47,(140,92,68));t.rect(0,51,12,53,(44,24,22))
# ---------------------------------------------------------------- the big house at the finish (falu red, white boards) and the one on the hill (ochre)
@fig(64,64)
def casa_e(t):
    t.assi_o(0,0,64,64,(146,50,40),4,fuga=.42);t.ombra(0,64,0,4,(.35,.45,.6,.8));t.ghiaccioli(0,64,0,8,8)
    t.rect(0,0,2,56,BIANCO);t.rect(2,0,3,56,(56,20,20));t.rect(61,0,64,56,BIANCO);t.rect(60,0,61,56,(56,20,20))
    for x in(14,44):
        for a in(x-4,x+11):t.rect(a,8,a+4,32,(48,78,66));t.rect(a,8,a+4,9,(110,146,128));[t.rect(a+1,y,a+3,y+1,(26,46,40)) for y in range(11,31,3)]
        t.finestra(x,7,11,25,luce=x==14,oriz=2);t.rect(x-4,36,x+15,37,BUIO)
        t.rect(x-3,32,x+14,34,N3)
    t.rect(0,53,64,64,(92,92,96))
    for i,y in enumerate(range(54,64,4)):
        for x in range(-3+4*(i%2),64,8):t.rect(x,y,x+7,y+3,np.array((112,112,116))*t.r.uniform(.8,1.2));t.rect(x,y+3,x+8,y+4,(46,46,52))
    t.rect(0,53,64,54,N3);t.piede(0,64,8)
@fig(64,64)
def casa_f(t):
    t.assi_v(0,0,64,64,(84,30,26),4,fuga=.38);t.line(0,25,47,4,(30,14,14),4);t.line(0,20,47,0,(220,216,208),3);t.line(47,0,63,8,(220,216,208),3)
    porta(t,20,26,46,63,(46,74,62),vetri=15);t.rect(18,22,48,25,(110,60,48));t.neve_sopra(17,49,23,3);t.rect(4,34,10,42,BUIO);t.rect(5,35,9,41,(255,196,92));t.piede(0,20,5);t.piede(47,64,5)
@fig(64,64)
def casa_g(t):
    t.assi_v(0,0,64,64,(92,34,30),4,fuga=.36,vecchio=.03);P=[(0,60),(12,22),(32,0),(53,22),(64,56)]
    for a,b in zip(P,P[1:]):t.line(*a,*b,(26,12,14),6)
    for a,b in zip(P,P[1:]):t.line(*a,*b,(222,220,212),2)
    t.finestra(24,28,15,25,luce=True,oriz=2);t.finestra(47,37,8,13,oriz=1,vert=0);t.finestra(28,10,8,8,oriz=0);t.piede(0,64,5)
@fig(64,64)
def casa_h(t):
    t.assi_o(0,0,64,64,(158,110,42),4);t.ombra(0,64,14,4,(.4,.55,.7,.85));t.rect(0,0,22,13,(80,60,40));t.rect(42,0,64,13,N3)
    t.rect(22,0,42,30,(188,136,58));t.assi_v(22,0,42,30,(172,120,48),4,var=.05);t.rect(22,0,24,30,BIANCO);t.rect(40,0,42,30,BIANCO)
    t.finestra(26,2,12,11,vert=2,oriz=0);t.rect(22,14,42,16,N3);t.rect(22,16,42,17,(80,50,24));t.rect(22,30,42,31,(90,60,28))
    t.finestra(9,32,12,15);t.finestra(45,32,12,15,luce=True);t.rect(0,58,64,64,(78,78,82));t.piede(0,64,5)
@fig(64,64)
def casa_i(t):
    t.assi_o(0,0,64,64,(178,126,50),4);P=[(0,20),(32,0),(63,20)]
    for a,b in zip(P,P[1:]):t.line(a[0],a[1]+3,b[0],b[1]+3,(86,56,26),3);t.line(*a,*b,BIANCO,4)
    t.rect(50,0,64,12,BIANCO);t.rect(50,0,64,5,N3);t.rect(50,5,64,6,N1);t.rect(50,11,64,12,(90,84,80))
    angoli(t,22,64,2);t.finestra(25,13,12,12);t.finestra(12,34,14,15,luce=True);t.finestra(45,34,12,12);t.rect(0,59,64,64,(80,80,84));t.piede(0,64,5)
@fig(64,64)
def tetto_neve(t):tetto(t,0,0,64,64,16,sole=True)
# ---------------------------------------------------------------- gantry
def striscia(t,y0,y1,c,k):
    t.rect(0,y0,t.w,y1,c);t.rect(0,y0,t.w,y0+1,np.array(c)*1.15)
def trave(nome,testo,x0,x1):
    def f(t):
        t.rect(0,0,128,32,(236,184,16));t.rect(0,4,128,5,(250,214,60));t.rect(0,0,128,3,N3);t.neve_sopra(0,128,3,3);t.rect(0,3,128,4,(90,62,8))
        t.rect(0,29,128,32,BLU);t.scritta(testo,x0,7,x1,27,BLU,soglia=100)
    f.__name__=nome;return f
F['portale_c']=(128,32,trave('portale_c','NORD',7,122),True);F['portale_d']=(128,32,trave('portale_d','151',16,112),True)
@fig(32,64)
def portale_a(t):
    t.rect(0,0,32,64,(218,168,16));t.rect(0,0,32,3,N3);t.rect(0,3,32,4,(110,78,10));t.rect(0,0,2,64,N2);t.rect(30,0,32,64,N1);t.rect(2,3,3,64,(110,78,10))
    for y in(6,25,44):t.ell(4,y,29,y+16,(110,78,10));t.ell(4,y-1,28,y+15,BLU);t.ell(5.5,y+.5,26.5,y+13.5,N3);t.ell(6.5,y+1.5,25.5,y+12.5,BLU);t.scritta('151',9,y+4,24,y+11,N3,True,soglia=105)
@fig(32,64)
def portale_b(t):
    t.rect(0,0,32,64,(206,214,222));
    for i in range(-3,6):
        y=i*13;t.line(2,y+16,30,y,(146,160,182),2);t.line(2,y+14,30,y-2,N3,1)
    t.rect(0,0,2,64,(120,132,152));t.rect(30,0,32,64,(140,152,172));t.rect(15,0,17,64,(140,152,172));t.rect(17,0,18,64,N3)
    for y in range(3,64,6):t.rect(3,y,5,y+2,BLU);t.rect(27,y,29,y+2,BLU)
    t.rect(0,22,32,46,BLU);t.rect(0,22,32,23,N3);t.rect(0,45,32,46,N3)          # a snow crystal: the picture is mirrored on one leg, so no letters here
    for x,y in((15,25),(15,26),(15,27),(13,27),(12,26),(15,28),(15,29),(14,30),(13,31),(12,31),(11,30),(10,29),(9,29),(8,28),(8,30),(10,32),(15,30),(15,31),(15,32),(14,32),(15,33)):
        for X in(x,31-x):
            for Y in(y,67-y):t.px(X,Y,N3)
    t.rect(0,0,32,3,N3)
@fig(32,64)
def assi_verdi(t):
    t.assi_v(0,0,32,64,(74,122,84),5,fuga=.4,vecchio=.05);t.rect(0,0,32,4,N3);t.rect(0,4,32,5,(34,56,44))
    for y in(12,48):t.rect(0,y,32,y+4,(98,150,106));t.rect(0,y+4,32,y+5,(32,56,42));[t.px(x,y+1,(36,50,44)) for x in range(2,32,5)]
    t.piede(0,32,6)
# ---------------------------------------------------------------- banners and boards
def telo(t,alto,basso,c,scuro,chiaro):
    """cloth between two posts: hangs in a curve, folds from the corners"""
    for x in range(64):
        s=1-((x-31.5)/31.5)**2;a=int(round(alto*s))+1;b=int(round(30-basso*(1-s)*-1 if False else 30-(1-s)*0))
        for y in range(a,min(32,31-int(round(basso*s)))):
            q=min(x,63-x);k=c
            if q<12 and ((y-a)*1.1+q)%9<2:k=scuro
            elif q<12 and ((y-a)*1.1+q)%9<3:k=chiaro
            t.px(x,y,k)
    for x in(0,63):t.rect(x,0,x+1,32,(70,60,54))
@fig(64,32)
def striscione_a(t):
    telo(t,3,1,(226,230,236),(164,174,192),N3)
    for x in range(1,63):
        s=1-((x-31.5)/31.5)**2;a=int(round(3*s))+1
        for j in range(5):t.px(x,a+j,(206,30,24) if (x//8)%2==0 else N3)
        t.px(x,a+5,(110,116,136));t.px(x,29,(206,30,24));t.px(x,28,(206,30,24))
    t.scritta('NORD RALLY',4,13,60,26,(16,24,52),True,soglia=105)
@fig(64,32)
def striscione_b(t):
    telo(t,3,1,(236,196,16),(168,122,8),(255,232,80))
    for x in range(1,63):t.px(x,28,BLU);t.px(x,29,BLU)
    t.scritta('NORDBY',7,9,57,25,BLU)
@fig(64,32)
def insegna_a(t):
    t.rect(0,0,64,27,(226,182,18));t.rect(0,0,64,3,N3);t.rect(0,3,64,4,(120,86,8));t.rect(0,25,64,27,BLU);t.rect(0,4,1,27,BLU);t.rect(63,4,64,27,BLU);t.scritta('NORDBY',6,8,58,22,BLU)
    for x in(12,51):t.rect(x,27,x+2,32,(50,44,40))
@fig(64,64)
def insegna_b(t):
    for y,c,k,s,b in((0,(232,232,226),(16,24,52),'NORD RALLY',(200,30,24)),(33,(200,34,26),N3,'151 SNÖ',N3)):
        t.rect(0,y,64,y+26,c);t.rect(0,y,64,y+3,N3);t.rect(0,y+3,64,y+4,(80,40,40))
        for x in range(2,62,8):t.rect(x,y+5,x+5,y+7,b)
        t.scritta(s,4 if y==0 else 8,y+10,60 if y==0 else 56,y+22,k,True,soglia=105);t.rect(0,y+24,64,y+26,np.array(c)*.5)
        for x in(12,51):t.rect(x,y+26,x+2,y+(33 if y==0 else 31),(50,44,40))
@fig(64,64)
def barriera(t):
    for y,c,d in((0,(16,26,96),(8,12,50)),(21,(210,150,14),(120,76,8)),(42,(116,96,74),(60,50,42))):
        t.rect(0,y,46,y+18,c);t.rect(0,y,46,y+2,N3);t.rect(0,y+2,46,y+3,d);t.rect(0,y+9,46,y+11,np.array(c)*1.35);t.rect(0,y+11,46,y+12,d);t.rect(0,y+17,46,y+18,d)
        for x in(4,22,39):t.rect(x,y+3,x+3,y+(22 if y<42 else 22),np.array(c)*1.35);t.rect(x+3,y+3,x+4,y+18,d)
    t.rect(46,0,64,64,(110,92,74))
    t.a[16:64,46:64]=0
    t.poly([(46,63),(53,0),(57,0),(64,63),(60,63),(55,14),(50,63)],(128,106,82));t.line(50,63,55,12,(58,46,38),1);t.rect(49,40,61,43,(150,126,98));t.rect(49,43,61,44,(58,46,38));t.rect(52,0,59,2,N3)
# ---------------------------------------------------------------- road signs
def disco(t,num):
    t.ell(0,0,32,32,(90,24,20));t.ell(.6,.6,31.4,31.4,(196,30,24));t.ell(4.6,4.6,27.4,27.4,(120,30,14));t.ell(5,5,27,27,(238,164,30))
    t.scritta(num,7,9,25,23,(18,16,20))
    for x in range(6,26):
        y=int(16-np.sqrt(max(0,16**2-(x-15.5)**2)));n=3 if 10<x<21 else 2
        for j in range(n):t.px(x,y+j,N3)
        t.px(x,y+n,N1)
@fig(32,32)
def limite_30(t):disco(t,'30')
@fig(32,32)
def limite_50(t):disco(t,'50')
@fig(32,32)
def retro(t):
    t.ell(0,0,32,32,(38,46,54));t.ell(1,1,31,31,(98,112,122));t.ell(3,3,29,29,(82,96,106));t.ell(5,4,20,18,(104,120,130))
    for y in(9,22):t.rect(3,y,29,y+3,(132,144,152));t.rect(3,y+3,29,y+4,(34,40,48))
    t.rect(13,0,19,32,(34,40,48));t.rect(14,0,18,32,(150,160,168));t.rect(14,0,15,32,(226,232,238));t.rect(17,0,18,32,(84,94,104))
    for x in range(7,25):
        y=int(16-np.sqrt(max(0,16**2-(x-15.5)**2)));t.px(x,y,N3);t.px(x,y+1,N3)
@fig(32,32)
def cartello_m(t):
    t.rect(0,0,32,32,N3);t.rect(1,1,28,31,(20,84,164));t.rect(1,1,28,3,(70,140,210));t.rect(0,0,29,3,N3);t.rect(1,3,28,4,(12,46,100));t.rect(29,0,32,32,(130,144,160));t.rect(29,0,30,32,(70,82,100))
    t.scritta('M',5,7,24,27,N3)
@fig(64,64)
def frecce(t):
    t.rect(54,0,64,64,(126,134,142));t.rect(54,0,55,64,(44,50,58));t.rect(57,0,59,64,(206,214,222));t.rect(62,0,64,64,(76,84,94))
    for y in(3,17,36,50):t.rect(54,y,64,y+2,(50,56,64))
    def fr(y0,y1,x0,c,ink,s,dx=False):
        m=(y0+y1)/2
        P=[(x0,m),(x0+6,y0),(53,y0),(53,y1-1),(x0+6,y1-1)] if not dx else [(x0,y0),(46,y0),(51,m),(46,y1-1),(x0,y1-1)]
        t.poly(P,(40,44,52));P2=[(x0+1,m),(x0+7,y0+1),(52,y0+1),(52,y1-2),(x0+7,y1-2)] if not dx else [(x0+1,y0+1),(45,y0+1),(50,m),(45,y1-2),(x0+1,y1-2)]
        t.poly(P2,c);t.scritta(s,x0+9 if not dx else x0+4,y0+3,50 if not dx else 43,y1-3,ink,True,soglia=100);t.neve_sopra(x0+7 if not dx else x0,53 if not dx else 45,y0+1,2)
    fr(2,13,8,(232,150,40),(26,20,20),'SKOG');fr(15,26,2,(226,228,230),(20,24,40),'NORDBY');fr(34,46,12,(24,92,176),N3,'SJÖ');fr(47,57,0,(226,228,230),(20,24,40),'LILLBO',True)
# ---------------------------------------------------------------- floodlight masts
@fig(64,64)
def stand_a(t):
    A=(96,104,112);t.rect(0,6,64,14,A);t.rect(0,6,64,8,(160,170,178));t.rect(0,13,64,14,(36,40,46));t.rect(0,20,64,28,A);t.rect(0,20,64,22,(160,170,178));t.rect(0,27,64,28,(36,40,46));t.rect(0,2,64,6,N3)
    for x in range(0,64,8):t.line(x,20,x+4,13,(56,62,70),1);t.line(x+4,13,x+8,20,(56,62,70),1)
    t.rect(28,28,36,64,(120,98,72));t.rect(28,28,30,64,(172,146,110));t.rect(34,28,36,64,(56,44,34))
    for y in range(32,64,8):t.rect(28,y,36,y+1,(56,44,34))
    t.rect(30,28,32,64,N2)
@fig(64,64)
def fari(t):
    for i in range(3):
        x=1+21.3*i;t.ell(x,2,x+19.5,62,(24,28,32));t.ell(x+1.5,6,x+18,58,(120,132,140));t.ell(x+3,10,x+16.5,54,(150,174,186));t.ell(x+4,12,x+15.5,46,(70,92,108))
        t.ell(x+5.5,18,x+14,44,(255,240,180));t.ell(x+7.5,23,x+12,37,N3);t.rect(int(x+3),50,int(x+17),52,(36,42,48));t.ell(x+4,1,x+15.5,8,N3)
@fig(32,32)
def renna(t):
    for x in(1,17):
        t.rect(x,5,x+14,6,(28,30,34));t.rect(x+6,0,x+8,6,(96,104,112));t.rect(x,5,x+1,28,(96,104,112));t.rect(x+13,5,x+14,28,(60,66,74))
        t.poly([(x+3,9),(x+10,9),(x+12,15),(x+12,26),(x+1,26),(x+1,15)],(26,28,32));t.rect(x+3,11,x+10,24,(62,68,76))
        for y in(13,16,19,22):t.rect(x+3,y,x+10,y+1,(24,26,30))
        t.rect(x+3,9,x+10,11,N3);t.rect(x+5,27,x+9,30,(26,28,32))
    t.rect(0,29,32,32,(74,80,88));t.rect(0,29,32,30,(150,158,166))
# ---------------------------------------------------------------- cars (one estate car in pale blue, snow on it)
CAR=(128,152,166);CARS=(66,84,98);CARL=(206,222,230);VET=(20,30,42)
@fig(64,64)
def auto_a(t):
    t.rect(0,0,64,33,CAR);t.poly([(3,4),(61,4),(63,30),(1,30)],(18,22,28));t.poly([(5,6),(59,6),(61,29),(3,29)],VET)
    t.poly([(12,6),(30,6),(18,29),(4,29)],(74,104,126));t.poly([(36,6),(41,6),(30,29),(25,29)],(74,104,126));t.rect(0,0,64,4,N3);t.rect(2,4,62,5,N1);t.line(10,29,30,24,(8,10,14),1);t.line(38,29,57,24,(8,10,14),1);t.neve_sopra(6,58,30,2);t.rect(0,31,64,34,CARL)
    t.rect(0,34,64,48,CAR);t.rect(0,34,64,36,CARL);t.rect(2,37,16,45,(20,24,28));t.rect(48,37,62,45,(20,24,28));t.rect(3,38,12,44,(255,244,200));t.rect(52,38,61,44,(255,244,200));t.rect(4,39,8,41,N3);t.rect(56,39,60,41,N3);t.rect(12,38,15,44,(240,140,30));t.rect(49,38,52,44,(240,140,30))
    t.rect(18,36,46,46,(14,16,20));[t.rect(19,y,45,y+1,(120,132,140)) for y in(38,41,44)];t.rect(30,38,34,43,CARL)
    t.rect(0,46,64,48,CARS);t.rect(0,48,64,56,(34,38,44));t.rect(0,48,64,49,(120,128,134));t.rect(20,49,44,56,N3);t.scritta('NCO 151',22,50,43,55,(16,18,24),True,soglia=100)
    t.rect(0,56,64,64,(20,22,26));t.rect(6,57,18,60,(70,78,86));t.rect(46,57,58,60,(70,78,86));t.rect(0,54,18,55,N2);t.rect(47,54,64,55,N2)
@fig(64,64)
def auto_b(t):
    t.rect(0,0,64,19,CAR);t.poly([(8,3),(56,3),(62,17),(2,17)],(18,22,28));t.poly([(10,4),(54,4),(60,16),(4,16)],VET);t.poly([(18,4),(30,4),(20,16),(8,16)],(74,104,126));t.rect(0,0,64,3,N3);t.neve_sopra(6,58,17,2)
    t.rect(0,18,64,33,CAR);t.rect(0,18,64,20,CARL);t.rect(0,21,13,29,(196,24,20));t.rect(51,21,64,29,(196,24,20));t.rect(1,22,12,24,(255,96,70));t.rect(52,22,63,24,(255,96,70));t.rect(9,25,13,28,(255,170,50));t.rect(51,25,55,28,(255,170,50))
    t.rect(20,21,44,28,N3);t.scritta('NCO 151',22,22,43,27,(16,18,24),True,soglia=100);t.rect(0,29,64,33,(34,38,44));t.rect(0,29,64,30,(130,138,144))
    t.rect(0,33,64,64,CAR);p=t.r.uniform(0,6,2)                      # bonnet and roof: snow, paint showing at the rim
    for y in range(34,64):
        for x in range(64):
            q=min(x,63-x,y-33,64-y)+1.2*np.sin(x*.5+p[0])+1.0*np.sin(y*.6+p[1])
            if q>4:t.px(x,y,N3 if np.sin(x*.16+y*.22+p[0])>-.55 else N2)
            elif q>2.8:t.px(x,y,N1)
@fig(32,32)
def auto_c(t):
    for x in(0,27):t.rect(x,0,x+5,32,(26,28,32));[t.rect(x,y,x+5,y+1,(74,78,84)) for y in range(1,32,4)];t.rect(x+(4 if x==0 else 0),0,x+(5 if x==0 else 1),32,(10,12,14));t.rect(x,26,x+5,28,N2)
@fig(64,64)
def auto_d(t):
    B=[(0,30),(1,28),(17,20),(27,2),(29,0),(60,0),(61,3),(63,22),(63,45),(60,49),(3,49),(0,45)]
    t.poly(B,(34,42,50));t.poly([(1,31),(2,29),(18,21),(28,2),(59,2),(60,4),(62,23),(62,44),(59,47),(4,47),(1,44)],CAR)
    t.poly([(21,21),(29,5),(33,5),(33,21)],VET);t.rect(35,5,46,21,VET);t.poly([(48,5),(58,5),(60,21),(48,21)],VET)
    for x in(27,38,51):t.line(x+5,6,x+1,20,(96,130,152),2)
    t.rect(33,4,35,22,CAR);t.rect(46,4,48,22,CAR);t.rect(1,23,62,25,CARL);t.rect(1,31,62,33,CARS);t.rect(1,33,62,34,CARL)
    for x in(34,47):t.rect(x,23,x+1,46,(44,58,70))
    t.rect(38,27,42,28,(30,36,42));t.rect(50,27,54,28,(30,36,42));t.rect(0,29,4,35,(255,236,180));t.rect(60,24,63,33,(200,28,22));t.rect(0,41,63,46,(34,38,44));t.rect(0,41,63,42,(110,120,128))
    t.rect(20,47,46,52,(14,16,20))
    for x in(5,45):
        t.ell(x-1,30,x+14,56,(16,18,22));t.ell(x,34,x+13,64,(26,28,32));t.ell(x+3,40,x+10,58,(176,188,196));t.ell(x+4.5,44,x+8.5,54,(50,56,64));t.ell(x+5.5,46.5,x+7.5,51.5,N3)
    t.neve_sopra(28,60,3,3);t.line(3,28,17,21,N3,2)
# ---------------------------------------------------------------- snow, rock, wood
@fig(64,64)
def mucchio(t):
    t.rect(0,0,64,64,N1)
    for i in range(170):
        x,y=t.r.integers(-4,64),t.r.integers(-4,64);w,h=t.r.integers(6,15),t.r.integers(5,10)
        t.ell(x,y+1,x+w,y+h+2,N0);t.ell(x,y,x+w,y+h,N1);t.ell(x,y,x+w-1,y+h-1.6,N2);t.ell(x+.6,y,x+w-2.4,y+h-3,N3)
    for y in(31,32):t.rect(0,y,64,y+1,N2)
@fig(64,64)
def roccia_neve(t):
    r=t.r;yy,xx=np.mgrid[:64,:64];P=r.uniform(0,64,(15,2));g=r.uniform(-1,1,(15,2));q=xx*.9+yy*.45                 # big facets, each a plane of its own tilt
    d=np.hypot(xx[...,None]-P[:,0],(yy[...,None]-P[:,1])*1.4);k=d.argmin(2);o=np.sort(d,2);e=o[...,1]-o[...,0]
    lum=r.uniform(.1,.9,15)[k]+(g[k,0]*(xx-P[k,0])+g[k,1]*(yy-P[k,1]))/38
    T=((40,42,50),(66,66,74),(94,92,96),(126,122,122))
    for y in range(64):
        for x in range(64):
            c=T[int(np.clip(lum[y,x]*4,0,3))]
            if e[y,x]<.8:c=(26,26,34)
            s=y-(40-.45*x)+2.2*np.sin(x*.3)+1.2*np.sin(x*.71+1)
            if abs(s)<9:c=N3 if s<4 else N2 if s<7 else N1
            elif abs(s-9.5)<1:c=(26,26,34)
            t.px(x,y,c)
@fig(64,64)
def legna(t):
    top=[6,30,63]
    def alto(x):return 1+abs(x-31)*1.62 if x<52 else 1+abs(x-31)*1.62
    t.a[:]=0;L=[]
    for r in range(12):
        y=-1+r*5.4
        for c in range(-1,13):
            x=c*5.4+(2.7 if r%2 else 0)+1
            if y>=alto(x+2.7)-4 and 0<=x<=59:L.append((x,y))
    for x,y in L:t.ell(x-.8,y-.8,x+6.4,y+8,(34,22,18))
    for x,y in L:
        k=t.r.uniform(.82,1.12);c=np.array((214,162,98))*k;t.ell(x,y,x+5,y+7,(112,70,40));t.ell(x+.6,y+.6,x+4.6,y+6.2,c);t.ell(x+1.6,y+2,x+3.6,y+4.8,c*.72);t.px(int(x+2),int(y+3),c*1.15)
    for x in range(64):                                               # snow on the outer logs
        q=np.nonzero(t.a[:,x,3])[0]
        if len(q):
            for j in range(3):t.px(x,q[0]+j,N3 if j<2 else N1)
    t.piede(0,64,8)
@fig(64,64)
def neve_strati(t):
    t.rect(0,0,64,64,N1)
    y=0
    while y<64:
        p=t.r.uniform(0,6,2)
        for x in range(64):
            b=int(round(.9*np.sin(x*.19+p[0])+.7*np.sin(x*.47+p[1])))
            for j,c in enumerate((N3,N3,N2,N1,(120,84,56),(74,50,38),(30,24,28),N2)):
                yy=y+j+(b if 2<=j<=3 else 0)
                if yy<min(y+8,64):t.px(x,yy,c)
        for x in range(0,64,int(t.r.integers(18,30))):t.rect(x,y+4,x+1,y+6,(30,24,28))
        y+=8
@fig(32,64)
def tronco(t):
    for y in range(64):
        a=13 - (1 if y>58 else 0);b=20+(1 if y>56 else 0)
        for x in range(a,b):
            c=(104,92,76) if x<a+2 else (74,64,54) if x<a+4 else (46,40,36)
            if (y*3+x*5)%11<2:c=(28,24,24)
            t.px(x,y,c)
        if np.sin(y*.5)+np.sin(y*.21+1)>-.2:t.px(a,y,N3)
    for x0,y0,x1,y1 in((13,6,6,2),(20,12,27,7),(20,24,25,20),(13,17,8,14)):t.line(x0,y0,x1,y1,(56,48,42),1);t.line(x0,y0-1,x1,y1-1,N3,1)
    for x in range(9,25):t.px(x,63,N3);t.px(x,62,N3 if 10<x<23 else N2)
def persona(x0,x1,W,cx=None,tinta=None):
    a=np.array(Image.open(R+'pista/gente-inverno/gente_a_0.png').convert('RGBA')).astype(float)[:,x0:x1]
    if tinta:
        g=(a[...,3]>127)&(a[...,1]>a[...,0]*1.25)&(a[...,2]>a[...,0]*1.1);l=a[...,:3].max(2)/150;a[g,:3]=(l[...,None]*np.array(tinta))[g]
    im=Image.fromarray(np.clip(a,0,255).astype(np.uint8)).resize((W,64),Image.NEAREST);return np.array(im).astype(float)
@fig(32,64,False)
def uomo_a(t):t.a[:,3:29]=persona(35,61,26,tinta=(36,92,168))
@fig(64,64,False)
def uomo_b(t):t.a[:,1:63]=persona(2,33,62)
def fai(n):
    w,h,f,liv=F[n];t=Tela(n,w,h);f(t);a=t.rgba();r=np.array(Image.open(Q+'ref/raw_%s.png'%n).convert('RGBA'))
    L=lambda q:(q[q[...,3]>127][:,:3]@np.array((.3,.59,.11))).mean();r0=L(r);k0=L(a)/r0
    if liv:                                          # inside +-13% of today's light: a gain on what is not white, a few rounds
        for _ in range(18):
            k=L(a)/r0
            if .88<k<1.13:break
            g=(.97 if k>1 else 1.03);m=a[...,:3].min(2)<185;a[m,:3]=np.clip(a[m,:3].astype(float)*g,0,255).round()
    Image.fromarray(a).save(Q+'out/%s.png'%n);return k0,L(a)/r0
if __name__=='__main__':
    for n in sys.argv[1:] or F:print('%-13s light %.2f -> %.2f of today'%(n,*fai(n)))
