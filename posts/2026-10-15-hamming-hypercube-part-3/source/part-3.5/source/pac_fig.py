"""PAC's shift register on the tesseract (RM(1,4) data corners, taps 133 octal)."""

W, H = 1400, 1060
DATA, STATIC, DYN, LIT, INK, QUIET = "#4a8fdb", "#f2a541", "#2a9d4b", "#d1495b", "#222", "#666"
N = 16
TAPS = [2, 3, 5, 6]  # u_i = v_i ^ v_(i-2) ^ v_(i-3) ^ v_(i-5) ^ v_(i-6)
data = [v for v in range(N) if bin(v).count("1") >= 3]
watch = {i: [i - j for j in TAPS if i - j in data] for i in range(N) if i not in data}
watch = {i: w for i, w in watch.items() if w}
role = None
role = {v: "D" if v in data else ("Y" if v in watch else "S") for v in range(N)}
COLOR = {"D": DATA, "S": STATIC, "Y": DYN}


def text(x, y, s, size=14, weight=400, color=INK, anchor="middle"):
    return f"<text x='{x:.1f}' y='{y:.1f}' font-size='{size}' font-weight='{weight}' fill='{color}' text-anchor='{anchor}'>{s}</text>"


def lit_corners(switches):
    """Codeword corners: x is 1 when an odd number of flipped switches contain it."""
    return {x for x in range(N) if sum(1 for s in switches if s & x == x) % 2}


def tess(c, ox, oy, size):
    """Cube inside a cube, as in Part 2: left digit 0 = inner cube, 1 = outer cube.
    Right three digits as in Parts 1-3: depth (up-right), down, right."""
    dx, dy = 0.42 * size, -0.32 * size
    b2, b1, b0 = c >> 2 & 1, c >> 1 & 1, c & 1
    x, y = b0 * size + b2 * dx, b1 * size + b2 * dy
    cx, cy = (size + dx) / 2, (size + dy) / 2
    if not c >> 3 & 1:
        x, y = cx + 0.3 * (x - cx), cy + 0.3 * (y - cy)
    return ox + x, oy + y


def draw_tess(ox, oy, size, fill_of, ring_of=lambda c: None, label=True):
    out = ""
    pts = {c: tess(c, ox, oy, size) for c in range(N)}
    for a in range(N):
        for k in range(4):
            b = a ^ (1 << k)
            if a < b:
                (x1, y1), (x2, y2) = pts[a], pts[b]
                out += f"<line x1='{x1:.1f}' y1='{y1:.1f}' x2='{x2:.1f}' y2='{y2:.1f}' stroke='#cfcfcf' stroke-width='1.3'/>"
    for c, (x, y) in pts.items():
        r = 10 if c < 8 else 13
        ring = ring_of(c)
        stroke = f"stroke='{ring}' stroke-width='3'" if ring else "stroke='white' stroke-width='1.2'"
        out += f"<circle cx='{x:.1f}' cy='{y:.1f}' r='{r}' fill='{fill_of(c)}' {stroke}/>"
        if label:
            if c >= 8:
                cx = sum(p[0] for p in pts.values()) / N
                cy = sum(p[1] for p in pts.values()) / N
                ux, uy = x - cx, y - cy
                norm = (ux * ux + uy * uy) ** 0.5 or 1
                out += text(x + ux / norm * 34, y + uy / norm * 26 + 4, format(c, "04b"), 11, 600, QUIET)
            else:
                out += text(x + 13, y + 4, format(c, "04b"), 10, 600, QUIET, "start")
    return out, pts


body = text(30, 44, "PAC on the cube: a shift register that walks the corners", 26, 700, anchor="start")
body += text(30, 70, "Tesseract, RM(1,4) data corners (three or four 1s). Inner cube = names starting with 0, outer = 1 (as in Part 2). The register runs in decoding order, 0000 → 1111.", 15, 400, QUIET, "start")
lx = 30
for color, name in [(DATA, "data switch"), (STATIC, "frozen switch, stays 0"), (DYN, "frozen switch that now copies earlier data (dynamic)")]:
    body += f"<rect x='{lx}' y='88' width='14' height='14' rx='3' fill='{color}'/>" + text(lx + 20, 100, name, 14, 600, INK, "start")
    lx += 44 + 7.6 * len(name)

# ---------------------------------------------------------------- (a) the register on the strip
body += f"<rect x='20' y='118' width='1360' height='330' rx='12' fill='#f8f9fa' stroke='#ddd'/>"
body += text(40, 148, "1. The register: switch i = data i ⊕ data i−2 ⊕ data i−3 ⊕ data i−5 ⊕ data i−6   (taps 1 0 1 1 0 1 1 = 133 octal)", 18, 700, anchor="start")
X0, CW, Y = 70, 80, 250
for v in range(N):
    x = X0 + v * CW
    body += f"<rect x='{x}' y='{Y}' width='{CW - 8}' height='44' rx='6' fill='{COLOR[role[v]]}'/>"
    body += text(x + (CW - 8) / 2, Y + 28, format(v, "04b"), 15, 700, "white")
    body += text(x + (CW - 8) / 2, Y + 64, f"step {v}", 12, 400, QUIET)
# The window that produces switch 12.
i = 12
wx0, wx1 = X0 + (i - 6) * CW - 6, X0 + (i + 1) * CW - 2
body += f"<rect x='{wx0}' y='{Y - 12}' width='{wx1 - wx0}' height='68' rx='10' fill='none' stroke='{INK}' stroke-width='2' stroke-dasharray='6 4'/>"
body += text((wx0 + wx1) / 2, Y + 106, "register window when the decoder reaches step 12", 13, 600, INK)
xi = X0 + i * CW + (CW - 8) / 2
for j in [1, 2, 3, 4, 5, 6]:
    x = X0 + (i - j) * CW + (CW - 8) / 2
    on = j in TAPS
    body += text(x, Y + 84, "tap" if on else "·", 12, 700 if on else 400, INK if on else "#aaa")
