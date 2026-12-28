import gzip, json, struct, numpy as np, sys
def load(path, lod):
    raw=gzip.open(path).read(); nj=struct.unpack('<I',raw[4:8])[0]; h=json.loads(raw[8:8+nj])[0]; B=np.frombuffer(raw[8+nj:],np.uint8)
    g=h['G'][lod]; nv,ni,w,u,off=g; p=off; F=np.zeros((nv,12))
    def planes(col,sc):
        nonlocal p
        a=np.cumsum(B[p:p+nv].astype(np.int64)+(B[p+nv:p+2*nv].astype(np.int64)<<8))&65535; F[:,col]=a.astype(np.uint16).astype(np.int16)*sc; p+=2*nv
    for j in range(3): planes(j,h['s']/32000)
    for j in range(3,9):
        a=(np.cumsum(B[p:p+nv].astype(np.int64))&255).astype(np.uint8); F[:,j]=a.astype(np.int8)/127 if j<6 else a/159.4; p+=nv
    F[:,9]=B[p:p+nv]; p+=nv; planes(10,u); planes(11,u)
    c=np.zeros(ni,np.int64)
    for j in range(w): c|=B[p+j*ni:p+(j+1)*ni].astype(np.int64)<<(8*j)
    k=0; I=np.zeros(ni,np.int64)
    for t in range(ni):
        if c[t]: I[t]=k-c[t]
        else: I[t]=k; k+=1
    return h,F,I,nv,ni,w,k
