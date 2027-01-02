"""cose.py: all that people built: fences, the abandoned homestead, a dusty ute, an old outback bus, road signs, banners, the gantry. Own letters, invented names, number plate 151.
Each part lies where the disc's triangles look for it."""
from comune import *
CARTA=(214,206,190);NERO=(30,28,28);OCRA=(206,140,34);ROSSO=(170,52,28);GIALLO=(208,166,22);VERDE=(22,78,62);VERDES=(12,46,38);LEGNO=(84,68,50);RUG=(128,66,34);POL=np.array((168,98,48),float);VETRO=(34,44,46)
F={}
def fig(w,h):
    def d(f):F[f.__name__]=(w,h,f);return f
    return d
def polvere(t,y0,y1,forte=.55,seme=77):
    """red dust: thicker towards the ground"""
    m=t.a[...,3]>0;z=rumore(t.h,t.w,seme,.9)
    for y in range(max(0,y0),min(y1,t.h)):
        k=np.clip(forte*((y-y0)/(y1-y0))+.05*z[y],0,.75)[:,None]*m[y][:,None];t.a[y,:,:3]=t.a[y,:,:3]*(1-k)+POL*k
def vecchio(t,seme,quanto=.06,macchie=.08):
    """wear: uneven tone, stains that run down"""
    m=t.a[...,3]>0;z=1+quanto*rumore(t.h,t.w,seme,.7)+macchie*rumore(t.h,t.w,seme+1,5,1.6);t.a[m,:3]*=z[m][:,None]
def asse(t,x0,y0,x1,y1,c,seme=1):
    """a sawn or split rail lying along x: lit above, dark below, grain and cracks"""
    r=t.r;c=np.array(c,float)
    for y in range(y0,y1):
        k=np.interp(y,(y0,y0+1,y1-1),(1.24,1.02,.6)) if y1-y0>2 else (1.15,.7)[y-y0]
        for x in range(x0,x1):t.px(x,y,c*k*(1+.05*np.sin(x*.35+y*2.1)))
    for _ in range(int((x1-x0)*(y1-y0)*.03)):
        x,y=int(r.integers(x0,x1)),int(r.integers(y0,y1));n=int(r.integers(3,9));t.a[y,x:min(x+n,x1),:3]*=r.choice([.74,1.14])
def ritto(t,x0,y0,x1,y1,c):
    r=t.r;c=np.array(c,float);w=x1-x0
    for x in range(x0,x1):
        k=np.interp((x-x0+.5)/w,(0,.3,1),(1.12,1.08,.56))
        for y in range(y0,y1):t.px(x,y,c*k*(1+.05*np.sin(y*.4+x*2)))
    for _ in range(int((y1-y0)*w*.03)):
        x,y=int(r.integers(x0,x1)),int(r.integers(y0,y1));n=int(r.integers(3,8));t.a[y:min(y+n,y1),x,:3]*=r.choice([.74,1.14])
# ---- fences
def fili_di_ferro(t,x1):
    for i,y in enumerate((5,13,23,35,47,57)):
        for x in range(x1):
            q=y+int(round((1.1 if i<2 else .7)*np.sin(np.pi*((x%32)/32))));t.px(x,q,np.array((66,56,46))*(1.15 if (x+i)%7<3 else .8))
            if i<2 and x%8==4:t.px(x,q-1,(120,106,88));t.px(x+1 if x+1<x1 else x,q+1,(60,50,42))
@fig(64,64)
def rete(t):
    """stock fence: six wires (two barbed) between split posts of grey mulga"""
    fili_di_ferro(t,64);ritto(t,0,0,2,64,LEGNO);ritto(t,31,3,33,64,np.array(LEGNO)*.8);polvere(t,44,66,.6)
@fig(64,64)
def rete_fine(t):
    fili_di_ferro(t,59);ritto(t,0,0,2,64,LEGNO);ritto(t,31,3,33,64,np.array(LEGNO)*.8);ritto(t,58,0,64,64,np.array(LEGNO)*1.05);polvere(t,44,66,.6)
    for y in(5,13,23,35,47,57):t.rect(58,y,64,y+1,(58,50,42))
@fig(64,64)
def steccato(t):
    """old post and rail: grey-brown timber, rusty bolts"""
    c=(78,48,32);ritto(t,0,2,2,64,np.array(c)*.8);ritto(t,31,2,34,64,np.array(c)*.86);asse(t,0,0,64,7,c);asse(t,0,34,64,41,np.array(c)*.94)
    for y in(3,37):
        for x in(1,32):t.px(x,y,(44,28,20));t.px(x,y-1,(150,96,60))
    for x in range(64):
        if t.r.random()<.35:t.a[0,x]=0
    polvere(t,40,68,.6)
