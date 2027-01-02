"""comune.py: what the painters of Greece share: the brushes of Sweden (pista/2r/tela.py) and the work folder Q (today's pictures cut by estrai.py, only measured)"""
import sys,os;sys.dont_write_bytecode=True
QUI=os.path.dirname(os.path.abspath(__file__));sys.path.insert(1,os.path.join(QUI,'../2r'))
from tela import *
Q=__import__('os').path.join(__import__('os').path.dirname(__import__('os').path.abspath(__file__)),'../../build/ritagli/3/')
def rgba(a):
    o=np.clip(np.rint(a),0,255).astype(np.uint8);o[...,3]=np.where(a[...,3]>127,255,0);o[o[...,3]==0]=0;return o
