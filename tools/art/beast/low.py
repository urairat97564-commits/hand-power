import numpy as np
def M(q):
    w,x,y,z=np.moveaxis(q,-1,0); return np.stack([np.stack([1-2*(y*y+z*z),2*(x*y-z*w),2*(x*z+y*w)],-1),np.stack([2*(x*y+z*w),1-2*(x*x+z*z),2*(y*z-x*w)],-1),np.stack([2*(x*z-y*w),2*(y*z+x*w),1-2*(x*x+y*y)],-1)],-2)
for k in ['dog','hound','cat','deer','sheep','rabbit']:
    Z=np.load(f'o/{k}.npz',allow_pickle=True); C=np.load(f'o/{k}_clips.npz'); nm=[str(x) for x in Z['names']]; h=Z['head']; par=Z['par']; v=Z['v0'][:,:3]; g=Z['g0'].astype(int); w=Z['w0']; s=[]
    dom=g[np.arange(len(g)),w.argmax(1)]
    for c in [f for f in C.files if not f.endswith(('_r','_m'))]:
        q=C[c][::4]; q=q/np.linalg.norm(q,axis=2,keepdims=True); R=M(q); r=C[c+'_r'][::4]; T=len(q); G=np.zeros((T,len(nm),3,3)); p=np.zeros((T,len(nm),3))
        for j in range(len(nm)):
            if par[j]<0: G[:,j]=R[:,j]; p[:,j]=h[j]+r
            else: G[:,j]=G[:,par[j]]@R[:,j]; p[:,j]=p[:,par[j]]+np.einsum('tij,j->ti',G[:,par[j]],h[j]-h[par[j]])
        X=np.zeros((T,len(v),3))
        for a in range(4): X+=w[None,:,a,None]*(np.einsum('tvij,vj->tvi',G[:,g[:,a]],v-h[g[:,a]])+p[:,g[:,a]])
        lo=lambda b:X[:,dom==nm.index(b),2].min(1); s.append(f"{c}: F{lo('paL').min()*1000:.0f}..{lo('paL').max()*1000:.0f} H{lo('hkL').min()*1000:.0f}..{lo('hkL').max()*1000:.0f} all{X[...,2].min()*1000:.0f}")
    print(k,' | '.join(s))
