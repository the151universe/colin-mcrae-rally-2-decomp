"""disegna.py [name...]: every picture of pista/8r, painted again by our own code -> pista/8r/<name>.png"""
from comune import *
import importlib.util
import suoli
M=[]
for _n in('cose','piante'):                                                                           # the plants have their own painter: pista/8r/piante.py
    if os.path.exists(os.path.join(QUI,_n+'.py')):
        _s=importlib.util.spec_from_file_location('uk_'+_n,os.path.join(QUI,_n+'.py'));_m=importlib.util.module_from_spec(_s);_s.loader.exec_module(_m);M.append(_m)
def come_oggi(a,dove,quanto=.8,tinta=.6,minimo=.55):
    """the middle light of the dots goes back to that of today's picture (at most to minimo), and tinta of its hue"""
    p=Q+dove.split()[0].replace(':','_')+'.png';a=a.copy()
    if os.path.exists(p):b=np.array(Image.open(p).convert('RGBA')).astype(float);B=b[b[...,3]>127][:,:3].mean(0)
    elif tinta:B=np.array((78,72,18.))                                                                # a new plant: the green of the disc's bushes and tufts
    else:return a
    A=a[a[...,3]>127][:,:3].mean(0);l=A@LUMA;k=(B/(B@LUMA))/(A/l);a[...,:3]*=np.clip(k,.3,1.6)**(tinta if os.path.exists(p) else tinta*1.1);A=a[a[...,3]>127][:,:3].mean(0)
    if os.path.exists(p):a[...,:3]*=np.clip(B@LUMA*1.0/(A@LUMA),minimo,1.5)**quanto
    return a
def voci():
    for l in open(os.path.join(QUI,'voci.tsv')):
        if l.strip() and l[0]!='#':
            f=l.rstrip('\n').split('\t');yield f[0],int(f[1]),int(f[2]),f[3]=='1',f[4],f[5]
def fai(n,w,h,dove):
    """a painter's module has F = {name: (w,h,function)}; if it likes also SCURE (light, hue, least), SECCHE (keep their own colour), NUOVE (their light in the game)"""
    if dove.startswith('0:') and not any(n in m.F for m in M):return suoli.cella(suoli.REF(dove.split()[0].replace(':','_')),n,w,h)
    for m in M:
        if n in m.F:
            t=Tela(n,*m.F[n][:2]);m.F[n][2](t)
            if (t.w,t.h)==(2*w,2*h):g,t=t,Tela(n,w,h);metti(t,g)
            a=t.a if n in getattr(m,'SECCHE',()) else come_oggi(t.a,dove,*getattr(m,'SCURE',{}).get(n,()));a[...,:3]*=getattr(m,'NUOVE',{}).get(n,1);return a
if __name__=='__main__':
    for n,w,h,buchi,dove,cosa in voci():
        if sys.argv[1:] and n not in sys.argv[1:] or cosa[:4] in('KEEP','peop'):continue
        a=fai(n,w,h,dove)
        if a is None:print('nobody paints',n);continue
        a=rgba(a);assert a.shape==(h,w,4),(n,a.shape,(w,h));assert buchi or (a[...,3]==255).all(),n+' has holes';Image.fromarray(a).save(os.path.join(QUI,n+'.png'));print(n)