BIANCO=(196,190,176)
def bianco_(t,su=None):
    for x in((17,19),(45,47)):ritto(t,x[0],4,x[1],64,np.array(BIANCO)*.84)
    asse(t,0,26,64,33,BIANCO);asse(t,0,48,64,55,np.array(BIANCO)*.96)
    if su is None:asse(t,0,0,64,7,np.array(BIANCO)*1.03)
    else:
        for x in range(64):
            y=int(round(su*x/63))
            t.a[:y,x]=0
            for j in range(7):t.px(x,y+j,np.array(BIANCO)*(1.24,1.06,1.03,1.,.95,.85,.62)[j]*(1+.04*np.sin(x*.35)))
def scrosta(t,n):
    """paint coming off: grey wood shows"""
    for _ in range(n):
        x,y=int(t.r.integers(0,64)),int(t.r.integers(0,64));m=int(t.r.integers(1,5))
        for j in range(m):
            if x+j<64 and t.a[y,x+j,3]:t.px(x+j,y,(132,112,90))
@fig(64,64)
def bianco(t):bianco_(t);scrosta(t,130);polvere(t,30,70,.5)
@fig(64,64)
def bianco_fine(t):bianco_(t,8);ritto(t,60,0,64,64,BIANCO);scrosta(t,130);polvere(t,30,70,.5)
@fig(16,32)
def bianco_pieno(t):
    """white painted post, plain"""
    ritto(t,0,0,16,32,(208,200,186));vecchio(t,11,.02,.03);polvere(t,16,40,.4)
@fig(16,32)
def paletto(t):
    """grey steel post of the signs: fills the picture"""
    for x in range(16):t.rect(x,0,x+1,32,np.array((142,136,128))*np.interp(x,(0,4,15),(1.12,1.04,.6)))
    for y in range(3,32,7):t.rect(6,y,10,y+2,(66,60,56))
    vecchio(t,12,.03,.04);polvere(t,16,36,.45)
# ---- the homestead: sandstone and weatherboard, iron roof gone rusty
PIETRE=[(128,102,68),(110,88,60),(140,114,78),(104,80,54),(120,90,58),(132,108,80)]
def muro(t,x0,y0,x1,y1,alto=5,k=1.):
    y=y0;i=0
    while y<y1:
        a=min(y+alto,y1);x=x0-int(t.r.integers(0,8))
        while x<x1:
            l=int(t.r.integers(7,13));c=np.array(PIETRE[t.r.integers(6)])*k*t.r.uniform(.9,1.06);X0,X1=max(x,x0),min(x+l,x1);t.rect(X0,y,X1,a,(64,50,38));t.rect(X0,y,X1-1,a-1,c);t.rect(X0,y,X1-1,y+1,c*1.14)
            if a-y>3:t.rect(X0,a-2,X1-1,a-1,c*.82)
            x+=l
        y=a;i+=1
def tavole(t,x0,y0,x1,y1,c=(112,98,78),passo=4):t.assi_o(x0,y0,x1,y1,c,passo,fuga=.5,luce=1.14,var=.09)
def buio(t,x0,y0,x1,y1):t.rect(x0,y0,x1,y1,(20,17,16))
@fig(64,32)
def casa_a(t):
    """side wall under the slope of the roof"""
    muro(t,0,0,64,32,5,.78);t.poly([(0,0),(63,0),(63,3),(20,3),(0,11)],(26,22,19));t.line(0,11,20,3,(142,112,76),1);t.line(0,12,20,4,(60,46,34),1);t.rect(20,3,64,4,(96,74,52));t.mul(0,5,64,9,.82);vecchio(t,21);polvere(t,20,36,.5)
@fig(128,32)
def lamiera(t):
    """corrugated iron: sheets, nails, rust that runs from them"""
    z=rumore(32,128,31,5,2.2);z2=rumore(32,128,32,1.1,.7)
    for x in range(128):
        k=1.+.15*np.sin(x*2*np.pi/4+.6)
        for y in range(32):
            q=np.clip((z[y,x]+.4*z2[y,x]-.55)*1.1+.35*(y>27),0,.85);t.px(x,y,(np.array((160,158,154))*(1-q)+np.array(RUG)*1.12*q)*k*(1-.05*(y/32)))
    for x in(31,63,95):t.rect(x,0,x+1,32,(98,90,84));t.rect(x+1,0,x+2,32,(186,180,172))
    for y in(3,16,29):
        for x in range(2,128,8):t.px(x,y,(84,60,44));t.px(x,min(31,y+1),RUG);t.px(x,min(31,y+2),np.array(RUG)*1.2)
    t.rect(0,15,128,16,(128,120,112))
