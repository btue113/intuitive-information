"""Draws figures/shannon.svg: where hard-decision codes sit against the Shannon limit.

Run from the post folder: python3 source/shannon_figure.py

For every code, the x value is the bit-flip rate at which it loses 1 block in 1,000.
- Hypercube (Reed-Muller) codes, decoded by this post's voting decoder (CubeCode::decode):
  from source/rm_fail.csv, the fraction of failed decodes with exactly w random flips,
  measured by source/rm_fail_sim.rs. Block error rate = sum over w of P(w flips) * P(fail | w).
- BCH codes: a bounded-distance decoder fixes exactly t flips, so the block error rate is
  P(more than t flips), computed exactly. k comes from the cyclotomic cosets of 1..2t.
- Shannon limit for hard flips (binary symmetric channel): rate 1 - H2(p), for endless blocks.
"""
import collections
import csv
import math

TARGET = 1e-3
PINK, BLUE, INK, MUTED, GRID = "#d63384", "#3b7dd8", "#222", "#666", "#e6e6e1"


def log_pmf(n, w, p):
    return math.lgamma(n + 1) - math.lgamma(w + 1) - math.lgamma(n - w + 1) + w * math.log(p) + (n - w) * math.log1p(-p)


def survives(wer):
    """Flip rate at which `wer` (increasing in p) reaches TARGET."""
    lo, hi = 1e-7, 0.5
    for _ in range(80):
        mid = math.sqrt(lo * hi)
        lo, hi = (mid, hi) if wer(mid) < TARGET else (lo, mid)
    return math.sqrt(lo * hi)


def h2(p):
    return -p * math.log2(p) - (1 - p) * math.log2(1 - p)


def bch(m):
    """Best (flip rate, rate) per k for primitive BCH codes of length 2^m - 1."""
    n, best = 2 ** m - 1, {}
    for t in range(1, n // 2):
        roots = set()
        for i in range(1, 2 * t + 1):
            c = i % n
            while c not in roots:
                roots.add(c)
                c = c * 2 % n
        k = n - len(roots)
        if k <= 1:
            break
        p = survives(lambda p: 1 - sum(math.exp(log_pmf(n, w, p)) for w in range(t + 1)))
        best[k] = max(best.get(k, 0), p)
    return sorted((p, k / n) for k, p in best.items())


def hypercube(m):
    fails, meta = collections.defaultdict(dict), {}
    for r in csv.DictReader(open("source/rm_fail.csv")):
        if int(r["m"]) == m:
            key = int(r["p"])
            meta[key] = (int(r["n"]), int(r["k"]))
            fails[key][int(r["w"])] = int(r["fails"]) / int(r["trials"])
    out = []
    for p, fw in fails.items():
        n, k = meta[p]
        t, top = 2 ** p - 1, max(fw)

        def wer(q, fw=fw, n=n, t=t, top=top):
            return sum((fw.get(w, 1.0 if w > top else 0.0)) * math.exp(log_pmf(n, w, q)) for w in range(t + 1, n + 1))
        out.append((survives(wer), k / n, p, k))
    return sorted(out)


# ---------- drawing ----------
PW, PH = 300, 250  # plot area of one panel
XMAX = 0.30
MARGIN_L, MARGIN_T, GAP = 62, 46, 70
W = MARGIN_L + 2 * PW + GAP + 24
H = MARGIN_T + PH + 66


def txt(x, y, s, size=12, fill=INK, anchor="middle", weight=400, extra=""):
    return f'<text x="{x:.1f}" y="{y:.1f}" font-size="{size}" fill="{fill}" text-anchor="{anchor}" font-weight="{weight}" {extra}>{s}</text>'


def panel(ox, m, title, labels):
    n = 2 ** m - 1
    X = lambda p: ox + p / XMAX * PW
    Y = lambda r: MARGIN_T + (1 - r) * PH
    out = [txt(ox + PW / 2, MARGIN_T - 16, title, 14, INK, "middle", 600)]
    for i in range(7):  # x grid: 0..30%
        p = i * 0.05
        out.append(f'<line x1="{X(p):.1f}" y1="{Y(0):.1f}" x2="{X(p):.1f}" y2="{Y(1):.1f}" stroke="{GRID}"/>')
        out.append(txt(X(p), Y(0) + 18, f"{i * 5}%", 11, MUTED))
    for j in range(5):  # y grid: 0..100%
        r = j / 4
        out.append(f'<line x1="{X(0):.1f}" y1="{Y(r):.1f}" x2="{X(XMAX):.1f}" y2="{Y(r):.1f}" stroke="{GRID}"/>')
        if ox == MARGIN_L:
            out.append(txt(X(0) - 8, Y(r) + 4, f"{j * 25}%", 11, MUTED, "end"))
    out.append(f'<line x1="{X(0)}" y1="{Y(0)}" x2="{X(XMAX)}" y2="{Y(0)}" stroke="{MUTED}"/>')
    # Shannon limit
    pts = [(p, 1 - h2(p)) for p in [i / 1000 for i in range(1, int(XMAX * 1000) + 1)]]
    out.append('<polyline fill="none" stroke="%s" stroke-width="2.5" points="%s"/>' % (INK, " ".join(f"{X(p):.1f},{Y(r):.1f}" for p, r in pts)))
    # BCH
    b = [(p, r) for p, r in bch(m) if p <= XMAX]
    out.append('<polyline fill="none" stroke="%s" stroke-width="2" points="%s"/>' % (BLUE, " ".join(f"{X(p):.1f},{Y(r):.1f}" for p, r in b)))
    # hypercube codes
    h = [(p, r) for p, r, _, _ in hypercube(m) if p <= XMAX]
    out.append('<polyline fill="none" stroke="%s" stroke-width="2" points="%s"/>' % (PINK, " ".join(f"{X(p):.1f},{Y(r):.1f}" for p, r in h)))
    for p, r in h:
        out.append(f'<circle cx="{X(p):.1f}" cy="{Y(r):.1f}" r="4.5" fill="{PINK}" stroke="#fff" stroke-width="2"/>')
    for (lx, ly, s, color) in labels:
        out.append(txt(ox + lx, MARGIN_T + ly, s, 12, INK, "start", 600))
        out.append(f'<line x1="{ox + lx - 16}" y1="{MARGIN_T + ly - 4}" x2="{ox + lx - 4}" y2="{MARGIN_T + ly - 4}" stroke="{color}" stroke-width="{2.5 if color == INK else 2}"/>')
    return out


out = []
out += panel(MARGIN_L, 6, "63-bit blocks (6-cube)",
             [(176, 26, "Shannon limit", INK), (176, 46, "BCH", BLUE), (176, 66, "hypercube", PINK)])
out += panel(MARGIN_L + PW + GAP, 10, "1023-bit blocks (10-cube)",
             [(176, 26, "Shannon limit", INK), (176, 46, "BCH", BLUE), (176, 66, "hypercube", PINK)])
out.append(txt(MARGIN_L + PW + GAP / 2, H - 14, "bit-flip rate the code survives (1 block lost in 1,000)", 12, MUTED))
out.append(txt(18, MARGIN_T + PH / 2, "rate: share of bits that carry data", 12, MUTED, "middle", 400,
               f'transform="rotate(-90 18 {MARGIN_T + PH / 2})"'))

svg = (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}" font-family="system-ui, sans-serif">\n'
       f'<rect width="100%" height="100%" fill="#fff"/>\n' + "\n".join(out) + "\n</svg>\n")
open("figures/shannon.svg", "w").write(svg)
