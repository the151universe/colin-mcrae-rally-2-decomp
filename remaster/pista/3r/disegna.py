"""disegna.py [name...]: every picture of pista/3r, painted again by our own code -> pista/3r/<name>.png"""
from comune import *
import suoli,cose,piante
def voci():
    for l in open(os.path.join(QUI,'voci.tsv')):
        l=l[3:] if l.startswith('#+ ') else l
        if l.strip() and l[0]!='#':
            f=l.rstrip('\n').split('\t');yield f[0],int(f[1]),int(f[2]),f[3]=='1',f[4],f[5]
if __name__=='__main__':
    for n,w,h,buchi,dove,cosa in voci():
        if sys.argv[1:] and n not in sys.argv[1:] or cosa.startswith('people'):continue
        if dove.startswith('0:'):a=suoli.cella(n,w,h)
        elif n in cose.F:a=cose.fai(n)
        elif n in piante.F:a=piante.fai(n)
        else:print('nobody paints',n);continue
        a=rgba(a);assert a.shape==(h,w,4),(n,a.shape);Image.fromarray(a).save(os.path.join(QUI,n+'.png'));print(n)
