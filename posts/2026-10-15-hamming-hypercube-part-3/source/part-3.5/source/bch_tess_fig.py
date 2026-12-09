"""Berlekamp-Massey decoding of Part 2's tesseract code, drawn on the tesseract.
Part 2's 15-seat code is BCH(15, 5): corner x = the GF(16) element with those 4 digits
(x^4 + x + 1), the empty corner 0000 is the field's 0."""

W, H = 1400, 1530
INK, QUIET, RED, GREEN, GRAY = "#222", "#666", "#d1495b", "#2a9d4b", "#bbbbbb"
N = 16

# ---------------------------------------------------------------- GF(16)
EXP, LOG = [0] * 30, [0] * 16
x = 1
for i in range(15):
    EXP[i], LOG[x] = x, i
    x <<= 1
    if x & 16:
        x ^= 0b10011
for i in range(15, 30):
    EXP[i] = EXP[i - 15]


def mul(a, b):
    return 0 if a == 0 or b == 0 else EXP[LOG[a] + LOG[b]]


def pw(a, k):
    return 0 if a == 0 else EXP[(LOG[a] * k) % 15]


def inv(a):
    return EXP[(15 - LOG[a]) % 15]


SUP = str.maketrans("0123456789", "⁰¹²³⁴⁵⁶⁷⁸⁹")


def alpha(a):
    return "0" if a == 0 else "α" + str(LOG[a]).translate(SUP)


def b4(a):
    return format(a, "04b")


# ---------------------------------------------------------------- the example
data = [v for v in range(N) if bin(v).count("1") >= 3]
secret = [1, 0, 1, 1, 0]


def codeword(d):
    u = [0] * N
    for b, s in zip(d, data):
        u[s] = b
    return [sum(u[s] for s in range(N) if s & x == x) % 2 for x in range(N)]


sent = codeword(secret)
cheaters = [0b0011, 0b1001, 0b1110]
received = sent[:]
for c in cheaters:
    received[c] ^= 1

# Step 1: syndromes, straight from the received word.
S = {j: 0 for j in (1, 2, 3, 4, 5, 6)}
for j in S:
    for x in range(1, N):
        if received[x]:
            S[j] ^= pw(x, j)

# Step 2: Berlekamp-Massey on S1..S6 -> Lambda(z) = 1 + s1 z + s2 z^2 + s3 z^3.
lam, prev, L, shift, b = [1], [1], 0, 1, 1
synd = [S[j] for j in range(1, 7)]
for r in range(6):
    d = synd[r]
    for i in range(1, min(L, len(lam) - 1) + 1):
        d ^= mul(lam[i], synd[r - i])
    if d == 0:
        shift += 1
        continue
    coef = mul(d, inv(b))
    nxt = lam[:] + [0] * max(0, len(prev) + shift - len(lam))
    for i, p in enumerate(prev):
        nxt[i + shift] ^= mul(coef, p)
    if 2 * L <= r:
        prev, L, b, shift = lam, r + 1 - L, d, 1
    else:
        shift += 1
    lam = nxt
lam = (lam + [0] * 4)[:4]
s1, s2, s3 = lam[1], lam[2], lam[3]
X1, X2, X3 = cheaters
assert s1 == X1 ^ X2 ^ X3
assert s2 == mul(X1, X2) ^ mul(X1, X3) ^ mul(X2, X3)
assert s3 == mul(mul(X1, X2), X3)


# Step 3: Chien search, P(x) = x^3 + s1 x^2 + s2 x + s3 at every corner.
def P(x):
    return pw(x, 3) ^ mul(s1, pw(x, 2)) ^ mul(s2, x) ^ s3


roots = [x for x in range(1, N) if P(x) == 0]
assert roots == sorted(cheaters)
fixed = received[:]
for x in roots:
    fixed[x] ^= 1
assert fixed[1:] == sent[1:]


# ---------------------------------------------------------------- drawing
def text(x, y, s, size=14, weight=400, color=INK, anchor="middle", family=None):
    fam = f" font-family='{family}'" if family else ""
    return f"<text x='{x:.1f}' y='{y:.1f}' font-size='{size}' font-weight='{weight}' fill='{color}' text-anchor='{anchor}'{fam}>{s}</text>"


MONO = "Menlo, Consolas, monospace"


def tess(c, ox, oy, size):
    """Part 2: names starting with 0 on the inner cube, 1 on the outer cube."""
    dx, dy = 0.42 * size, -0.32 * size
    b2, b1, b0 = c >> 2 & 1, c >> 1 & 1, c & 1
    x, y = b0 * size + b2 * dx, b1 * size + b2 * dy
    cx, cy = (size + dx) / 2, (size + dy) / 2
    if not c >> 3 & 1:
        x, y = cx + 0.36 * (x - cx), cy + 0.36 * (y - cy)
    return ox + x, oy + y


