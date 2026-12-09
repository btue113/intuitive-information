"""Checks the grid, the lines and the ring on the 2s-cube for s = 2 to 6. Run: python3 source/general.py

A corner is (x, y): x is the first s address bits, y the last s, both read as elements of GF(2^s).
The lines are the columns x = c, the rows y = c and the diagonals y = m x + c that miss 0...0.
One move around the ring sends (x, y) to (x ^ y, w x) for a fixed w.
The second part checks two claims about the 6-cube: the line encoder and the rook sets.
"""
import sys, time, random
PRIM={2:0b111,3:0b1011,4:0b10011,5:0b100101,6:0b1000011}
def run(s):
    t0=time.time(); q=1<<s; n=q*q-1
    exp=[1]
    for _ in range(q-2):
        v=exp[-1]<<1
        if v>>s: v^=PRIM[s]
        exp.append(v)
    log={v:i for i,v in enumerate(exp)}
    mul=lambda a,b: 0 if a==0 or b==0 else exp[(log[a]+log[b])%(q-1)]
    addr=lambda x,y:(x<<s)|y
    lines=[]; fam={}
    for c in range(1,q):
        lines.append(frozenset(addr(c,y) for y in range(q)))
        lines.append(frozenset(addr(x,c) for x in range(q)))
        for m in range(1,q):
            lines.append(frozenset(addr(x,mul(m,x)^c) for x in range(q)))
    L=set(lines); assert len(L)==n
    dirs={frozenset(addr(0,y) for y in range(1,q)),frozenset(addr(x,0) for x in range(1,q))}|{frozenset(addr(x,mul(m,x)) for x in range(1,q)) for m in range(1,q)}
    # geometry: steps split, q lines per corner, two lines share <= 1 corner
    assert sorted(a for d in dirs for a in d)==list(range(1,q*q))
    assert all(a^b in d for d in dirs for a in d for b in d if a!=b)   # each direction is closed under XOR
    cnt=[0]*(q*q)
    pairs=set(); npairs=0
    for l in lines:
        ll=sorted(l)
        for a in ll: cnt[a]+=1
        for i in range(q):
            for j in range(i+1,q):
                pairs.add(ll[i]*q*q+ll[j]); npairs+=1
    assert all(c==q for c in cnt[1:]) and len(pairs)==npairs
    # the move (x, y) -> (x ^ y, w * x): which w give a ring of all n corners?
    good=[]
    for w in range(1,q):
        mv=lambda a:addr((a>>s)^(a&(q-1)), mul(w,a>>s))
        ring=[1]
        while True:
            nx=mv(ring[-1])
            if nx==1 or len(ring)>n: break
            ring.append(nx)
        if len(ring)==n: good.append((w,ring))
    res=dict(s=s,n=n,good_w=[w for w,_ in good])
    if good:
        w,ring=good[0]; pos={a:i for i,a in enumerate(ring)}
        mv=lambda a:addr((a>>s)^(a&(q-1)), mul(w,a>>s))
        assert all(mv(a)^mv(b)==mv(a^b) for a in random.sample(range(q*q),min(q*q,64)) for b in random.sample(range(q*q),min(q*q,64)))
        # every (q+1)-th bead is a direction
        assert {frozenset(ring[r+(q+1)*j] for j in range(q-1)) for r in range(q+1)}==dirs
        # every line is one pattern rotated
        l0=next(l for l in lines if ring[0] in l); P=sorted(pos[a] for a in l0)
        assert {frozenset(ring[(p+l)%n] for p in P) for l in range(n)}==L
        gaps=sorted((a-b)%n for a in P for b in P if a!=b)
        assert len(set(gaps))==len(gaps) and set(range(1,n))-set(gaps)=={(q+1)*j for j in range(1,q-1)}
        # the move satisfies a binary polynomial of degree 2s: ring[2s] as XOR of ring[0..2s-1]
        res.update(w=w,pattern=P if s<=3 else P[:6]+['...'])
        # dimension of the code
        rows=[sum(1<<pos[a] for a in l) for l in lines]; rank=0
        piv={}
        for r in rows:
            while r:
                h=r.bit_length()-1
                if h in piv: r^=piv[h]
                else: piv[h]=r; rank+=1; break
        res.update(k=n-rank,k_formula=4**s-3**s,parity=rank,edge=2*(q-1),block_parity=rank-2*(q-1),triples_rule=q-2)
        # the q+1 sets through 0000 have the parity of the whole word: true for every word in the row space's dual -> check on parity checks:
        # sum of the q-1 lines of one direction = all corners minus that direction's set
        for d in dirs:
            fl=[l for l in lines if all((a^b) in d for a in l for b in l if a!=b)]
            assert len(fl)==q-1
            u=set()
            for l in fl: u^=l
            assert u==set(range(1,q*q))-d
    res['secs']=round(time.time()-t0,1)
    return res
for s in range(2,7): print(run(s)); sys.stdout.flush()


# ---- the 6-cube: encoding by completing lines, and rook sets that are directions ----
import random
s=3;q=8;n=63;PR=0b1011
exp=[1]
for _ in range(q-2):
    v=exp[-1]<<1
    if v>>s: v^=PR
    exp.append(v)
log={v:i for i,v in enumerate(exp)}
mul=lambda a,b: 0 if a==0 or b==0 else exp[(log[a]+log[b])%(q-1)]
addr=lambda x,y:(x<<s)|y
lines=[]
for c in range(1,q):
    lines.append(frozenset(addr(c,y) for y in range(q))); lines.append(frozenset(addr(x,c) for x in range(q)))
    for m in range(1,q): lines.append(frozenset(addr(x,mul(m,x)^c) for x in range(q)))
block=[addr(x,y) for x in range(1,q) for y in range(1,q)]
def rank(rows):
    piv={};r=0
    for v in rows:
        while v:
            h=v.bit_length()-1
            if h in piv: v^=piv[h]
            else: piv[h]=v;r+=1;break
    return r
H=[sum(1<<a for a in l) for l in lines]
def is_info(D):
    # D is an information set iff the checks restricted to the other corners have full column rank 26
    m=sum(1<<a for a in range(1,64) if a not in D)
    return rank([h&m for h in H])==26
def peel(D):
    known=set(D);ch=True
    while ch:
        ch=False
        for l in lines:
            u=l-known
            if len(u)==1: known|=u;ch=True
    return len(known)
random.seed(1);best=0;info=0
for _ in range(3000):
    D=set(random.sample(block,37))
    if not is_info(D): continue
    info+=1; best=max(best,peel(D))
print('block info sets tried',info,'most corners reached by line completion',best,'of 63')
# closed rook sets on the 7x7 board
from itertools import permutations
cnt=0
for p in permutations(range(1,8)):
    f=dict(zip(range(1,8),p))
    if all(f[a^b]==f[a]^f[b] for a in range(1,8) for b in range(a+1,8)): cnt+=1
print('rook sets on the 7x7 board that are directions:',cnt,'of 5040')
