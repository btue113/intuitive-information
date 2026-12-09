"""Check Part 7's hint formula (Hartmann-Rudolph, over the dual code) against brute force on the
(16, 11) tesseract code: weigh all 2,048 codewords by the other 15 corners' probabilities.
Run: python3 -I source/hint_check.py"""
import math, random
n = 16
checks = [[x for x in range(16) if (x & p) == p] for p in (0, 1, 2, 4, 8)]
code = [w for w in range(1 << 16) if all(sum((w >> x) & 1 for x in g) % 2 == 0 for g in checks)]
assert len(code) == 2048
dual = {0}
for b in [sum(1 << x for x in g) for g in checks]:
    dual |= {d ^ b for d in dual}
assert len(dual) == 32
random.seed(1)
L = [random.gauss(1.0, 1.5) for _ in range(n)]  # + means 0
t = [math.tanh(l / 2) for l in L]
P0 = [1 / (1 + math.exp(-l)) for l in L]
for x in range(n):
    s = [0.0, 0.0]
    for w in code:
        p = 1.0
        for j in range(n):
            if j != x:
                p *= (1 - P0[j]) if (w >> j) & 1 else P0[j]
        s[(w >> x) & 1] += p
    brute = (s[0] - s[1]) / (s[0] + s[1])
    prod = lambda w: math.prod(t[j] for j in range(n) if j != x and (w >> j) & 1)
    top = sum(prod(w) for w in dual if (w >> x) & 1)
    bot = sum(prod(w) for w in dual if not (w >> x) & 1)
    assert abs(brute - top / bot) < 1e-9, (x, brute, top / bot)
print("hint formula matches brute force on all 16 corners")
