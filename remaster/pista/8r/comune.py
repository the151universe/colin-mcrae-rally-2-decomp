"""comune.py: what the painters of the United Kingdom share: the brushes of pista/2r/tela.py and the work folder Q (today's pictures cut by estrai.py, only measured)"""
import sys,os;sys.dont_write_bytecode=True
QUI=os.path.dirname(os.path.abspath(__file__));sys.path.insert(1,os.path.join(QUI,'../2r'))
from tela import *
Q=__import__('os').path.join(__import__('os').path.dirname(__import__('os').path.abspath(__file__)),'../../build/ritagli/8/')
def rgba(a):
    o=np.clip(np.rint(a),0,255).astype(np.uint8);o[...,3]=np.where(a[...,3]>127,255,0);o[o[...,3]==0]=0;return o
def metti(t,g):
    """the big drawing in t, at the size t asks"""
    if t.w==g.w:t.a[:]=g.a;return
    q=g.w//t.w;z=g.a.reshape(t.h,q,t.w,q,4);p=z[...,3:]/255;n=p.sum((1,3));t.a[...,:3]=(z[...,:3]*p).sum((1,3))/np.maximum(n,1e-6);t.a[...,3]=np.where(n[...,0]>=q*q*.42,255,0)
    m=t.a[...,3]>0;b=t.a[...,:3]*m[...,None];w=morbido(m.astype(float),.9);f=np.dstack([morbido(b[...,i],.9) for i in range(3)])/np.maximum(w,.05)[...,None];t.a[...,:3]=np.where(m[...,None],np.clip(t.a[...,:3]+.35*(t.a[...,:3]-f),4,255),0)
