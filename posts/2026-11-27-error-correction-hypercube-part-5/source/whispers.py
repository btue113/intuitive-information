"""Part 5: the five-whispers example on Part 2's tesseract code (15, 5).

Tallies: + leans 0, - leans 1, the removed corner 0000 is 0. All zeros is sent.
Decoder: one fold (Part 5's widget): u = repetition vote of min-sum over the 8 wires,
c = first-order RM(1, 3) by FWHT on g, answer (c xor u, c).
A tilt x -> A x relabels the corners; we decode the relabelled word and map back.

Run from the post folder: python3 -I source/whispers.py [search | figures figures]
"""
import itertools
import sys

M = 4
N = 1 << M
CORNERS = range(N)


def name(x):
    return format(x, "04b")


def parity(x):
    return bin(x).count("1") & 1


def codewords():
    """Every codeword of RM(1, 4) as a tuple of 16 bits (corner 0 unused)."""
    out = []
    for a in range(N):
        for b in (0, 1):
            out.append(tuple(parity(a & x) ^ b for x in CORNERS))
    return out


CODE = codewords()


def penalty(t, word):
    """Sum of |tally| over the corners where the word disagrees with the tally's sign."""
    return sum(abs(t[x]) for x in CORNERS if (t[x] < 0) != bool(word[x]) and t[x] != 0)


def min_sum(a, b):
    m = min(abs(a), abs(b))
    return -m if (a < 0) != (b < 0) else m


def fold_decode(t):
    """One fold along the first (top) bit. Returns (word, fold_total)."""
    half = N // 2
    front, back = t[:half], t[half:]
    f = [min_sum(a, b) for a, b in zip(front, back)]
    total = sum(f)
    u = 1 if total < 0 else 0  # ties go to "same"
    g = [b - a if u else b + a for a, b in zip(front, back)]
    # RM(1, 3) by FWHT: score every linear function a.x, keep the largest |score|
    best = None
    for a in range(half):
        s = sum(g[x] * (1 - 2 * parity(a & x)) for x in range(half))
        if best is None or abs(s) > abs(best[1]):
            best = (a, s)
    a, s = best
    c = [parity(a & x) ^ (1 if s < 0 else 0) for x in range(half)]
    word = tuple([ci ^ u for ci in c] + c)
    return word, total


def matvec(cols, x):
    y = 0
    for i in range(M):
        if x >> i & 1:
            y ^= cols[i]
    return y


def gl4():
    """All invertible 4x4 bit matrices, as column tuples."""
    for cols in itertools.product(range(1, N), repeat=M):
        if len({matvec(cols, x) for x in CORNERS}) == N:
            yield cols


def tilted_decode(t, cols):
    """Decode with corners relabelled x -> A x; map the answer back."""
    tt = [0] * N
    for x in CORNERS:
        tt[matvec(cols, x)] = t[x]
    w, total = fold_decode(tt)
    return tuple(w[matvec(cols, x)] for x in CORNERS), total


def fold_direction(cols):
    """The wire direction of the first fold, in original corner names: A^-1 e_top."""
    for d in range(1, N):
        if matvec(cols, d) == 1 << (M - 1):
            return d


def tallies(whispers, w, s):
    return [0 if x == 0 else (-w if x in whispers else s) for x in CORNERS]


def report(whispers, w, s, show=True):
    t = tallies(whispers, w, s)
    zero = CODE[0]
    costs = sorted((penalty(t, c), c) for c in CODE)
    ml_ok = costs[0][1] == zero and costs[1][0] > costs[0][0]
    by_dir = {d: [0, 0] for d in range(1, N)}
    for cols in GL:
        word, _ = tilted_decode(t, cols)
        d = fold_direction(cols)
        by_dir[d][1] += 1
        by_dir[d][0] += word == zero
    if show:
        print(f"whispers {[name(x) for x in sorted(whispers)]}  at -{w}, others +{s}")
        print(f"  ML: all zeros costs {costs[0][0]}, next codeword {costs[1][0]}, unique={ml_ok}")
        word, total = fold_decode(t)
        print(f"  untilted fold total {total:+} -> {'OK' if word == zero else 'WRONG'}"
              f" (cost {penalty(t, word)})")
        for d in sorted(by_dir, key=lambda d: (bin(d).count('1'), d)):
            ok, tot = by_dir[d]
            print(f"  direction {name(d)}: {ok}/{tot}")
        print(f"  overall {sum(v[0] for v in by_dir.values())}/{len(GL)}")
    return ml_ok, by_dir