def draw(ox, oy, size, style):
    """style(c) -> (fill, ring, big label, small label)."""
    out = ""
    pts = {c: tess(c, ox, oy, size) for c in range(N)}
    cx = sum(p[0] for p in pts.values()) / N
    cy = sum(p[1] for p in pts.values()) / N
    for a in range(N):
        for k in range(4):
            bb = a ^ (1 << k)
            if a < bb:
                (x1, y1), (x2, y2) = pts[a], pts[bb]
                dash = "stroke-dasharray='3 3'" if a == 0 else ""
                out += f"<line x1='{x1:.1f}' y1='{y1:.1f}' x2='{x2:.1f}' y2='{y2:.1f}' stroke='#bdbdbd' stroke-width='1.4' {dash}/>"
    for c, (x, y) in pts.items():
        fill, ring, big, small = style(c)
        outer = c >> 3 & 1
        r = 15 if outer else 11
        if c == 0:
            out += f"<circle cx='{x:.1f}' cy='{y:.1f}' r='{r}' fill='white' stroke='#888' stroke-width='1.4' stroke-dasharray='3 3'/>"
        else:
            if ring:
                out += f"<circle cx='{x:.1f}' cy='{y:.1f}' r='{r + 6}' fill='none' stroke='{ring}' stroke-width='4'/>"
            out += f"<circle cx='{x:.1f}' cy='{y:.1f}' r='{r}' fill='{fill}' stroke='#333' stroke-width='1.8'/>"
        if outer:
            ux, uy = x - cx, y - cy
            n = (ux * ux + uy * uy) ** 0.5 or 1
            tx, ty = x + ux / n * 40, y + uy / n * 32
            out += text(tx, ty - 1, big, 17, 700, INK)
            out += text(tx, ty + 15, small, 12, 600, "#444")
        else:
            out += text(x + 15, y + 2, big, 13, 700, INK, "start")
            out += text(x + 15, y + 15, small, 11, 600, "#444", "start")
    return out


body = text(30, 44, "Decoding Part 2's tesseract with algebra: Berlekamp–Massey finds three cheaters without searching", 25, 700, anchor="start")
body += text(30, 70, "Part 2's 15-seat code is the BCH code BCH(15, 5): read each corner's 4 digits as a number in the 16-element field GF(16). Three cheaters, decoded in three steps.", 15, 400, QUIET, "start")

# ---------------------------------------------------------------- row 1
body += f"<rect x='20' y='92' width='670' height='515' rx='12' fill='#f8f9fa' stroke='#ddd'/>"
body += f"<rect x='710' y='92' width='670' height='515' rx='12' fill='#f8f9fa' stroke='#ddd'/>"
body += text(355, 122, "Every corner is a number: a power of α", 18, 700)
body += text(355, 146, "α¹ = 0010; each next power shifts the digits left, folding 10000 back in as 0011", 13, 400, QUIET)
body += draw(125, 275, 232, lambda c: ("#8db8ea", None, alpha(c), b4(c)))
body += text(355, 590, "0000 is the field's 0: Part 2's empty corner. The other 15 corners are α⁰ … α¹⁴.", 13, 400, QUIET)

body += text(1045, 122, "Three cheaters flip their seats", 18, 700)
body += text(1045, 146, f"secrets {''.join(map(str, secret))}; cheaters at {b4(X1)}, {b4(X2)}, {b4(X3)} (ringed red)", 13, 400, QUIET)
body += draw(815, 275, 232, lambda c: ("#ffffff" if received[c] == 0 else "#2b2b2b", RED if c in cheaters else None, str(received[c]) if c else "", b4(c)))
body += text(1045, 590, "Black = seat now reads 1, white = 0. The decoder only sees these 15 bits; it must find the red rings.", 13, 400, QUIET)

# ---------------------------------------------------------------- row 2: steps 1 and 2
body += f"<rect x='20' y='625' width='1360' height='330' rx='12' fill='#f8f9fa' stroke='#ddd'/>"
body += text(40, 655, "Step 1 · Syndromes: one pass over the seats that read 1", 18, 700, anchor="start")
body += text(40, 679, "Add up x, x³ and x⁵ over every corner x that reads 1.", 14, 400, QUIET, "start")
body += text(40, 699, "A codeword adds up to 0, so only the cheaters are left:", 14, 400, QUIET, "start")
rows = [("cheater X", "X", "X³", "X⁵")] + [(f"{alpha(X)}", b4(X), b4(pw(X, 3)), b4(pw(X, 5))) for X in cheaters]
rows.append(("sum (XOR)", b4(S[1]), b4(S[3]), b4(S[5])))
cols = [60, 200, 300, 400]
for r, row in enumerate(rows):
    y = 735 + 28 * r
    bold = r in (0, len(rows) - 1)
    if r == len(rows) - 1:
        body += f"<line x1='50' y1='{y - 22}' x2='450' y2='{y - 22}' stroke='{INK}' stroke-width='1.2'/>"
    for k, cell in enumerate(row):
        body += text(cols[k], y, cell, 15, 700 if bold or k == 0 else 400, INK, "start", None if k == 0 or r == 0 else MONO)
