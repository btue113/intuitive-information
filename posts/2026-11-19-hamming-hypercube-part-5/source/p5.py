"""Part 5 figures: ensemble decoding on the tesseract.

Generates SVGs in this folder:
  1. first_fold.svg   (1240 x 600)  the first fold, as received vs. tilted
  2. every_angle.svg  (1240 x 400)  success rate per first-fold direction
"""
import itertools

FONT = "Calibri, 'Segoe UI', Arial, sans-serif"
INK = "#222"
QUIET = "#666"
EDGE = "#d8d8d8"
CLEAN = "#2e9e4f"
SPOIL = "#d62828"
CANCEL = "#1f6fd1"
WHISPER = "#f5b700"

M, N = 4, 16
WRONG = {0b0001, 0b0010, 0b0100, 0b1000, 0b1111}
Y = [1.5 if x in WRONG else -2.0 for x in range(N)]


def svg(w, h, body):
    return (
        f"<svg xmlns='http://www.w3.org/2000/svg' width='{w}' height='{h}' "
        f"viewBox='0 0 {w} {h}' font-family=\"{FONT}\">"
        f"<rect width='{w}' height='{h}' fill='white'/>{body}</svg>"
    )


def text(x, y, s, size=20, color=INK, weight=400, anchor="middle"):
    return (
        f"<text x='{x:.1f}' y='{y:.1f}' font-size='{size}' fill='{color}' "
        f"font-weight='{weight}' text-anchor='{anchor}'>{s}</text>"
    )


def box_plus(a, b):
    sign = lambda v: (v > 0) - (v < 0)
    return -sign(a) * sign(b) * min(abs(a), abs(b))


def fmt(v):
    return ("+" if v > 0 else "−") + f"{abs(v):.1f}"


def pos(x, cx, cy):
    """The tesseract opened into its two 3-cubes: inner cube (names 0...) at top left,
    outer cube (names 1...) at bottom right. Within a cube: bit 0 right, bit 1 down, bit 2 back.
    Offsets chosen so no fold wire passes over a corner it doesn't connect."""
    edge, depth = 140, (70, -50)
    px = (cx + 70 if x & 8 else cx - 280) + (edge if x & 1 else 0) + (depth[0] if x & 4 else 0)
    py = cy + (100 if x & 8 else 0) + (edge if x & 2 else 0) + (depth[1] if x & 4 else 0)
    return px, py


def tesseract(cx, cy, d):
    out, tally = [], {"clean": 0, "spoil": 0, "cancel": 0}
    for x in range(N):
        for i in range(M - 1):
            z = x ^ (1 << i)
            if z > x:
                (x1, y1), (x2, y2) = pos(x, cx, cy), pos(z, cx, cy)
                out.append(f"<line x1='{x1:.1f}' y1='{y1:.1f}' x2='{x2:.1f}' y2='{y2:.1f}' stroke='{EDGE}' stroke-width='1.5'/>")
    for x in range(N):
        z = x ^ d
        if z < x:
            continue
        a, b = x in WRONG, z in WRONG
        kind = "cancel" if a and b else "spoil" if a or b else "clean"
        tally[kind] += 1
        colour = {"clean": CLEAN, "spoil": SPOIL, "cancel": CANCEL}[kind]
        width = 3 if kind == "clean" else 6
        dash = " stroke-dasharray='10 6'" if kind == "cancel" else ""
        (x1, y1), (x2, y2) = pos(x, cx, cy), pos(z, cx, cy)
        out.append(f"<line x1='{x1:.1f}' y1='{y1:.1f}' x2='{x2:.1f}' y2='{y2:.1f}' stroke='{colour}' stroke-width='{width}' stroke-linecap='round' opacity='0.85'{dash}/>")
    for x in range(N):
        px, py = pos(x, cx, cy)
        fill = WHISPER if x in WRONG else "white"
        out.append(f"<circle cx='{px:.1f}' cy='{py:.1f}' r='17' fill='{fill}' stroke='{INK}' stroke-width='1.5'/>")
        out.append(text(px, py + 5, fmt(Y[x]), size=12, weight=700))
        dy = -27 if (x & 2) == 0 else 39
        out.append(text(px, py + dy, f"{x:04b}", size=14, color=QUIET))
    return "".join(out), tally