@fig(64,32)
def casa_b(t):
    """back wall: weatherboards, a window without panes"""
    tavole(t,0,4,64,32,(94,86,68));t.rect(0,0,64,2,(40,32,26));t.rect(0,2,64,3,(142,112,76));t.rect(0,3,64,4,(50,40,32))
    t.rect(17,4,31,24,(132,112,84));buio(t,19,5,29,22);t.rect(24,5,25,22,(108,90,66));t.rect(17,22,31,24,(150,128,96));t.rect(17,24,31,25,(44,36,30))
    for x0,x1,y0,y1 in((42,55,12,16),(4,13,20,24)):t.rect(x0,y0,x1,y1-1,(62,48,36));t.rect(x0,y1-1,x1,y1,(122,104,78))
    t.mul(0,4,64,7,.75);vecchio(t,41);polvere(t,20,38,.55)
@fig(64,30)
def casa_c(t):
    """the gable: boards standing under the bargeboards, a round vent"""
    t.rect(0,0,64,30,(24,21,18));m=Tela('timpano',64,30);m.assi_v(0,0,64,30,(108,94,72),4,vecchio=.05)
    for y in range(30):
        q=(y-5)/23*31
        if q>0:a,b=max(0,int(35-q)),min(64,int(35+q*.93));t.a[y,a:b]=m.a[y,a:b]
    t.line(35,4,3,28,(156,128,92),2);t.line(35,4,63,28,(118,92,64),2);t.ell(30,14,40,24,(150,126,92));t.ell(31,15,39,23,(20,17,16));t.rect(31,18,39,19,(108,88,62));t.rect(3,28,63,30,(140,114,80));vecchio(t,51);polvere(t,18,40,.35)
@fig(64,32)
def casa_d(t):
    """end wall: old iron sheets standing on stone"""
    for x in range(64):
        for y in range(24):t.px(x,y,np.array((106,94,74))*(1+.13*np.sin(x*2*np.pi/4))*(.72 if y<4 else 1))
    muro(t,0,24,64,32,4,.86);t.rect(0,23,64,24,(52,42,34))
    for x in(17,40):t.rect(x,0,x+1,24,(60,50,40))
    z=rumore(32,64,61,3.5,1.6);q=np.clip(z*.5-.1,0,.6)[...,None]*(np.arange(32)[:,None,None]<23);t.a[...,:3]=t.a[...,:3]*(1-q)+np.array(RUG)*.95*q;vecchio(t,62);polvere(t,20,38,.5)
@fig(128,32)
def casa_e(t):
    """the front under the veranda: dark above, two windows, a door left open, the light on the low wall"""
    muro(t,0,0,128,32,5,.72);k=np.interp(np.arange(32),(0,8,18,32),(.16,.22,.7,1.));t.a[...,:3]*=k[:,None,None]
    for x in(28,60):t.rect(x-2,2,x+17,21,(56,44,32));buio(t,x,2,x+15,19);t.rect(x-2,19,x+17,21,(134,110,80));t.rect(x+7,2,x+8,19,(44,34,26))
    t.rect(86,6,112,32,(74,58,42));t.rect(88,8,110,32,(146,140,122));t.assi_v(88,8,110,32,(140,134,116),7,fuga=.7,luce=1.08,var=.04);t.rect(88,8,110,11,(92,88,78));t.px(107,20,(60,48,36));t.px(107,21,(60,48,36));vecchio(t,71);polvere(t,20,38,.45)
@fig(64,32)
def veranda(t):
    """post at the left, a panel of rails between two posts at the right"""
    c=(116,98,74)
    for x0,x1 in((0,2),(29,33),(60,64)):ritto(t,x0,0,x1,32,c)
    for y,h in((2,2),(7,2),(11,2),(15,1),(19,2)):asse(t,33,y,60,y+h,np.array(c)*.94)
    polvere(t,16,38,.4)
# ---- the ute: once white, forty summers of red dust
UTE=(202,194,176);UTEB=(150,140,120);UTES=(98,88,74)
def ruota(t,cx,cy,rx=10,ry=13):
    t.ell(cx-rx,cy-ry,cx+rx,cy+ry,(26,23,22));t.ell(cx-rx*.62,cy-ry*.62,cx+rx*.62,cy+ry*.62,(164,146,122));t.ell(cx-rx*.44,cy-ry*.46,cx+rx*.44,cy+ry*.46,(84,72,60));t.ell(cx-rx*.2,cy-ry*.2,cx+rx*.2,cy+ry*.2,(172,154,128))
