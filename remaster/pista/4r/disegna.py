"""disegna.py [name...]: every picture of pista/4r, painted again by our own code -> pista/4r/<name>.png"""
from comune import *
import suoli,cose,piante
def come_oggi(a,dove,quanto=.8,tinta=.6,minimo=.55):
    """the middle light of the dots goes back to that of today's picture (at most to minimo), and tinta of its hue: the disc's greens are full, ours came out grey"""
    p=Q+dove.split()[0].replace(':','_')+'.png';a=a.copy()
    if os.path.exists(p):b=np.array(Image.open(p).convert('RGBA')).astype(float);B=b[b[...,3]>127][:,:3].mean(0)
    elif tinta:B=np.array((58,72,17.))                                                # a new plant: the green of the disc's bushes, its own light
    else:return a
    A=a[a[...,3]>127][:,:3].mean(0);l=A@LUMA;k=(B/(B@LUMA))/(A/l);a[...,:3]*=np.clip(k,.3,1.6)**(tinta if os.path.exists(p) else tinta*1.1);A=a[a[...,3]>127][:,:3].mean(0)
    if os.path.exists(p):a[...,:3]*=np.clip(B@LUMA*1.08/(A@LUMA),minimo,1.5)**quanto
    return a
SCURE={'rete':(.9,.3,.45),'rete_fine':(.9,.3,.45),'steccato':(.8,.3,.45),'autobus_b':(.6,0,.45)}     # things that shone far away: how much of the light, of the hue, at least
NUOVE={'siepe':.8,'cespi':.74,'ciuffo_a':.72,'ciuffo_b':.74,'sassi':.85}                                  # the new plants stood out pale against the wood: their light in the game
SECCHE={'ciuffo_a','sassi'}                                                                          # straw and stones keep their colour
def voci():
    for l in open(os.path.join(QUI,'voci.tsv')):
        if l.strip() and l[0]!='#':
            f=l.rstrip('\n').split('\t');yield f[0],int(f[1]),int(f[2]),f[3]=='1',f[4],f[5]
def fai(n,w,h,dove):
    if dove.startswith('0:'):return suoli.cella(np.array(Image.open(Q+dove.split()[0].replace(':','_')+'.png').convert('RGB')).astype(float),n,w,h)
    for m in(cose,piante):
        if n in m.F:
            t=Tela(n,*m.F[n][:2]);m.F[n][2](t)
            if (t.w,t.h)==(2*w,2*h):g,t=t,Tela(n,w,h);piante.metti(t,g)      # a wood asked at half size
            return come_oggi(t.a,dove,*SCURE[n]) if n in SCURE else come_oggi(t.a,dove) if m is piante and n not in SECCHE else t.a
if __name__=='__main__':
    for n,w,h,buchi,dove,cosa in voci():
        if sys.argv[1:] and n not in sys.argv[1:] or cosa.startswith('people'):continue
        a=fai(n,w,h,dove)
        if a is None:print('nobody paints',n);continue
        if n in NUOVE:a[...,:3]*=NUOVE[n]
        a=rgba(a);assert a.shape==(h,w,4),(n,a.shape,(w,h));assert buchi or (a[...,3]==255).all(),n+' has holes';Image.fromarray(a).save(os.path.join(QUI,n+'.png'));print(n)
