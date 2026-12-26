# ภาพต้นไม้ไกล: ow/imp_c.raw + imp_n.raw → art/tree.webp treen.webp (+ _s)
import numpy as np, sys, os
from PIL import Image
OUT='/home/user/hand-power/art/'
c=np.fromfile('ow/imp_c.raw',np.uint8).reshape(2048,4096,4)[::-1].astype(np.float32)/255; n=np.fromfile('ow/imp_n.raw',np.uint8).reshape(2048,4096,4)[::-1].astype(np.float32)/255
def down(x): return (x[::2,::2]+x[1::2,::2]+x[::2,1::2]+x[1::2,1::2])/4
def bleed(r,a,it=9):
    P=r*a; W=a.copy(); L=[(P,W)]
    while min(L[-1][0].shape[:2])>4 and len(L)<it: p,w=L[-1]; L.append((down(p),down(w)))
    f=L[-1][0]/np.maximum(L[-1][1],1e-6)
    for p,w in L[-2::-1]:
        u=f.repeat(2,0).repeat(2,1); k=np.clip(w*4,0,1); f=np.where(w>1e-4,p/np.maximum(w,1e-6),0)*k+u*(1-k)
    return np.where(a>0.02,r,f)
def save(nm,x,a=None,q=86):
    if a is not None: x=np.concatenate([x,a],-1)
    im=Image.fromarray((np.clip(x,0,1)*255+.5).astype(np.uint8)); im.save(OUT+nm,'WEBP',quality=q,alpha_quality=92,method=6,exact=True); print(nm,im.size,os.path.getsize(OUT+nm))
a=c[...,3:]; C=down(c[...,:3]*a)/np.maximum(down(a),1e-5); N=down(n[...,:3]*a)/np.maximum(down(a),1e-5); A=down(a)
C2=down(C*A)/np.maximum(down(A),1e-5); N2=down(N*A)/np.maximum(down(A),1e-5); A2=down(A)
save('tree.webp',bleed(C,A),A); save('treen.webp',bleed(N,A),None,84); save('tree_s.webp',bleed(C2,A2),A2,84); save('treen_s.webp',bleed(N2,A2),None,82)
v=np.concatenate([C*A+(1-A)*np.array([.47,.63,.78]),N*A],0); Image.fromarray((v[::2,::2]*255).astype(np.uint8)).save('ow/o/imp.png')