def fianco(t,p,vetri):
    t.poly(p,UTE)
    for y in range(64):
        for x in range(64):
            if t.a[y,x,3] and y>=20:t.a[y,x,:3]=np.array(UTE)*np.interp(y,(20,27,29,30,44,53),(1.06,1.03,.8,.95,.82,.6))
@fig(64,64)
def furgone_a(t):
    """front half of the side, nose to the right"""
    fianco(t,[(0,0),(10,0),(20,19),(40,23),(61,28),(61,52),(0,52)],0);t.poly([(0,3),(8,3),(15,19),(0,19)],VETRO);t.poly([(0,3),(4,3),(0,13)],(88,98,94));t.line(9,1,18,19,(232,224,204),1);t.rect(0,20,40,21,(226,218,198));t.rect(1,24,6,26,NERO);t.rect(17,21,18,48,UTES);t.rect(58,31,61,37,(206,176,120));t.rect(0,48,34,52,(110,96,76))
    t.ell(32,33,53,63,(24,21,20));polvere(t,26,56,.72);ruota(t,42,50);t.a[:20,21:,:]=0;t.a[52:,:32]=0;t.a[52:,54:]=0
@fig(64,64)
def furgone_b(t):
    """rear half: the tray, the back of the cab at the right"""
    fianco(t,[(2,20),(49,20),(55,0),(61,0),(61,52),(16,52),(0,46),(0,24)],0);t.rect(2,19,50,21,(92,80,66));t.rect(2,21,50,22,(222,214,194))
    for x in(11,22,36):t.rect(x,20,x+1,24,UTES)
    t.rect(49,20,50,50,UTES);t.rect(0,32,4,40,(158,44,26));t.rect(0,36,4,38,(200,130,50));t.rect(56,4,57,20,UTEB);t.ell(18,33,40,63,(24,21,20));polvere(t,26,56,.72);ruota(t,29,50);t.a[53:,:18]=0;t.a[53:,41:]=0;t.a[:19,:48]=0
@fig(64,64)
def furgone_c(t):
    """the front: windscreen, bonnet, lamps, grille, bar; the wheels below"""
    t.rect(0,0,64,51,UTE);t.rect(0,0,64,1,(222,214,194));t.rect(1,1,63,15,(28,30,30));t.rect(2,2,62,14,VETRO);t.poly([(12,2),(24,2),(15,14),(3,14)],(84,96,94));t.poly([(32,2),(35,2),(26,14),(23,14)],(84,96,94));t.line(8,14,30,12,NERO,1);t.line(34,14,56,12,NERO,1)
    for y in range(15,33):
        for x in range(64):t.px(x,y,np.array(UTE)*(1.05-.008*(y-15)-.08*abs(x-31.5)/32+.03*np.sin(x*.25)))
    for x in(14,49):t.line(x,16,x+(2 if x<32 else -2),32,UTEB,1)
    t.rect(0,33,64,41,UTEB);t.rect(15,33,48,41,(34,30,28));[t.rect(16,y,47,y+1,(118,104,86)) for y in(35,38)]
    for x in(4,50):t.ell(x,32,x+9,41,(82,72,62));t.ell(x+1,33,x+8,40,(196,184,150));t.ell(x+2,34,x+5,37,(222,214,190))
    t.rect(0,41,64,46,(142,130,112));t.rect(0,41,64,42,(186,174,152));t.rect(0,46,64,51,(66,56,46));t.rect(23,41,41,48,NERO);t.rect(24,42,40,47,CARTA);t.scritta('151',26,42,38,47,NERO,soglia=100);polvere(t,24,56,.66)
    for x0,x1 in((0,10),(53,64)):t.rect(x0,51,x1,63,(34,30,28));[t.rect(x0,y,x1,y+1,(62,50,42)) for y in(53,57,61)]
@fig(64,64)
def furgone_d(t):
    """the rear above, the canvas of the tray below"""
    t.rect(0,0,64,42,UTE);t.rect(6,0,57,14,(30,30,30));t.rect(8,1,55,12,(58,62,60));t.poly([(16,1),(28,1),(20,12),(8,12)],(92,100,98));t.rect(0,14,64,15,(224,216,196));t.rect(0,30,64,31,UTES)
    for x0 in(1,57):t.rect(x0,17,x0+6,29,(150,38,24));t.rect(x0,21,x0+6,24,(204,132,48));t.rect(x0,17,x0+6,18,(196,86,62))
    t.rect(21,20,42,28,NERO);t.rect(22,21,41,27,CARTA);t.scritta('151',25,21,38,27,NERO,soglia=100);t.rect(0,34,64,38,(142,130,112));t.rect(0,34,64,35,(182,170,148));t.rect(0,38,64,42,(48,42,36));polvere(t,16,52,.6)
    z=rilievo(rumore(64,64,81,5,2.));c=np.array((92,98,66))
    for y in range(42,64):
        for x in range(64):t.px(x,y,c*(1+.12*z[y,x]-.004*(y-42)))
    t.rect(0,42,64,43,(134,138,98))
    for x in range(3,64,8):t.px(x,44,(190,172,130));t.px(x,45,(40,40,30))