GL = list(gl4())


def search():
    axes = [1, 2, 4, 8]
    values = [1, 1.5, 2, 2.5, 3]
    for size in (4, 5):
        for whispers in itertools.combinations(range(1, N), size):
            ws = set(whispers)
            for w in values:
                for s in values:
                    if w >= s:
                        continue
                    t = tallies(ws, w, s)
                    costs = sorted(penalty(t, c) for c in CODE)
                    if penalty(t, CODE[0]) != costs[0] or costs[1] == costs[0]:
                        continue
                    # every axis fold, and the 1111 fold, must fail with no tie
                    bad = True
                    for cols in GL:
                        d = fold_direction(cols)
                        if d in axes + [15]:
                            word, total = tilted_decode(t, cols)
                            if word == CODE[0] or total == 0:
                                bad = False
                                break
                    if bad:
                        ml_ok, by_dir = report(ws, w, s, show=False)
                        good = sum(v[0] for v in by_dir.values())
                        print(size, [name(x) for x in whispers], w, s, good)


SHAKY, SHAKY_VALUE, SURE_VALUE = {1, 2, 4, 8, 15}, 2, 2.5


def fig_every_angle(path):
    """Bar chart: share of tilts that decode correctly, by first-fold direction."""
    _, by_dir = report(SHAKY, SHAKY_VALUE, SURE_VALUE, show=False)
    dirs = sorted(by_dir, key=lambda d: (bin(d).count("1"), d))
    bar, gap, left, top, h = 34, 10, 70, 40, 200
    w = left + len(dirs) * (bar + gap) + 20
    font = 'font-family="system-ui, sans-serif"'
    mono = 'font-family="ui-monospace, SFMono-Regular, Menlo, monospace"'
    body = [f'<text x="{left}" y="22" font-size="15" fill="#222">'
            f'Tilts that decode the five shaky corners correctly, by first-fold direction</text>']
    for frac in (0, 0.5, 1):
        y = top + h * (1 - frac)
        body.append(f'<line x1="{left - 6}" x2="{w - 20}" y1="{y}" y2="{y}" stroke="#ddd"/>')
        body.append(f'<text x="{left - 10}" y="{y + 5}" text-anchor="end" font-size="13" '
                    f'fill="#666">{int(frac * 100)}%</text>')
    for i, d in enumerate(dirs):
        ok, tot = by_dir[d]
        x = left + i * (bar + gap)
        bh = h * ok / tot
        colour = "#1c7ed6" if ok else "#d9363e"
        if bh:
            body.append(f'<rect x="{x}" y="{top + h - bh}" width="{bar}" height="{bh}" fill="{colour}"/>')
        else:
            body.append(f'<rect x="{x}" y="{top + h - 3}" width="{bar}" height="3" fill="{colour}"/>')
        body.append(f'<text x="{x + bar / 2}" y="{top + h + 18}" text-anchor="middle" '
                    f'font-size="11" {mono} fill="#222">{name(d)}</text>')
    y = top + h + 44
    body.append(f'<text x="{left}" y="{y}" font-size="13" fill="#666">Red: the four axes and 1111 '
                f'give each shaky corner its own wire (0 of 1,344 tilts each).</text>')
    y += 20
    body.append(f'<text x="{left}" y="{y}" font-size="13" fill="#666">Blue: the other ten '
                f'pair two shaky corners on one wire (1,344 of 1,344 each).</text>')
    open(path, "w").write(
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {y + 16}" width="{w}" '
        f'height="{y + 16}" {font}>\n<rect width="100%" height="100%" fill="#fff"/>\n'
        + "\n".join(body) + "\n</svg>\n")


if __name__ == "__main__":
    if sys.argv[1:] == ["search"]:
        search()
    elif sys.argv[1:2] == ["figures"]:
        fig_every_angle(sys.argv[2] + "/every_angle.svg")
    else:
        report(SHAKY, SHAKY_VALUE, SURE_VALUE)
