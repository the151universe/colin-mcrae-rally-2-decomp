"""cose.py: tape, banners, boards, gantry tower, parked car, and four things that are not on the disc (bunting, dry-stone wall, white house, chapel). Own letters, invented names."""
from comune import *
CARTA=(222,220,210);BLU=(26,62,138);BLUS=(14,34,84);ROSSO=(186,44,32);GIALLO=(214,168,28);NERO=(26,28,32);TUBO=(94,95,92)
F={}
def fig(w,h):
    def d(f):F[f.__name__]=(w,h,f);return f
    return d
def telo(t,c,su,giu,palo=True):
    """cloth between two poles: su/giu = how much its upper and lower edge sag, soft folds that fall from the corners"""
    x0,x1=(1,t.w-1) if palo else (0,t.w)
    for x in range(x0,x1):
        s=1-((x-(t.w-1)/2)/((t.w-1)/2))**2;a=int(round(su*s));b=t.h-int(round(giu*s))-1
        for y in range(a,b):
            u=min(x,t.w-1-x);p=np.sin((u*.9-(y-a)*.75)*.62)*np.exp(-u/20)*.11+.05*np.sin(x*.33+y*.12)-.10*(y-a)/(b-a)
            t.px(x,y,np.array(c)*(1+p))
        t.px(x,a,np.array(c)*.8);t.px(x,b-1,np.array(c)*.72)
    if palo:
        for x in(0,t.w-1):t.rect(x,0,x+1,t.h,(150,148,140))
def greca(t,x0,x1,y,c):
    """a Greek key, 4 dots high, 8 long"""
    M=("11111110","10000010","10111010","10100010")
    for x in range(x0,x1):
        for j in range(4):
            if M[j][(x-x0)%8]=='1':t.px(x,y+j,c)
def tubo(t,x0,y0,x1,y1,k=1.,w=3):
    """steel tube, lit on the left or on top"""
    c=np.array(TUBO)*k
    if x0==x1:
        for i,q in enumerate((1.25,1.,.58)[:w]):t.rect(x0+i,y0,x0+i+1,y1,c*q)
    elif y0==y1:
        for i,q in enumerate((1.25,1.,.58)[:w]):t.rect(x0,y0+i,x1,y0+i+1,c*q)
    else:t.line(x0,y0,x1,y1,c*.55,2);t.line(x0,y0-1,x1,y1-1,c*1.05,1)