# ---- the bus
BUS=(206,198,180);FASCIA=(182,78,36);TELAIO=(112,96,80)
@fig(64,60)
def autobus_a(t):
    """front part of the side: five windows, orange band, wheels"""
    t.poly([(4,0),(64,0),(64,45),(0,45),(0,22)],BUS);t.rect(4,0,64,2,FASCIA);t.rect(4,2,64,3,(228,220,202));t.rect(4,3,64,4,TELAIO)
    for x in range(64):
        for y in range(18,24):
            if t.a[y,x,3]:t.a[y,x,:3]*=.96
    for x0,x1 in((4,15),(17,28),(29,39),(40,51),(52,64)):
        t.rect(x0-1,4,x1+1,20,(150,138,120));t.rect(x0,5,x1,19,(26,28,28));t.rect(x0,9,x1,10,(126,116,102));t.poly([(x0+1,18),(x0+5,10),(x0+8,10),(x0+4,18)],(66,74,74))
    t.rect(0,24,64,30,FASCIA);t.rect(0,24,64,25,(210,112,62));t.rect(0,30,64,31,(84,66,52));t.rect(0,31,64,44,(156,146,130));t.rect(0,44,64,45,(58,48,40))
    for x in(20,34,48):t.rect(x,31,x+1,44,(122,110,96))
    t.rect(1,33,4,37,(206,176,120));polvere(t,18,54,.68)
    for x in(12.5,58):t.ell(x-9,30,x+9,56,(40,34,30));ruota(t,x,48,6.6,11.5);t.ell(x-3.5,42,x+3.5,54,(70,58,48));t.ell(x-1.6,45,x+1.6,51,(140,118,94))
    t.a[45:,22:49]=0;t.a[45:,:4]=0
@fig(64,64)
def gomma(t):
    """tyre treads at the left and right edge"""
    for x0 in(0,50):
        for x in range(14):
            for y in range(64):
                v=(y+abs(x-6.5)*1.1)%8;t.px(x0+x,y,np.array((60,44,36))*(1.25 if 2<v<4 else .5 if v<1.6 else .95)*(.62 if x in(0,13) else 1))
        t.rect(x0+6,0,x0+8,64,(34,26,23))
    vecchio(t,91,.06,.05)
@fig(64,64)
def autobus_b(t):
    """the front: two panes, dark nose, round lamps, plate 151 (49 rows are seen)"""
    t.rect(0,0,64,49,FASCIA);t.rect(0,0,64,1,(214,118,68));t.rect(18,1,46,5,(34,30,28));t.scritta('OUTBACK',20,1,45,5,(196,176,120),True,soglia=88)
    for x0,x1 in((2,30),(33,62)):t.rect(x0-1,5,x1+1,24,(70,40,26));t.rect(x0,6,x1,23,VETRO);t.poly([(x0+9,6),(x0+17,6),(x0+9,23),(x0+1,23)],(78,90,90));t.line(x0+4,22,x0+20,18,NERO,1)
    t.rect(0,25,64,49,(48,40,36));t.rect(0,25,64,26,(120,64,38));t.rect(18,29,46,38,(30,26,24));[t.rect(19,y,45,y+1,(84,70,58)) for y in(30,32,34,36)]
    for x in(9,46):t.ell(x,29,x+9,38,(92,78,64));t.ell(x+1,30,x+8,37,(200,186,150));t.ell(x+2,31,x+5,34,(224,214,188))
    t.rect(0,41,64,45,(128,112,94));t.rect(0,41,64,42,(170,152,128));t.rect(24,40,41,47,NERO);t.rect(25,41,40,46,CARTA);t.scritta('151',27,41,38,46,NERO,soglia=100);polvere(t,20,56,.55)
@fig(64,52)
def autobus_c(t):
    """rear part of the side, the overhang rising below"""
    t.rect(0,0,64,52,BUS);t.rect(0,0,64,7,FASCIA);t.rect(0,0,64,1,(210,112,62));t.rect(0,7,64,8,TELAIO)
    for y in range(8,30):t.a[y,:,:3]*=1.02-.006*(y-8)
    for x in(16,32,48):t.rect(x,8,x+1,30,(164,152,134));[t.px(x+2,y,(134,122,104)) for y in range(10,30,4)]
    t.rect(0,30,64,34,FASCIA);t.rect(0,30,64,31,(210,112,62));t.rect(0,34,64,35,(84,66,52));t.rect(0,35,64,52,(150,140,124));[t.rect(36,y,58,y+1,(84,74,64)) for y in(37,39,41)];polvere(t,14,56,.62)
    for x in range(64):
        y=int(51-(x-8)*.17) if x>8 else 50;t.a[y+1:,x]=0;t.rect(x,y,x+1,y+1,(40,32,28))
