"""the snow underfoot, second try: no drawn lines. Today's own light and dark, twice as big, smooth,
and on it real snow: fine grain, small lumps lit from the upper left; ruts are broad and soft. Neutral greys, a breath of blue in the darks."""
import numpy as np
from PIL import Image
import os, sys
D=os.path.dirname(os.path.abspath(__file__))+'/'; R=D+'../../build/ritagli/2/raw_'
def soft(a,s):                                                     # gaussian that wraps
    f=np.fft.fft2(a,axes=(0,1)); h,w=a.shape[:2]; y,x=np.fft.fftfreq(h)[:,None],np.fft.fftfreq(w)[None]
    return np.real(np.fft.ifft2(f*np.exp(-2*(np.pi*s)**2*(x*x+y*y)),axes=(0,1)))
def lumps(n,seed,s,amount):
    """bumps of one size, seen with the light from the upper left"""
    z=soft(np.random.default_rng(seed).normal(size=(n,n)),s); z/=z.std(); d=z-np.roll(np.roll(z,1,0),1,1); return d/d.std()*amount
W={'neve_strada':(1.7,2.0),'strada_b':(1.5,1.2),'strada_c':(1.7,1.2),'strada_curva':(1.8,1.2),'strada_d':(1.1,1.2),'strada_e':(1.1,1.2),'strada_f':(1.1,1.2),'strada_g':(1.3,1.2),'strada_h':(1.1,1.2),
   'neve_bordo_a':(1.5,1.1),'neve_bordo_b':(1.5,1.1),'neve':(1.0,2.0),'neve_sporca':(1.4,.8)}
for k,(n,(gain,s)) in enumerate(W.items()):
    size=128 if n in ('neve_strada','neve_bordo_a','neve_bordo_b','neve') else 64; t=np.array(Image.open(R+n+'.png').convert('RGB').resize((64,64),0)).astype(float).mean(2)
    big=np.array(Image.fromarray(np.tile(t,(3,3))).resize((size*3,size*3),3))[size:2*size,size:2*size]; m=t.mean()
    g=soft(big,s); g=m+(g-m)*gain
    bank=n.startswith('neve_bordo')
    grain=lumps(size,151,.55,2.6)+lumps(size,152,1.3,3.0)          # the same snow everywhere: no seams between pieces
    broad=soft(np.random.default_rng(153).normal(size=(size,size)),size/14); grain+=broad/broad.std()*1.6
    if bank:                                                       # broken snow only where today's bank is: its right part
        x=np.linspace(0,1,size)[None]; where=np.clip((x-.45)/.2,0,1)*np.clip((1-x)/.06,0,1); grain=grain+lumps(size,160+k,2.0,9.0)*where
    q=(g+grain).clip(90,240); q+=m-q.mean()
    blue=np.clip((m-q)/40,0,1)*7
    Image.fromarray(np.dstack([q-blue*.5,q,q+blue,np.full_like(q,255)]).clip(0,255).astype(np.uint8),'RGBA').save(D+n+'.png')