@fig(64,64)
def nastro(t):
    for x in(0,62):t.rect(x,0,x+1,64,(134,104,70));t.rect(x+1,0,x+2,64,(84,62,42));[t.px(x,y,(96,74,50)) for y in range(3,64,7)];t.rect(x,0,x+2,1,(170,140,100))
    for x in range(64):
        y=int(round(11+7*(1-((x-31.5)/31.5)**2)+.6*np.sin(x*.5)));c=(196,40,30) if (x//5)%2 else CARTA
        for j in range(3):t.px(x,y+j,np.array(c)*(1.,.95,.72)[j])
@fig(64,32)
def striscione_a(t):
    telo(t,CARTA,4,2)
    for x in range(1,63):
        a=int(round(4*(1-((x-31.5)/31.5)**2)))+2
        for j in range(4):
            if (x-1)%16<13:t.px(x,a+j,np.array(ROSSO)*(1.08 if j<2 else .92))
    t.scritta('EGEO RALLY',4,13,60,26,NERO,True,soglia=105)
@fig(64,32)
def striscione_b(t):
    telo(t,BLU,2,2);t.scritta('OLIO 151',6,8,58,22,CARTA,True,ombra=BLUS,soglia=105)
    for x in range(6,58):t.px(x,25,GIALLO)
@fig(64,32)
def insegna_a(t):
    t.rect(0,0,64,27,CARTA);t.rect(0,0,64,1,(196,194,182));t.rect(0,25,64,27,(150,140,122))
    for x in range(1,64,16):t.rect(x,2,x+13,6,ROSSO)
    t.scritta('EGEO RALLY',4,10,60,22,NERO,True,soglia=105)
    for _ in range(40):x,y=t.r.integers(0,64),24-int(abs(t.r.normal())*2.4);t.px(x,y,(196,178,150))
    for x in(12,51):t.rect(x,27,x+1,32,(120,112,96));t.rect(x+1,27,x+2,32,(66,60,52))
@fig(64,32)
def insegna_b(t):
    t.rect(0,0,64,27,GIALLO);t.rect(0,0,64,1,(232,196,80));t.rect(0,25,64,27,(140,102,18));t.scritta('EGEO',6,5,58,18,BLUS);greca(t,0,64,20,BLUS)
    for x in(12,51):t.rect(x,27,x+1,32,(96,88,72));t.rect(x+1,27,x+2,32,(50,46,40))
@fig(64,64)
def cartelli(t):
    """backs of three boards, bracing seen from behind; at the right the side of the trestle"""
    for y,c in((0,(26,48,104)),(21,(150,112,28)),(42,(134,130,118))):
        c=np.array(c);t.rect(0,y,45,y+18,c);t.assi_v(0,y,45,y+18,c,9,fuga=.72,luce=1.06,var=.05);t.rect(0,y,45,y+1,c*1.3);t.rect(0,y+17,45,y+18,c*.5);t.rect(0,y+8,45,y+10,c*1.28);t.rect(0,y+10,45,y+11,c*.5)
        for x in(5,37):t.rect(x,y+1,x+3,y+18,(134,104,70));t.rect(x+2,y+1,x+3,y+18,(78,58,40));t.rect(x,y+18,x+2,min(64,y+21),(104,80,54))
    t.rect(45,0,63,64,(118,92,64))
    for x in range(45,63):
        for y in range(64):t.a[y,x,:3]*=1+.07*np.sin(x*2.1)+.05*np.sin(y*.31+x)
    for y in range(17,62):
        q=(y-17)/44*4.6+.4;t.a[y,int(round(54-q)):int(round(54+q))]=0
    t.rect(45,0,46,64,(158,128,90));t.rect(62,0,63,64,(66,50,36));t.rect(46,30,62,33,(134,106,74));t.rect(46,33,62,34,(66,50,36))
def torre(t,h=128):
    t.a[:]=0;tubo(t,0,0,0,h);tubo(t,29,0,29,h)
def nodi(t,Y):
    for y in Y:
        for x in(0,28):t.rect(x,y-1,x+4,y+4,(92,92,88));t.rect(x,y-1,x+4,y,(168,168,160))
@fig(32,128)
def torre_a(t):
    torre(t)
    for y in(4,15):tubo(t,18,y,29,y,w=2)
    t.rect(9,27,29,32,(70,66,60));t.rect(9,27,29,28,(150,146,136))
    m=Tela('verticale',93,28,BLU)
    for x in range(93):m.a[:,x,:3]*=1+.07*np.sin(x*.21)+.04*np.sin(x*.57)
    m.rect(0,0,93,2,CARTA);m.rect(0,26,93,28,CARTA);m.scritta('OLIO 151',7,6,86,20,CARTA,ombra=BLUS);m.rect(7,22,86,23,GIALLO)
    t.a[34:127,1:29]=np.rot90(m.a,1);tubo(t,0,32,32,32);nodi(t,(32,));t.rect(0,126,32,128,(92,92,88));t.rect(29,34,30,126,TUBO);t.rect(30,34,32,126,(70,70,68))
@fig(32,128)
def torre_b(t):
    torre(t);t.rect(3,34,29,128,BLUS)
    for y in range(34,128):
        for x in range(3,29):t.a[y,x,:3]*=1.15+.16*np.sin(x*.7+.8*np.sin(y*.09))-.1*(y-34)/94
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
    t.rect(8,2,120,24,CARTA);t.rect(8,2,120,3,(236,234,226));t.rect(8,23,120,24,(140,136,124));greca(t,8,120,4,BLU);t.rect(8,20,120,22,BLU);t.scritta('EGEO RALLY',20,9,108,19,NERO,ombra=None)
    for x in(8,119):t.rect(x,2,x+1,24,(150,146,136))
@fig(16,128)
def palo(t):
    """rubble-stone pier: courses of limestone and ochre blocks between two dark edges"""
    t.rect(0,0,16,128,(58,52,46));y=0;P=[(146,126,95),(128,119,104),(141,110,78),(117,109,95),(156,141,116),(109,87,63)];k=0
    while y<128:
        a=int(t.r.integers(6,10));e=min(y+a,128);x=1 if k%2 else 1;taglio=int(t.r.integers(5,11)) if k%2 else 15
        for x0,x1 in((1,taglio),(taglio+1,15)):
            if x1-x0<2:continue
            c=np.array(P[t.r.integers(6)])*t.r.uniform(.92,1.06);t.rect(x0,y,x1,e-1,c);t.rect(x0,y,x1,y+1,c*1.16);t.rect(x1-1,y+1,x1,e-1,c*.74);t.rect(x0,e-2,x1,e-1,c*.8)
            for _ in range(5):t.px(int(t.r.integers(x0,x1)),int(t.r.integers(y+1,max(y+2,e-1))),c*t.r.choice([.86,1.1]))
        y=e;k+=1
AUTO=(52,104,138);AS=(30,66,94);AL=(98,150,178);VETRO=(30,44,52);RIF=(84,112,124);PLA=(38,38,40);POL=np.array((168,132,102),float)
def polvere(t,y0,y1,forte=.55):
    """road dust: thicker towards the ground"""
    m=t.a[...,3]>0;z=rumore(t.h,t.w,77,.9)
    for y in range(y0,min(y1,t.h)):
        k=np.clip(forte*((y-y0)/(y1-y0))+.05*z[y],0,.7)[:,None]*m[y][:,None];t.a[y,:,:3]=t.a[y,:,:3]*(1-k)+POL*k
@fig(64,64)
def auto_a(t):
    """a small car from behind"""
    t.poly([(10,0),(53,0),(62,22),(63,36),(63,63),(0,63),(0,36),(2,22)],AUTO);t.rect(12,0,52,2,AL);t.poly([(12,3),(51,3),(58,22),(5,22)],(20,26,30));t.poly([(13,4),(50,4),(56,21),(7,21)],VETRO);t.poly([(20,4),(30,4),(20,21),(10,21)],RIF);t.poly([(35,4),(38,4),(29,21),(26,21)],RIF)
    t.line(24,27,30,21,NERO,2);t.line(30,20,48,18,NERO,1);t.rect(3,24,61,25,AL);t.rect(1,33,63,34,AS)
    for x0,x1 in((0,15),(49,64)):t.rect(x0,34,x1,45,(120,22,18));t.rect(x0,34,x1,38,(190,40,28));t.rect(x0,38,x1,40,(206,134,48));t.rect(x0,34,x1,35,(222,96,72))
    t.rect(19,31,45,40,(20,22,24));t.rect(20,32,44,39,CARTA);t.scritta('151',25,33,42,39,NERO,soglia=100);t.rect(20,32,23,39,BLU)
    t.rect(0,45,64,52,PLA);t.rect(0,45,64,46,(110,108,102));t.rect(0,51,64,52,(16,16,18));t.rect(0,52,64,64,AS);t.rect(0,58,64,59,(20,44,64));polvere(t,34,64,.42)
@fig(64,64)
def auto_b(t):
    """the same car from the front: windscreen, bonnet, lamps, bumper"""
    t.rect(0,0,64,64,AUTO);t.rect(0,0,64,2,AL);t.rect(2,2,62,17,(20,26,30));t.rect(3,3,61,16,VETRO);t.poly([(14,3),(27,3),(18,16),(5,16)],RIF);t.poly([(33,3),(37,3),(28,16),(24,16)],RIF);t.line(8,16,30,14,NERO,1);t.line(34,16,56,14,NERO,1)
    for y in range(18,41):
        for x in range(64):t.px(x,y,np.array(AUTO)*(1.32-.018*(y-18)-.10*abs(x-31.5)/32+.05*np.sin(x*.2)))
    for x in(12,51):t.line(x,18,x+(3 if x<32 else -3),40,AS,1)
    t.rect(0,18,64,19,AS);t.rect(0,40,64,41,AS);t.rect(16,43,48,49,(26,28,32));[t.rect(17,y,47,y+1,(92,96,98)) for y in(44,46)]
    for x0,x1 in((0,13),(51,64)):t.rect(x0,41,x1,49,(60,66,70));t.rect(x0,42,x1,48,(206,202,184));t.rect(x0+2,43,x1-6,46,(236,234,224))
    t.rect(0,42,3,48,(204,124,40));t.rect(61,42,64,48,(204,124,40));t.rect(0,50,64,64,PLA);t.rect(0,50,64,51,(112,110,104));t.rect(19,53,45,60,(20,22,24));t.rect(20,54,44,59,CARTA);t.scritta('151',25,54,42,59,NERO,soglia=100);t.rect(20,54,23,59,BLU);t.rect(4,55,14,59,(70,70,70));t.rect(50,55,60,59,(70,70,70));polvere(t,40,66,.36)
@fig(16,16)
def gomma(t):
    for x in(0,13):
        t.rect(x,0,x+3,16,(48,46,44));t.rect(x+1,0,x+2,16,(70,66,60));[t.rect(x,y,x+3,y+1,(26,25,25)) for y in range(1,16,3)]
@fig(64,64)
def auto_c(t):
    """the same car from the side, nose to the left"""
    t.poly([(0,33),(3,27),(17,21),(27,2),(31,0),(52,0),(57,4),(60,22),(63,25),(63,49),(59,54),(3,54),(0,50)],AS);t.poly([(1,33),(4,28),(18,22),(28,3),(31,1),(52,1),(56,5),(59,22),(62,26),(62,46),(1,46)],AUTO)
    t.poly([(20,21),(30,4),(39,4),(39,21)],VETRO);t.poly([(42,4),(52,4),(55,8),(58,21),(42,21)],VETRO);t.line(27,18,34,6,RIF,2);t.line(46,19,51,7,RIF,2);t.rect(40,3,42,46,AS);t.rect(40,3,41,22,AL)
    t.line(18,23,61,23,AL,1);t.line(4,28,17,23,AL,1);t.rect(1,36,62,37,AS);t.rect(1,37,62,38,(74,126,158));t.rect(37,26,40,28,NERO);t.rect(57,26,60,28,NERO);t.rect(18,18,22,23,NERO);t.rect(0,31,4,36,(214,208,188));t.rect(61,28,63,36,(176,36,28));t.rect(0,42,63,45,PLA);t.rect(0,42,63,43,(100,98,94));polvere(t,30,56,.45)
    for x in(4,50):
        t.ell(x-1,34,x+13,60,(14,16,18));t.ell(x,37,x+12,64,(40,38,37));t.ell(x+2.5,42,x+9.5,59,(142,140,132));t.ell(x+3.5,44.5,x+8.5,56.5,(84,82,78));t.ell(x+5,48,x+7,53,(176,172,162))
# ---------------------------------------------------------------- not on the disc: to be planted, if wanted
@fig(128,32)
def bandierine(t):
    for x in range(128):t.px(x,int(round(3+5*np.sin((x+.5)/128*np.pi))),(70,64,56))
    for i in range(8):
        x0=2+16*i;c=(BLU,CARTA)[i%2]
        for x in range(12):
            y0=int(round(3+5*np.sin((x0+x+.5)/128*np.pi)));n=int(round(17*(1-abs(x-5.5)/6)))+2
            for j in range(n):t.px(x0+x,y0+1+j,np.array(c)*(1.06-.022*j-(.16 if x>6 else 0)))
@fig(64,32)
def muretto(t):
    """dry-stone wall: flat limestones laid without mortar, ragged top, dry grass at the foot; tiles left-right"""
    r=t.r;i,g,dx,dy=blocchi(48,64,r,58,0,1.7);n=i.max()+1;v=r.uniform(.78,1.12,n)[i]-dy*.05-dx*.012+.05*rumore(48,64,5,.6);T=np.array([(158,152,138),(146,134,114),(136,138,132)],float)[r.integers(0,3,n)][i]
    a=T*np.clip(v,.5,1.3)[...,None];a[(np.roll(i,-1,0)!=i)|(g<.35)]=(56,50,42);a[np.roll(i,1,0)!=i]*=1.1;t.a[:,:,:3]=a[8:40];t.a[...,3]=255
    su=np.rint(4+1.6*rumore(1,64,6,1,2.2)[0]).clip(1,8).astype(int)
    for x in range(64):t.a[:su[x],x]=0;t.a[su[x],x,:3]=np.minimum(t.a[su[x],x,:3]*1.35+20,196)
    for _ in range(46):
        x=int(r.integers(0,64));m=int(r.integers(2,7));c=np.array([(168,148,96),(118,112,66),(146,128,80)][r.integers(3)])
        for j in range(m):t.a[31-j,(x+(j//3)*(1 if x%2 else -1))%64]=(*(c*(.7+.09*j)),255)
def calce(t,x0,y0,x1,y1,k=1.):
    """limewash: warm white under 200, uneven, dusty foot"""
    z=rumore(t.h,t.w,91,2.6)+.6*rumore(t.h,t.w,92,.7)
    for y in range(y0,y1):
        for x in range(x0,x1):t.px(x,y,np.array((206,202,190))*k*(1+.022*z[y,x])*(1-.18*np.clip((y-(y1-7))/7,0,1)))
@fig(64,64)
def casa_bianca(t):
    """village house: white walls, flat roof with a low parapet, blue door and shutters, a pergola"""
    calce(t,2,14,44,64);calce(t,44,26,63,64,.84);t.rect(2,13,44,15,(224,220,208));t.rect(2,15,44,16,(150,146,136));t.rect(44,25,63,27,(204,200,188));t.rect(44,27,63,28,(126,122,114));t.rect(43,16,44,64,(170,166,156))
    for x,y in((8,22),(28,22),(50,34)):
        t.rect(x-1,y-1,x+10 if x<50 else x+8,y+13 if x<50 else y+11,(150,146,136));w=9 if x<50 else 7;h=12 if x<50 else 10;t.rect(x,y,x+w,y+h,(28,32,38));t.rect(x,y,x+3,y+h,BLU);t.rect(x+w-3,y,x+w,y+h,BLU)
        for j in range(y+1,y+h,2):t.rect(x,j,x+3,j+1,BLUS);t.rect(x+w-3,j,x+w,j+1,BLUS)
        t.rect(x-1,y+h,x+w+1,y+h+1,(226,222,210))
    t.rect(17,42,29,64,(150,146,136));t.rect(18,43,28,64,BLU);t.rect(22,43,23,64,BLUS);t.rect(18,43,28,44,BLUS);t.px(26,54,GIALLO)
    for x in(33,41):t.rect(x,58,x+5,64,(166,92,62));t.rect(x,58,x+5,59,(196,120,84));t.ell(x-1,52,x+6,59,(70,86,44));t.px(x+1,54,(178,60,70));t.px(x+4,53,(178,60,70))
    t.rect(8,5,13,13,(190,186,174));t.rect(12,5,13,13,(140,136,126));t.rect(7,4,14,5,(214,210,198))
@fig(64,64)
def cappella(t):
    """country chapel: white, blue dome, a small bell arch, a cross"""
    calce(t,8,34,56,64);t.rect(8,33,56,35,(224,220,208));t.rect(8,35,56,36,(146,142,132));calce(t,19,24,45,34,.94);t.rect(18,23,46,24,(222,218,206))
    for y in range(6,24):
        for x in range(18,46):
            dx,dy=(x+.5-32)/13.5,(23.5-y)/17
            if dx*dx+dy*dy<1:t.px(x,y,np.array((52,96,164))*np.clip(1.02-.42*dx+.18*(dy-.5)+.08*np.sin(dx*9),.45,1.4))
    t.rect(31,0,33,7,(210,206,194));t.rect(29,2,35,3,(210,206,194))
    for x in(23,31,39):t.rect(x,27,x+3,33,(40,46,54))
    t.rect(26,46,38,64,(150,146,136));t.ell(26,41,38,53,(150,146,136));t.rect(27,47,37,64,BLU);t.ell(27,42,37,52,BLU);t.rect(32,43,33,64,BLUS)
    for x in(13,46):t.rect(x,43,x+5,52,(40,46,54));t.rect(x+2,43,x+3,52,BLU);t.rect(x-1,52,x+6,53,(222,218,206))
    t.rect(52,36,56,64,(168,164,154))
def fai(n):
    w,h,f=F[n];t=Tela(n,w,h);f(t);return t.a
