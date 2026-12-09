"""Rows v and u of PAC (taps 133) drawn on the tesseract, Part 2's convention:
names starting with 0 on the inner cube, names starting with 1 on the outer cube."""

W, H = 1400, 1370
SECRET, CHECK, COPY, INK, QUIET = "#4a8fdb", "#f2a541", "#2a9d4b", "#222", "#666"
N = 16
BACK = [2, 3, 5, 6]  # u[i] = v[i] ^ v[i-2] ^ v[i-3] ^ v[i-5] ^ v[i-6]
secrets = [v for v in range(N) if bin(v).count("1") >= 3]
name = {s: f"d{'₀₁₂₃₄'[k]}" for k, s in enumerate(secrets)}

# Row u as a set of secrets XORed together, per corner.
u = {}
for i in range(N):
    terms = set()
    for j in [0] + BACK:
        if i - j >= 0 and i - j in secrets:
            terms ^= {i - j}
    u[i] = terms


def show(terms):
    if not terms:
        return "0"
    return "⊕".join(name[s] for s in sorted(terms, reverse=True))


def kind_v(c):
    return "S" if c in secrets else "C"


def kind_u(c):
    if c in secrets:
        return "S"
    return "Y" if u[c] else "C"


FILL = {"S": SECRET, "C": CHECK, "Y": COPY}


def text(x, y, s, size=14, weight=400, color=INK, anchor="middle"):
    return f"<text x='{x:.1f}' y='{y:.1f}' font-size='{size}' font-weight='{weight}' fill='{color}' text-anchor='{anchor}'>{s}</text>"


def tess(c, ox, oy, size):
    """Right three digits as in Parts 1-3 (depth up-right, down, right); left digit 0 = inner cube."""
    dx, dy = 0.42 * size, -0.32 * size
    b2, b1, b0 = c >> 2 & 1, c >> 1 & 1, c & 1
    x, y = b0 * size + b2 * dx, b1 * size + b2 * dy
    cx, cy = (size + dx) / 2, (size + dy) / 2
    if not c >> 3 & 1:
        x, y = cx + 0.34 * (x - cx), cy + 0.34 * (y - cy)
    return ox + x, oy + y


def draw(ox, oy, size, kind, label):
    out = ""
    pts = {c: tess(c, ox, oy, size) for c in range(N)}
    cx = sum(p[0] for p in pts.values()) / N
    cy = sum(p[1] for p in pts.values()) / N
    for a in range(N):
        for k in range(4):
            b = a ^ (1 << k)
            if a < b:
                (x1, y1), (x2, y2) = pts[a], pts[b]
                out += f"<line x1='{x1:.1f}' y1='{y1:.1f}' x2='{x2:.1f}' y2='{y2:.1f}' stroke='#d4d4d4' stroke-width='1.3'/>"
    for c, (x, y) in pts.items():
        outer = c >> 3 & 1
        r = 17 if outer else 11
        out += f"<circle cx='{x:.1f}' cy='{y:.1f}' r='{r}' fill='{FILL[kind(c)]}' stroke='white' stroke-width='1.5'/>"
        val = label(c)
        if outer:
            ux, uy = x - cx, y - cy
            norm = (ux * ux + uy * uy) ** 0.5 or 1
            tx, ty = x + ux / norm * 40, y + uy / norm * 34
            out += text(tx, ty - 2, val, 17, 700, INK)
            out += text(tx, ty + 15, format(c, "04b"), 11, 600, QUIET)
        else:
            out += text(x + 15, y + 1, val, 13, 700, INK, "start")
            out += text(x + 15, y + 14, format(c, "04b"), 9, 600, QUIET, "start")
    return out, pts


body = text(30, 44, "PAC on the tesseract: every secret is copied 2, 3, 5 and 6 corners further along", 26, 700, anchor="start")
body += text(30, 70, "Inner cube = names starting with 0, outer cube = names starting with 1 (as in Part 2). Corners are visited in number order, 0000 → 1111.", 15, 400, QUIET, "start")
lx = 30
for color, label in [(SECRET, "secret corner"), (CHECK, "check corner, stays 0"), (COPY, "check corner that now holds a copy of a secret")]:
    body += f"<circle cx='{lx + 8}' cy='96' r='8' fill='{color}'/>" + text(lx + 22, 101, label, 14, 600, INK, "start")
    lx += 50 + 7.8 * len(label)