@fig(64,61)
def autobus_d(t):
    """the rear: door, spare lamps, ladder; a chimney at the upper right where the disc has its tanks"""
    t.rect(0,0,64,61,(170,132,98));t.rect(0,0,64,10,(146,58,28));t.rect(0,10,64,11,(206,170,134));t.rect(0,11,64,12,(84,56,40))
    for y in range(12,46):t.a[y,:,:3]*=1.03-.006*(y-12)
    t.rect(16,13,41,46,(92,62,44));t.rect(17,14,40,45,(162,122,88));t.rect(19,16,38,28,(26,26,26));t.poly([(24,16),(30,16),(25,28),(20,28)],(70,74,70));t.rect(36,32,38,36,(60,46,36));t.rect(4,14,6,46,(112,82,60));t.rect(10,14,12,46,(112,82,60));[t.rect(4,y,12,y+1,(188,150,112)) for y in range(16,46,5)]
    t.rect(44,0,64,15,(34,26,24))
    for x in(45,55):t.rect(x,3,x+8,13,(150,96,66));t.rect(x+1,3,x+3,13,(194,144,106));t.rect(x+6,3,x+8,13,(84,50,36));t.rect(x+3,1,x+5,3,(120,80,58))
    for x in(47,):t.rect(x,30,x+8,41,(150,38,24));t.rect(x,34,x+8,37,(204,132,48))
    t.rect(0,46,64,52,(140,56,28));t.rect(0,46,64,47,(188,94,56));t.rect(0,52,64,61,(40,30,26));t.rect(0,52,64,54,(150,112,80));t.rect(22,53,39,59,NERO);t.rect(23,54,38,58,CARTA);t.scritta('151',25,54,36,58,NERO,soglia=100);polvere(t,10,66,.55)
# ---- signs
def nitido(t,x0,y0,l,h,polis,giro,c,fondo):
    """silhouettes drawn upright on a square (0-100), turned by giro degrees as the triangles want, cut to the dots"""
    K=1024;m=Image.new('L',(K,K));d=ImageDraw.Draw(m)
    for p in polis:
        v=p[-1] if isinstance(p[-1],(int,float)) else 1
        q=[(a*K/100,b*K/100) for a,b in (p if v==1 else p[:-1])]
        if v==1:d.polygon(q,fill=255)
        else:
            d.line(q,fill=255,width=int(v*K/100),joint='curve')
            for a,b in q:r=v*K/200;d.ellipse((a-r,b-r,a+r,b+r),fill=255)
    m=np.array(m.rotate(giro,Image.BICUBIC).resize((l,h),Image.BOX))/255.
    for y in range(h):
        for x in range(l):
            k=np.clip((m[y,x]-.25)/.4,0,1)
            if k>0:t.a[y0+y,x0+x,:3]=t.a[y0+y,x0+x,:3]*(1-k)+np.array(c)*k
