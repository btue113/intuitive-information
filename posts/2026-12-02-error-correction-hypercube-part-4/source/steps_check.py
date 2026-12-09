"""Check the step-splitting proof. A tilted subcube is a corner a plus every XOR of some steps.
Pick the steps that flip the fewest bits in total. Split a step v that flips several bits into
v1 (one bit) and v2 (the rest). The middle part is (a + other steps) moved by v1; if it holds
corner 0, move by v2 instead. The subcube is the XOR of the two pieces on either side of the middle."""
import itertools
w = lambda x: bin(x).count("1")
def span(vs):
    s = {0}
    for v in vs: s |= {x ^ v for x in s}
    return s
def flat(a, vs): return frozenset(a ^ x for x in span(vs))
def best_steps(F):
    a = min(F); V = sorted(x ^ a for x in F if x != a)
    d = len(F).bit_length() - 1
    best = None
    for vs in itertools.combinations(V, d):
        if len(span(vs)) == len(F) and (best is None or sum(map(w, vs)) < sum(map(w, best))): best = vs
    return a, list(best)
def pieces(F):
    a, vs = best_steps(F)
    j = next((j for j, v in enumerate(vs) if w(v) > 1), None)
    if j is None: return [F]                       # every step flips one bit: straight
    v = vs[j]; others = vs[:j] + vs[j + 1:]
    v1 = v & -v; v2 = v ^ v1
    side = flat(a, others)
    if 0 in {x ^ v1 for x in side}: v1, v2 = v2, v1  # go the other way round
    mid = frozenset(x ^ v1 for x in side)
    assert 0 not in mid
    S1 = side | mid; S2 = mid | frozenset(x ^ v for x in side)
    assert len(S1) == len(F) == len(S2) and S1 ^ S2 == F and 0 not in S1 and 0 not in S2
    assert sum(map(w, best_steps(S1)[1])) < sum(map(w, vs)) and sum(map(w, best_steps(S2)[1])) < sum(map(w, vs))
    return pieces(S1) + pieces(S2)
def all_flats(m, d):
    seen = set()
    for vs in itertools.combinations(range(1, 1 << m), d):
        s = span(vs)
        if len(s) != 1 << d: continue
        for a in range(1 << m):
            F = frozenset(a ^ x for x in s)
            if 0 not in F: seen.add(F)
    return seen
def straight(F, m):
    a, vs = best_steps(F); return all(w(v) == 1 for v in vs)
for m, d in ((4, 2), (5, 2), (5, 3), (6, 2)):
    fl = all_flats(m, d); hist = {}
    for F in fl:
        ps = pieces(F); acc = set()
        for p in ps:
            assert straight(p, m) and 0 not in p; acc ^= p
        assert acc == F; hist[len(ps)] = hist.get(len(ps), 0) + 1
    print(f"m={m} d={d}: {len(fl)} flats ok, pieces {dict(sorted(hist.items()))}")
f = lambda s: sorted(format(c, "04b") for c in s)
L0 = frozenset((1, 3, 13, 15)); print("line 0:", best_steps(L0), [f(p) for p in pieces(L0)])
L1 = frozenset((2, 6, 9, 13)); print("line 1:", [format(x,'04b') for x in [best_steps(L1)[0]]+best_steps(L1)[1]], [f(p) for p in pieces(L1)])