# ------------------------------------------------------------ the stencil
body += f"<rect x='20' y='120' width='1360' height='150' rx='12' fill='#f8f9fa' stroke='#ddd'/>"
body += text(40, 150, "The rule: row u under a corner = row v above it ⊕ row v 2, 3, 5 and 6 corners back (in visiting order)", 18, 700, anchor="start")
SX, CW, SY = 330, 92, 178
for k, back in enumerate([6, 5, 4, 3, 2, 1, 0]):
    x = SX + k * CW
    on = back == 0 or back in BACK
    body += f"<rect x='{x}' y='{SY}' width='{CW - 10}' height='40' rx='6' fill='{'#ffffff' if on else '#eeeeee'}' stroke='{INK if on else '#cccccc'}' stroke-width='{2 if on else 1}'/>"
    body += text(x + (CW - 10) / 2, SY + 26, "this corner" if back == 0 else f"{back} back", 14, 700 if on else 400, INK if on else "#999")
    body += text(x + (CW - 10) / 2, SY + 62, "read ✓" if on else "skip", 13, 700 if on else 400, INK if on else "#999")
body += text(40, SY + 26, "visiting order →", 14, 600, QUIET, "start")
body += text(SX + 7 * CW + 20, SY + 26, "taps 1 0 1 1 0 1 1 = 133 octal (right-to-left)", 14, 600, QUIET, "start")

# ------------------------------------------------------------ the two tesseracts
size = 300
body += f"<rect x='20' y='288' width='670' height='680' rx='12' fill='#f8f9fa' stroke='#ddd'/>"
body += f"<rect x='710' y='288' width='670' height='680' rx='12' fill='#f8f9fa' stroke='#ddd'/>"
body += text(355, 320, "Row v: what Reed–Muller writes", 18, 700)
body += text(355, 344, "secrets on the five heaviest corners, 0 on the eleven checks", 14, 400, QUIET)
body += text(1045, 320, "Row u: after the register", 18, 700)
body += text(1045, 344, "what the sweep turns into the codeword", 14, 400, QUIET)

e, _ = draw(115, 490, size, kind_v, lambda c: name.get(c, "0"))
body += e
e, pts = draw(805, 490, size, kind_u, lambda c: show(u[c]))
body += e
def trim(ax, ay, bx, by, r):
    vx, vy = bx - ax, by - ay
    d = (vx * vx + vy * vy) ** 0.5
    return ax + vx / d * r, ay + vy / d * r


def arrow(pts, a, b, r_start, r_end, width=2.6):
    """Curved arrow from corner a to corner b, bent away from the cube's centre."""
    (x0, y0), (x1, y1) = pts[a], pts[b]
    ccx = sum(p[0] for p in pts.values()) / N
    ccy = sum(p[1] for p in pts.values()) / N
    mx, my = (x0 + x1) / 2, (y0 + y1) / 2
    dx, dy = x1 - x0, y1 - y0
    length = (dx * dx + dy * dy) ** 0.5
    px, py = -dy / length, dx / length
    if (mx + px - ccx) ** 2 + (my + py - ccy) ** 2 < (mx - px - ccx) ** 2 + (my - py - ccy) ** 2:
        px, py = -px, -py
    qx, qy = mx + px * 0.28 * length, my + py * 0.28 * length
    sx, sy = trim(x0, y0, qx, qy, r_start)
    ex, ey = trim(x1, y1, qx, qy, r_end)
    to_check = b not in secrets
    color = COPY if to_check else SECRET
    dash = "" if to_check else "stroke-dasharray='6 4'"
    return (f"<path d='M{sx:.1f},{sy:.1f} Q{qx:.1f},{qy:.1f} {ex:.1f},{ey:.1f}' fill='none' stroke='{color}' "
            f"stroke-width='{width}' {dash} marker-end='url(#{'g' if to_check else 'b'})'/>")


def lands(s):
    """Corners that receive a copy of the secret at s, and the copies that fall past the last corner."""
    inside = [s + j for j in BACK if s + j < N]
    past = [j for j in BACK if s + j >= N]
    return inside, past


# Every copy, on the row-u tesseract.
for s in secrets:
    for c in lands(s)[0]:
        r_start = 13 if s < 8 else 19
        body += arrow(pts, s, c, r_start, 21)