def first_fold():
    body = []
    panels = [
        (310, "Copy 1: as received", "folds inner cube onto outer cube (direction 1000)", 0b1000),
        (930, "Copy 2: tilted", "relabels 1000 as 1001, so the fold runs along 1001", 0b1001),
    ]
    for cx, title, sub, d in panels:
        body.append(text(cx, 38, title, size=26, weight=700))
        body.append(text(cx, 66, sub, size=18, color=QUIET))
        t, tally = tesseract(cx, 225, d)
        body.append(text(cx - 175, 440, 'inner cube 0...', size=17, color=QUIET))
        body.append(text(cx + 175, 225, 'outer cube 1...', size=17, color=QUIET))
        body.append(t)
        votes = [box_plus(Y[x], Y[x ^ d]) for x in range(N) if x < x ^ d]
        total = sum(votes)
        parts = [f"{tally['spoil']} spoiled × +1.5"]
        parts.append(f"{tally['clean']} clean × −2.0")
        if tally["cancel"]:
            parts.append(f"{tally['cancel']} cancelled × −1.5")
        body.append(text(cx, 540, " · ".join(parts), size=19))
        verdict = "“opposite” (wrong)" if total > 0 else "“identical” (right)"
        colour = SPOIL if total > 0 else CLEAN
        body.append(text(cx, 572, f"total {fmt(total)} → {verdict}", size=21, weight=700, color=colour))
    body.append(f"<line x1='620' y1='90' x2='620' y2='580' stroke='{EDGE}' stroke-width='2'/>")
    return svg(1240, 600, "".join(body))


def apply(A, x):
    r = 0
    for i in range(M):
        if x >> i & 1:
            r ^= A[i]
    return r


def sc(l, r, m):
    """One-path successive cancellation, Part 4 layout: front = u ⊕ v first, then back = u."""
    n = len(l)
    if r == 0:
        b = 1 if sum(l) > 0 else 0
        return [b] * n
    if r == m:
        return [1 if v > 0 else 0 for v in l]
    h = n // 2
    a, b = l[:h], l[h:]
    v = sc([box_plus(p, q) for p, q in zip(a, b)], r - 1, m - 1)
    u = sc([q + (-p if vi else p) for p, q, vi in zip(a, b, v)], r, m - 1)
    return [ui ^ vi for ui, vi in zip(u, v)] + u


def every_angle():
    mats = [A for A in itertools.product(range(1, N), repeat=M) if len({apply(A, x) for x in range(N)}) == N]
    ok, total = [0] * N, [0] * N
    for A in mats:
        yp = [Y[apply(A, x)] for x in range(N)]
        total[A[3]] += 1
        ok[A[3]] += not any(sc(yp, 1, M))
    print(f"every_angle: {sum(ok)} of {len(mats)} relabellings decode all zeros")
    body = [text(620, 36, "Every tilt at once: the 20,160 relabellings of the tesseract, grouped by first-fold direction", size=22, weight=700)]
    x0, w, base, hmax = 70, 74, 300, 200
    for k, d in enumerate(range(1, N)):
        frac = ok[d] / total[d]
        x = x0 + k * w
        colour = CLEAN if frac > 0 else SPOIL
        h = max(frac * hmax, 3)
        body.append(f"<rect x='{x + 8}' y='{base - h:.1f}' width='{w - 16}' height='{h:.1f}' fill='{colour}' rx='3'/>")
        body.append(text(x + w / 2, base - h - 10, f"{100 * frac:.0f}%", size=17, weight=700, color=colour))
        body.append(text(x + w / 2, base + 26, f"{d:04b}", size=16))
        if bin(d).count("1") == 1 or d == 15:
            body.append(text(x + w / 2, base + 48, "axis" if d != 15 else "long diag.", size=14, color=QUIET))
    body.append(f"<line x1='{x0}' y1='{base}' x2='{x0 + 15 * w}' y2='{base}' stroke='{INK}' stroke-width='1.5'/>")
    body.append(text(620, 388, "Share of relabellings whose one-path decode finds the sent word (all zeros). Each bar covers 1,344 relabellings.", size=17, color=QUIET))
    return svg(1240, 400, "".join(body))


if __name__ == "__main__":
    for name, content in [("first_fold", first_fold()), ("every_angle", every_angle())]:
        with open(f"{name}.svg", "w") as f:
            f.write(content)
        print(f"wrote {name}.svg")