CANGURO=[[(30,42),(40,36),(52,38),(63,50),(67,62),(60,70),(50,66),(42,56),(34,54)],[(33,48),(26,34),7],[(28,33),(18,33),9],[(27,30),(24,20),3],[(30,30),(30,20),3],[(60,62),(74,68),(88,60),4.5],[(58,64),(48,76),(60,82),6],[(60,82),(48,86),4],[(38,52),(30,60),(26,58),3]]
CAMMELLO=[[(30,46),(38,40),(44,28),(51,38),(56,40),(62,28),(69,40),(73,50),(70,60),(34,60)],[(32,50),(22,52),(17,36),7],[(17,35),(9,37),6.5],[(38,58),(37,72),(38,86),4.5],[(45,58),(45,86),3.6],[(62,58),(62,86),3.6],[(69,56),(71,72),(69,86),4.5],[(73,46),(78,58),2.6]]
VOMBATO=[[(22,56),(26,46),(38,38),(56,36),(72,42),(80,54),(79,66),(68,70),(36,70),(26,66)],[(28,54),(18,60),11],[(28,46),(26,39),5],[(36,68),(35,78),7],[(46,68),(46,78),6],[(64,68),(64,78),6],[(73,66),(74,78),7]]
STRADINA=[[(38,82),(38,64),(44,50),(38,34),(40,18),7],[(62,82),(62,64),(56,50),(62,34),(60,18),7]]
BIVIO=[[(44,84),(44,18),11],[(44,64),(58,50),(76,44),10]]
@fig(64,64)
def cartelli(t):
    """atlas: camel, wombat, NEXT 15 KM, kangaroo, the back of the boards, the posts (columns 59-63)"""
    SC=(34,30,26);t.rect(0,0,64,64,GIALLO);t.rect(0,38,30,64,GIALLO)
    for x0,x1,y0,y1 in((0,30,0,25),(30,59,0,25),(0,30,38,64)):
        t.rect(x0,y0,x1,y1,GIALLO);t.rect(x0+1,y0+1,x1-1,y0+2,SC);t.rect(x0+1,y1-2,x1-1,y1-1,SC);t.rect(x0+1,y0+1,x0+2,y1-1,SC);t.rect(x1-2,y0+1,x1-1,y1-1,SC)
    nitido(t,2,2,26,21,CAMMELLO,45,SC,0);nitido(t,32,2,25,21,VOMBATO,45,SC,0);nitido(t,2,40,26,22,CANGURO,135,SC,0)
    t.rect(0,25,59,38,GIALLO);t.rect(0,25,59,26,SC);t.rect(0,37,59,38,SC);t.scritta('NEXT 15 KM',4,28,56,35,SC,True,soglia=105)
    t.rect(30,38,59,64,(118,112,102));t.rect(30,38,59,39,(156,150,138))
    for y in range(38,64):
        for x in range(30,59):t.a[y,x,:3]*=1+.03*np.sin(x*.5+y*.23)
    for x,k in zip(range(59,64),(1.14,1.04,.94,.8,.62)):t.rect(x,0,x+1,64,np.array((128,122,112))*k)
    vecchio(t,101,.025,.03);polvere(t,30,110,.3)
@fig(32,64)
def cartelli_b(t):
    SC=(34,30,26);t.a[:]=0
    for y,p in((0,STRADINA),(32,BIVIO)):
        t.rect(0,y,31,y+31,OCRA);t.rect(1,y+1,30,y+2,SC);t.rect(1,y+29,30,y+30,SC);t.rect(1,y+1,2,y+30,SC);t.rect(29,y+1,30,y+30,SC);nitido(t,2,y+2,27,27,p,-45,SC,0)
    vecchio(t,111,.025,.04)
@fig(64,64)
def incendio(t):
    """FIRE DANGER: the half dial from green to red, hand on orange"""
    t.rect(0,0,64,37,(204,198,182));t.rect(0,0,64,1,(224,218,202));t.rect(0,36,64,37,(120,110,96));t.scritta('FIRE DANGER',4,2,60,8,(152,48,26),True,soglia=100);C=((34,112,72),(58,132,140),(206,168,40),(208,112,36),(166,42,26))
    for y in range(9,35):
        for x in range(8,56):
            dx,dy=x+.5-32,34.5-y;d=np.hypot(dx,dy)
            if d<24 and dy>=0:
                a=(np.pi-np.arctan2(dy,dx))/np.pi*5;t.px(x,y,(60,52,46) if d>23 or a%1<.07*24/max(d,4) and a>.2 else np.array(C[min(4,int(a))])*(1.05 if d>9 else .9))
    t.ell(27,30,37,39,(204,198,182));t.line(32,34,42,17,NERO,2);t.ell(30,32,35,37,NERO);t.rect(0,35,64,36,(204,198,182));t.rect(0,36,64,37,(120,110,96));vecchio(t,121,.02,.02)
    for x in(10,51):ritto(t,x,37,x+3,64,(150,132,108))
    polvere(t,20,76,.45)
@fig(64,64)
def incendio_retro(t):
    t.rect(0,0,64,37,(82,100,86));t.rect(0,0,64,1,(118,134,116));t.rect(0,36,64,37,(40,48,42))
    for y in(5,30):t.rect(1,y,62,y+2,(118,104,84));t.rect(1,y+2,62,y+3,(38,44,38))
    for x in(10,51):ritto(t,x,2,x+3,64,(140,114,84))
    vecchio(t,131,.03,.04);polvere(t,20,76,.45)
# ---- banners and gantry
def telo(t,c,su,giu,palo=True):
    """cloth between two poles: su/giu = how much its edges sag, soft folds that fall from the corners"""
    for x in range(1,t.w-1):
        s=1-((x-(t.w-1)/2)/((t.w-1)/2))**2;a=int(round(su*s));b=t.h-int(round(giu*s))-1
        for y in range(a,b):
            u=min(x,t.w-1-x);p=np.sin((u*.9-(y-a)*.75)*.62)*np.exp(-u/20)*.11+.05*np.sin(x*.33+y*.12)-.10*(y-a)/(b-a);t.px(x,y,np.array(c)*(1+p))
        t.px(x,a,np.array(c)*.8);t.px(x,b-1,np.array(c)*.72)
    for x in(0,t.w-1):t.rect(x,0,x+1,t.h,(142,126,104))