# Arcs: every dynamic switch from the data switch it copies.
for f, srcs in watch.items():
    for s in srcs:
        x1 = X0 + s * CW + (CW - 8) / 2
        x2 = X0 + f * CW + (CW - 8) / 2
        h = 26 + 9 * (f - s)
        body += f"<path d='M{x1:.1f},{Y} Q{(x1 + x2) / 2:.1f},{Y - h:.1f} {x2:.1f},{Y}' fill='none' stroke='{DYN}' stroke-width='2.4' marker-end='url(#arrow)'/>"
for f in [s + j for s in [7] for j in TAPS if s + j in data]:
    x1 = X0 + 7 * CW + (CW - 8) / 2
    x2 = X0 + f * CW + (CW - 8) / 2
    h = 26 + 9 * (f - 7)
    body += f"<path d='M{x1:.1f},{Y} Q{(x1 + x2) / 2:.1f},{Y - h:.1f} {x2:.1f},{Y}' fill='none' stroke='{DATA}' stroke-width='2' stroke-dasharray='6 4' marker-end='url(#arrowb)'/>"
body += text(40, 390, "Frozen steps 9, 10 and 12 have data step 7 (0111) on a tap, so they stop being 0: each must equal switch 0111. Step 8 sees only frozen switches and stays 0. Data step 13 also gets 0111 added (dashed).", 14, 400, QUIET, "start")
body += text(40, 414, "The decoder learns at steps 9, 10 and 12 whether its guess for 0111 was right, instead of only through the soft information. Every data switch gets checked this way within 6 steps.", 14, 400, QUIET, "start")

# ---------------------------------------------------------------- (b) what one data switch does
body += f"<rect x='20' y='466' width='1360' height='580' rx='12' fill='#f8f9fa' stroke='#ddd'/>"
body += text(40, 496, "2. Flip one data switch, 0111, and see which corners of the codeword change", 18, 700, anchor="start")

size = 230
# Left: the roles on the cube, with the echoes.
e, pts = draw_tess(80, 640, size, lambda c: COLOR[role[c]])
body += e
for f in watch:
    (x1, y1), (x2, y2) = pts[7], pts[f]
    body += f"<path d='M{x1:.1f},{y1:.1f} Q{(x1 + x2) / 2 + 40:.1f},{(y1 + y2) / 2 + 60:.1f} {x2:.1f},{y2:.1f}' fill='none' stroke='{DYN}' stroke-width='2.4' stroke-dasharray='5 4' marker-end='url(#arrow)'/>"
body += text(215, 950, "The register on the cube", 15, 700)
body += text(215, 972, "0111 is copied into 1001, 1010 and 1100:", 13, 400, QUIET)
body += text(215, 990, "not neighbours, just the next steps in order", 13, 400, QUIET)

# Middle: RM.
rm = lit_corners([7])
e, _ = draw_tess(530, 640, size, lambda c: LIT if c in rm else "white", lambda c: "#bbb" if c not in rm else None)
body += e
body += text(665, 950, "RM: switch 0111 alone", 15, 700)
body += text(665, 972, "lights the flat 3-cube inside 0111:", 13, 400, QUIET)
body += text(665, 990, "8 corners, the whole inner cube", 13, 400, QUIET)

# Right: PAC.
up = [s for s in range(N) if s == 7 or any(s - j == 7 for j in TAPS)]
pac = lit_corners(up)
e, _ = draw_tess(980, 640, size, lambda c: LIT if c in pac else "white", lambda c: "#bbb" if c not in pac else None)
body += e
body += text(1115, 950, "PAC: the register also flips " + ", ".join(format(s, "04b") for s in up if s != 7), 15, 700)
body += text(1115, 972, f"their subcubes cancel into a twisted set: {len(pac)} corners,", 13, 400, QUIET)
body += text(1115, 990, f"{sum(c < 8 for c in pac)} on the inner cube and {sum(c >= 8 for c in pac)} on the outer one", 13, 400, QUIET)

body += text(40, 1024, "On the tesseract the twist cannot make anything lighter: every codeword of RM(1,4) already has 8 ones, the most possible for 16 corners and 5 data bits.", 14, 600, INK, "start")
body += text(40, 1042, "On the 7-cube it can: with taps 133, the list search finds only 3,120 lightest codewords (weight 16) instead of RM(3,7)'s 94,488.", 14, 400, QUIET, "start")

defs = (f"<defs><marker id='arrow' viewBox='0 0 10 10' refX='9' refY='5' markerWidth='7' markerHeight='7' orient='auto-start-reverse'>"
        f"<path d='M0,0 L10,5 L0,10 z' fill='{DYN}'/></marker>"
        f"<marker id='arrowb' viewBox='0 0 10 10' refX='9' refY='5' markerWidth='7' markerHeight='7' orient='auto-start-reverse'>"
        f"<path d='M0,0 L10,5 L0,10 z' fill='{DATA}'/></marker></defs>")
svg = (f"<svg xmlns='http://www.w3.org/2000/svg' width='{W}' height='{H}' viewBox='0 0 {W} {H}' "
       f"font-family=\"Calibri, 'Segoe UI', Arial, sans-serif\">{defs}<rect width='{W}' height='{H}' fill='white'/>{body}</svg>")
open("pac_cube.svg", "w").write(svg)
assert len(pac) == 8 and sorted(pac) == [0, 1, 3, 4, 6, 7, 10, 13]
print("ok")
