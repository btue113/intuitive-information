from sc import *
S,W=1.5,-0.4
flips=[0b0011,0b1011,0b0100,0b1111]
t=[0.0]+[S]*15
for f in flips: t[f]=W
tr=[]; out=sc(t,4,2,tr)
print("out",out)
for p,v,b,par in tr: print(p, round(v,2), "parity" if par else f"data->{b}")
h=[1 if v<0 else 0 for v in t]
print(sorted((hamming(c,h),cost(t,c),[name(x) for x in range(1,N) if c[x]]) for c in CW)[:4])
# first fold details
f=[ms(a,b) for a,b in zip(t[:8],t[8:])]; print("f",f,sum(f))