body += text(60, 905, f"S₁ = {b4(S[1])}, S₃ = {b4(S[3])}, S₅ = {b4(S[5])}: three corners that encode", 14, 600, INK, "start")
body += text(60, 927, "where the cheaters are (S₂, S₄, S₆ follow by squaring).", 14, 400, QUIET, "start")

body += text(560, 655, "Step 2 · Berlekamp–Massey: turn the syndromes into a polynomial", 18, 700, anchor="start")
body += text(560, 679, "It finds the shortest shift register that produces S₁ … S₆. Its taps are the coefficients of", 14, 400, QUIET, "start")
body += text(560, 701, "a polynomial whose roots are exactly the cheaters:", 14, 400, QUIET, "start")
body += text(600, 747, f"P(x) = x³ + {b4(s1)}·x² + {b4(s2)}·x + {b4(s3)}", 20, 700, INK, "start", MONO)
body += text(560, 787, "Check (we know the answer here): the coefficients are the cheaters' sum, sum of pairwise products", 13, 400, QUIET, "start")
body += text(560, 807, f"and product: {b4(X1)} ⊕ {b4(X2)} ⊕ {b4(X3)} = {b4(s1)}, and so on.", 13, 400, QUIET, "start")
body += text(560, 847, "Cost: 6 rounds of a few multiplications each, every one two lookups in a 16-entry table.", 14, 600, INK, "start")
body += text(560, 871, "There is no list and no guessing: with ≤ 3 cheaters the polynomial is unique.", 14, 400, QUIET, "start")
body += text(560, 895, "With 4 cheaters there is no cubic to find, and the decoder gives up (BCH stops dead at t).", 14, 400, QUIET, "start")

# ---------------------------------------------------------------- row 3: step 3
body += f"<rect x='20' y='973' width='670' height='545' rx='12' fill='#f8f9fa' stroke='#ddd'/>"
body += text(355, 1003, "Step 3 · Chien search: try P(x) at every corner", 18, 700)
body += text(355, 1027, "label = P(x) at that corner; it is 0000 at exactly the three cheaters (green)", 13, 400, QUIET)
body += draw(125, 1168, 232, lambda c: (GREEN if c and P(c) == 0 else "#ffffff", None, "" if c == 0 else b4(P(c)), "" if c == 0 else b4(c)))
body += text(355, 1495, "Flip the three green corners and every seat is right again.", 14, 600, INK)

body += f"<rect x='710' y='973' width='670' height='545' rx='12' fill='#f8f9fa' stroke='#ddd'/>"
body += text(1045, 1003, "Why it is so cheap", 18, 700)
cost = [
    ("Step 1", "3 powers × 15 seats", "≈ 45 lookups"),
    ("Step 2", "Berlekamp–Massey", "≈ 30 multiplications"),
    ("Step 3", "cubic at 15 corners", "≈ 45 multiplications"),
    ("total", "", "≈ 120 table lookups"),
]
for r, (a, bb, c) in enumerate(cost):
    y = 1055 + 30 * r
    w = 700 if r == len(cost) - 1 else 400
    body += text(760, y, a, 15, 700, INK, "start")
    body += text(850, y, bb, 15, w, INK, "start")
    body += text(1360, y, c, 15, 700 if r == len(cost) - 1 else 400, INK, "end")
explain = [
    "The cube's tree decoder searches: it keeps a list of guesses and",
    "updates every one of them at every corner. Berlekamp–Massey",
    "computes: the field turns 'where are the cheaters?' into",
    "'where is this cubic zero?', and that takes a fixed amount of work.",
    "",
    "The price:",
    "• it stops dead at t (here 3): with 4 cheaters it finds nothing,",
    "  while a list decoder still fixes 30.8% of those blocks;",
    "• it needs hard 0/1 seats, not confidences;",
    "• it needs the field: RM's and PAC's checks aren't power sums,",
    "  so they can't be decoded this way. Part 2's tesseract is",
    "  both an RM code and a BCH code, so it can be decoded either way.",
]
for k, line in enumerate(explain):
    body += text(760, 1205 + 22 * k, line, 14, 600 if line in ("The price:",) else 400, INK if k < 4 or line == "The price:" else QUIET, "start")

svg = (f"<svg xmlns='http://www.w3.org/2000/svg' width='{W}' height='{H}' viewBox='0 0 {W} {H}' "
       f"font-family=\"Calibri, 'Segoe UI', Arial, sans-serif\"><rect width='{W}' height='{H}' fill='white'/>{body}</svg>")
open("bch_tess.svg", "w").write(svg)
print("S1 S3 S5 =", b4(S[1]), b4(S[3]), b4(S[5]), " P coeffs =", b4(s1), b4(s2), b4(s3), " roots =", [b4(r) for r in roots])
