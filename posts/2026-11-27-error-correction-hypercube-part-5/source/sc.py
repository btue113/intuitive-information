import itertools, random
M=4; N=16; P=2
def w(x): return bin(x).count("1")
def name(x,m=M): return format(x,f"0{m}b")
def ms(a,b):
    m=min(abs(a),abs(b)); return -m if (a<0)!=(b<0) else m
def sc(t, m, p, trace, path=""):
    """t: tallies of a 2^m block; parity leaf iff weight(path-leaf) <= p. returns bits (1=one)."""
    n=len(t)
    if n==1:
        bit = 0 if p>=0 else (1 if t[0]<0 else 0)   # p>=0: leaf is parity
        trace.append((path, t[0], bit, p>=0)); return [bit]
    h=n//2; a,b=t[:h],t[h:]
    f=[ms(x,y) for x,y in zip(a,b)]
    u=sc(f,m-1,p,trace,path+"0")
    g=[(y-x) if ui else (y+x) for x,y,ui in zip(a,b,u)]
    c=sc(g,m-1,p-1,trace,path+"1")
    return [ci^ui for ci,ui in zip(c,u)]+c
# codewords of full RM(1,4)
CW=[tuple((w(a&x)&1)^b for x in range(N)) for a in range(N) for b in (0,1)]
def cost(t,c): return sum(abs(t[x]) for x in range(N) if (t[x]<0)!=bool(c[x]))
def hamming(c,h): return sum(c[x]!=h[x] for x in range(1,N))
if __name__=="__main__":
    random.seed(5)
  best=[]
  for trial in range(200000):
      flips=random.sample(range(1,N),4)
      t=[0.0]+[round(random.uniform(0.8,2.4),1) for _ in range(15)]
      for f in flips: t[f]=-round(random.uniform(0.1,0.6),1)
      h=[1 if v<0 else 0 for v in t]
      dmin=min(hamming(c,h) for c in CW if c[0]==0 or True)
      # hard nearest must not be all zeros (strictly)
      hz=hamming([0]*N,h)
      if not any(hamming(c,h)<hz for c in CW): continue
      tr=[]; out=sc(t,M,P,tr)
      if any(out): continue
      best.append((flips,t)); 
      if len(best)>40: break
  for fl,t in best[:40]:
      print(sorted(name(f) for f in fl), t)