def denti(t,x0,x1,y,c,alto=3,passo=8,giu=True):
    """a row of low triangles: the ranges on the horizon"""
    for x in range(x0,x1):
        q=alto-int(abs((x-x0)%passo-passo/2)*2*alto/passo)
        for j in range(q):t.px(x,y-j if giu else y+j,c)
@fig(64,32)
def striscione_a(t):
    telo(t,CARTA,4,2)
    for x in range(1,63):
        a=int(round(4*(1-((x-31.5)/31.5)**2)))+2
        for j in range(4):
            if (x-1)%16<13:t.px(x,a+j,np.array(ROSSO)*(1.08 if j<2 else .92))
    t.scritta('OUTBACK',8,12,56,22,NERO,soglia=105);denti(t,8,56,26,ROSSO,3)
@fig(64,32)
def striscione_b(t):
    telo(t,VERDE,2,2);t.ell(5,7,21,23,OCRA);t.rect(4,17,22,25,VERDE);t.rect(5,17,21,18,ROSSO);t.scritta('ROO 151',24,9,60,20,CARTA,True,ombra=VERDES,soglia=105)
    for x in range(5,60):t.px(x,24,OCRA)
@fig(32,128)
def torre_a(t):
    torre(t)
    for y in(4,15):tubo(t,18,y,29,y,w=2)
    t.rect(9,27,29,32,(70,66,60));t.rect(9,27,29,28,(150,146,136));m=Tela('verticale',93,28,(196,188,172))
    for x in range(93):m.a[:,x,:3]*=1+.07*np.sin(x*.21)+.04*np.sin(x*.57)
    m.rect(0,0,93,3,ROSSO);m.rect(0,25,93,28,OCRA);m.scritta('OUTBACK 151',5,7,88,20,NERO);t.a[34:127,1:29]=np.rot90(m.a,1)
    tubo(t,0,32,32,32);nodi(t,(32,));t.rect(0,126,32,128,(92,92,88));t.rect(29,34,30,126,TUBO);t.rect(30,34,32,126,(70,70,68))
@fig(32,128)
def torre_b(t):
    torre(t);t.rect(3,34,29,128,(128,120,106))
    for y in range(34,128):
        for x in range(3,29):t.a[y,x,:3]*=1.02+.12*np.sin(x*.7+.8*np.sin(y*.09))-.1*(y-34)/94
    for y in(50,82):tubo(t,3,y,29,y)
    tubo(t,3,32,29,32);tubo(t,27,53,6,126);nodi(t,(32,50,82))
@fig(32,128)
def torre_c(t):
    torre(t)
    for y in(32,50,82):tubo(t,3,y,29,y)
    for y in(66,96,108):tubo(t,3,y,29,y,.9,2)
    tubo(t,4,37,27,80);tubo(t,27,86,5,118);nodi(t,(32,50,82))
@fig(128,32)
def traversa(t):
    tubo(t,0,2,128,2);tubo(t,0,11,128,11,w=2);t.rect(0,23,128,27,(96,96,92));t.rect(0,23,128,24,(160,160,152));t.rect(0,26,128,27,(56,56,54))
    t.rect(8,2,120,24,(202,194,178));t.rect(8,2,120,3,(222,214,198));t.rect(8,23,120,24,(140,130,112));t.rect(8,4,120,6,ROSSO);denti(t,8,120,22,OCRA,2);t.scritta('OUTBACK 151',18,8,110,19,NERO)
    for x in(8,119):t.rect(x,2,x+1,24,(150,146,136))
@fig(16,128)
def palo(t):
    """a stack of sleepers and sandstone blocks between two dark edges"""
    t.rect(0,0,16,128,(52,42,34));y=0;k=0
    while y<128:
        e=min(y+int(t.r.integers(6,10)),128);c=np.array(PIETRE[t.r.integers(6)] if k%3 else (96,74,54))*t.r.uniform(.86,1.);t.rect(1,y,15,e-1,c);t.rect(1,y,15,y+1,c*1.18);t.rect(14,y+1,15,e-1,c*.7);t.rect(1,e-2,15,e-1,c*.78)
        for _ in range(7):
            x,z=int(t.r.integers(1,12)),int(t.r.integers(y+1,max(y+2,e-1)));t.a[z,x:x+(1 if k%3 else 4),:3]*=t.r.choice([.82,1.12])
        y=e;k+=1
