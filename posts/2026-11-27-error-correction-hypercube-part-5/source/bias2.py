import numpy as np, sys
m,p=7,3; n=1<<m
def fwht(x):
    x=x.copy(); h=1; L=x.shape[1]
    while h<L:
        x=x.reshape(x.shape[0],-1,2,h); a=x[:,:,0,:].copy(); b=x[:,:,1,:].copy()
        x[:,:,0,:]=a+b; x[:,:,1,:]=a-b; x=x.reshape(-1,L); h*=2
    return x
PIECES=[]  # (start, size, kind, decided_wrong_mask)
def sc(t, d, pp, genie, off=0):
    B,L=t.shape
    r=d-pp-1
    if r<0: return np.zeros((B,L),bool)
    if r==0:   # repetition
        bit=(t.sum(1)<0); out=np.repeat(bit[:,None],L,1)
    elif r>=d: # free
        out=t<0
    elif r==1 and d>=2:  # first order: ML via FWHT. bit(x) = a.x ^ s
        S=fwht(t); j=np.abs(S).argmax(1); s=S[np.arange(B),j]<0
        xs=np.arange(L); par=np.array([[bin(a&x).count("1")&1 for x in xs] for a in range(L)],bool)
        out=par[j]^s[:,None]
    else:
        h=L//2; a,b=t[:,:h],t[:,h:]
        f=np.sign(a)*np.sign(b)*np.minimum(abs(a),abs(b))
        u=sc(f,d-1,pp,genie,off)
        g=np.where(u,b-a,b+a)
        c=sc(g,d-1,pp-1,genie,off+h)
        return np.concatenate([c^u,c],axis=1)
    PIECES.append((off,L,r,out.any(1)))
    return np.zeros_like(out) if genie else out
k=sum(1 for x in range(n) if bin(x).count("1")>p); R=k/(n-1)
db=float(sys.argv[1]); sig=np.sqrt(1/(2*R*10**(db/10)))
B=200000; rng=np.random.default_rng(2)
t=2*(1+sig*rng.standard_normal((B,n)))/sig**2; t[:,0]=0
out=sc(t,m,p,False); act=PIECES; PIECES=[]
sc(t,m,p,True); gen=PIECES
fail=out.any(1); print("db",db,"WER",fail.mean())
first=np.full(B,-1)
for i,(o,L,r,w) in enumerate(act): first=np.where((first<0)&w,i,first)
print("pieces in order: start corner, size, r, own-evidence err, actual err")
for (o,L,r,w),(_,_,_,g) in zip(act,gen): print(format(o,'07b'),L,r,"%.4f %.4f"%(g.mean(),w.mean()))
ff=first[fail]
for q in range(4): print("first wrong piece <=",q,(ff<=q).mean())
# data corners: actual vs own bits wrong by position (bits of the decoded word)