notes = [
    "d₀ (0111) → checks 1001, 1010, 1100 (green) and secret 1101 (dashed)",
    "d₁ (1011) → secrets 1101, 1110  ·  d₂ (1101) → secret 1111  ·  d₃, d₄: no corners left",
    "Check 1000 looks back at 0110, 0101, 0011, 0010: all checks, so it stays 0.",
    "Copies that land on secrets only mix them; the decoder knows the rule and un-mixes them.",
]
for k, line in enumerate(notes):
    body += text(1045, 880 + 22 * k, line, 13, 600 if k < 2 else 400, INK if k < 2 else QUIET)
lnotes = [
    "In Reed–Muller every check corner promises 0,",
    "so none of them mentions any particular secret.",
]
for k, line in enumerate(lnotes):
    body += text(355, 902 + 22 * k, line, 13, 400, QUIET)

# ------------------------------------------------------------ one secret at a time
body += text(40, 1010, "The register one secret at a time: each secret is copied 2, 3, 5 and 6 visits later, if there are corners left", 18, 700, anchor="start")
for k, s in enumerate(secrets):
    px0 = 20 + k * 274
    body += f"<rect x='{px0}' y='1026' width='264' height='330' rx='12' fill='#f8f9fa' stroke='#ddd'/>"
    body += text(px0 + 132, 1054, f"{name[s]} at {s:04b} (visit {s})", 15, 700)
    inside, past = lands(s)
    mpts = {c: tess(c, px0 + 48, 1130, 140) for c in range(N)}
    for a in range(N):
        for bit in range(4):
            b = a ^ (1 << bit)
            if a < b:
                (x1, y1), (x2, y2) = mpts[a], mpts[b]
                body += f"<line x1='{x1:.1f}' y1='{y1:.1f}' x2='{x2:.1f}' y2='{y2:.1f}' stroke='#e2e2e2' stroke-width='1'/>"
    for c, (x, y) in mpts.items():
        on = c == s or c in inside
        r = (9 if c >> 3 & 1 else 6) + (2 if on else 0)
        op = 1 if on else 0.25
        body += f"<circle cx='{x:.1f}' cy='{y:.1f}' r='{r}' fill='{FILL[kind_u(c)]}' fill-opacity='{op}' stroke='{INK if c == s else 'white'}' stroke-width='{2 if c == s else 1}'/>"
        if on:
            body += text(x, y - r - 5, f"{c:04b}", 10, 700, INK)
    for c in inside:
        body += arrow(mpts, s, c, 9 if s < 8 else 12, 13, 2)
    hits = ", ".join(f"{c:04b}" for c in inside) or "nowhere"
    body += text(px0 + 132, 1300, f"lands on: {hits}", 12, 600, INK)
    if inside:
        body += text(px0 + 132, 1318, "(" + ", ".join(f"+{c - s}" for c in inside) + " visits later)", 12, 400, INK)
    body += text(px0 + 132, 1338, ("past the last corner: +" + ", +".join(map(str, past))) if past else "all four copies land", 12, 400, QUIET)

defs = ("<defs>"
        f"<marker id='g' viewBox='0 0 10 10' refX='9' refY='5' markerWidth='6' markerHeight='6' orient='auto-start-reverse'><path d='M0,0 L10,5 L0,10 z' fill='{COPY}'/></marker>"
        f"<marker id='b' viewBox='0 0 10 10' refX='9' refY='5' markerWidth='6' markerHeight='6' orient='auto-start-reverse'><path d='M0,0 L10,5 L0,10 z' fill='{SECRET}'/></marker>"
        "</defs>")
svg = (f"<svg xmlns='http://www.w3.org/2000/svg' width='{W}' height='{H}' viewBox='0 0 {W} {H}' "
       f"font-family=\"Calibri, 'Segoe UI', Arial, sans-serif\">{defs}<rect width='{W}' height='{H}' fill='white'/>{body}</svg>")
open("pac_rows.svg", "w").write(svg)
assert show(u[13]) == "d₂⊕d₁⊕d₀" and show(u[14]) == "d₃⊕d₁" and show(u[15]) == "d₄⊕d₂"
assert [c for c in range(N) if c not in secrets and u[c]] == [9, 10, 12]
print("ok")
