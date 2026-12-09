"""Rows v and u of a shift register on Part 1's 3-cube, CubeCode(3, 1): 7 seats, corner 000 unused.
Main panels: the 1-step register u[i] = v[i] ^ v[i-1]. Last panel: PAC's real taps (133)."""

W, H = 1400, 1250
SECRET, CHECK, COPY, INK, QUIET = "#4a8fdb", "#f2a541", "#2a9d4b", "#222", "#666"
N = 8
ONE_STEP = [1]            # u[i] = v[i] ^ v[i-1]
PAC = [2, 3, 5, 6]        # u[i] = v[i] ^ v[i-2] ^ v[i-3] ^ v[i-5] ^ v[i-6]
secrets = [3, 5, 6, 7]    # 011, 101, 110, 111
name = {s: f"d{'₀₁₂₃'[k]}" for k, s in enumerate(secrets)}


def row_u(back):
    u = {}
    for i in range(N):
        terms = set()
        for j in [0] + back:
            if i - j >= 0 and i - j in secrets:
                terms ^= {i - j}
        u[i] = terms
    return u


def show(terms):
    return "⊕".join(name[s] for s in sorted(terms, reverse=True)) if terms else "0"


def kind(c, u=None):
    if c == 0:
        return "E"
    if c in secrets:
        return "S"
    return "Y" if u is not None and u[c] else "C"


FILL = {"S": SECRET, "C": CHECK, "Y": COPY, "E": "white"}


def text(x, y, s, size=14, weight=400, color=INK, anchor="middle"):
    return f"<text x='{x:.1f}' y='{y:.1f}' font-size='{size}' font-weight='{weight}' fill='{color}' text-anchor='{anchor}'>{s}</text>"


def cube3(c, ox, oy, size):
    """Parts 1-3 orientation: left digit = depth (back face up-right), middle = down, right = right."""
    b2, b1, b0 = c >> 2 & 1, c >> 1 & 1, c & 1
    return ox + b0 * size + b2 * 0.5 * size, oy + b1 * size - b2 * 0.38 * size


def circle(x, y, r, k, opacity=1, ring=None):
    if k == "E":
        return f"<circle cx='{x:.1f}' cy='{y:.1f}' r='{r}' fill='white' fill-opacity='{opacity}' stroke='#aaa' stroke-dasharray='3 3'/>"
    stroke = f"stroke='{ring}' stroke-width='2.5'" if ring else "stroke='white' stroke-width='1.5'"
    return f"<circle cx='{x:.1f}' cy='{y:.1f}' r='{r}' fill='{FILL[k]}' fill-opacity='{opacity}' {stroke}/>"


def edges(pts, color="#d4d4d4"):
    out = ""
    for a in range(N):
        for k in range(3):
            b = a ^ (1 << k)
            if a < b:
                (x1, y1), (x2, y2) = pts[a], pts[b]
                dash = "stroke-dasharray='4 4'" if a == 0 else ""
                out += f"<line x1='{x1:.1f}' y1='{y1:.1f}' x2='{x2:.1f}' y2='{y2:.1f}' stroke='{color}' stroke-width='1.4' {dash}/>"
    return out


def label_pos(pts, c, dist):
    cx = sum(p[0] for p in pts.values()) / N
    cy = sum(p[1] for p in pts.values()) / N
    x, y = pts[c]
    ux, uy = x - cx, y - cy
    norm = (ux * ux + uy * uy) ** 0.5 or 1
    return x + ux / norm * dist, y + uy / norm * dist * 0.85


def draw(ox, oy, size, kind_of, label):
    pts = {c: cube3(c, ox, oy, size) for c in range(N)}
    out = edges(pts)
    for c, (x, y) in pts.items():
        out += circle(x, y, 20, kind_of(c))
        tx, ty = label_pos(pts, c, 50)
        out += text(tx, ty - 2, label(c), 18, 700, INK if c else "#999")
        out += text(tx, ty + 16, format(c, "03b"), 12, 600, QUIET)
    return out, pts


def trim(ax, ay, bx, by, r):
    vx, vy = bx - ax, by - ay
    d = (vx * vx + vy * vy) ** 0.5
    return ax + vx / d * r, ay + vy / d * r


def arrow(pts, a, b, r, width=2.8, bend=0.3):
    (x0, y0), (x1, y1) = pts[a], pts[b]
    cx = sum(p[0] for p in pts.values()) / N
    cy = sum(p[1] for p in pts.values()) / N
    mx, my = (x0 + x1) / 2, (y0 + y1) / 2
    dx, dy = x1 - x0, y1 - y0
    length = (dx * dx + dy * dy) ** 0.5
    px, py = -dy / length, dx / length
    if (mx + px - cx) ** 2 + (my + py - cy) ** 2 < (mx - px - cx) ** 2 + (my - py - cy) ** 2:
        px, py = -px, -py
    qx, qy = mx + px * bend * length, my + py * bend * length
    sx, sy = trim(x0, y0, qx, qy, r)
    ex, ey = trim(x1, y1, qx, qy, r + 4)
    to_check = b not in secrets
    color = COPY if to_check else SECRET
    dash = "" if to_check else "stroke-dasharray='6 4'"
    return (f"<path d='M{sx:.1f},{sy:.1f} Q{qx:.1f},{qy:.1f} {ex:.1f},{ey:.1f}' fill='none' stroke='{color}' "
            f"stroke-width='{width}' {dash} marker-end='url(#{'g' if to_check else 'b'})'/>")


def lands(s, back):
    return [s + j for j in back if s + j < N], [j for j in back if s + j >= N]


u1 = row_u(ONE_STEP)
u133 = row_u(PAC)

body = text(30, 44, "A shift register on the 3-cube: every secret is copied one corner further along", 26, 700, anchor="start")
body += text(30, 70, "Part 1's cube, CubeCode(3, 1): 7 seats, corner 000 unused. Corners are visited in number order, 000 → 111. Register: u[i] = v[i] ⊕ v[i−1].", 15, 400, QUIET, "start")
lx = 30
for color, lab in [(SECRET, "secret corner"), (CHECK, "check corner, stays 0"), (COPY, "check corner that now holds a copy of a secret")]:
    body += f"<circle cx='{lx + 8}' cy='96' r='8' fill='{color}'/>" + text(lx + 22, 101, lab, 14, 600, INK, "start")
    lx += 50 + 7.8 * len(lab)

# ------------------------------------------------------------ the stencil
body += f"<rect x='20' y='120' width='1360' height='120' rx='12' fill='#f8f9fa' stroke='#ddd'/>"
body += text(40, 150, "The rule: row u under a corner = row v above it ⊕ row v one corner back (in visiting order)", 18, 700, anchor="start")
SX, CW, SY = 520, 120, 172
for k, back in enumerate([1, 0]):
    x = SX + k * CW
    body += f"<rect x='{x}' y='{SY}' width='{CW - 12}' height='40' rx='6' fill='#ffffff' stroke='{INK}' stroke-width='2'/>"
    body += text(x + (CW - 12) / 2, SY + 26, "this corner" if back == 0 else "1 back", 14, 700)
body += text(SX - 30, SY + 26, "visiting order →", 14, 600, QUIET, "end")
body += text(SX + 2 * CW + 10, SY + 26, "taps 1 1", 14, 600, QUIET, "start")

# ------------------------------------------------------------ the two cubes
size = 225
body += f"<rect x='20' y='258' width='670' height='600' rx='12' fill='#f8f9fa' stroke='#ddd'/>"
body += f"<rect x='710' y='258' width='670' height='600' rx='12' fill='#f8f9fa' stroke='#ddd'/>"
body += text(355, 290, "Row v: what Reed–Muller (Hamming) writes", 18, 700)
body += text(355, 314, "secrets on the four corners with two or three 1s, 0 on the three checks", 14, 400, QUIET)
body += text(1045, 290, "Row u: after the register", 18, 700)
body += text(1045, 314, "what the sweep turns into the codeword", 14, 400, QUIET)

e, _ = draw(205, 472, size, kind, lambda c: "unused" if c == 0 else name.get(c, "0"))
body += e
e, pts = draw(895, 472, size, lambda c: kind(c, u1), lambda c: "unused" if c == 0 else show(u1[c]))
body += e
for s in secrets:
    for c in lands(s, ONE_STEP)[0]:
        body += arrow(pts, s, c, 22)
notes = [
    "d₀ (011) → check 100 (green): the back face's check now holds a copy of d₀",
    "d₁ (101) → secret 110 (dashed)  ·  d₂ (110) → secret 111 (dashed)  ·  d₃: no corners left",
    "Checks 001 and 010 look back at 000 and 001: nothing there, so they stay 0.",
]
for k, line in enumerate(notes):
    body += text(1045, 798 + 22 * k, line, 13, 600 if k < 2 else 400, INK if k < 2 else QUIET)
for k, line in enumerate(["In Reed–Muller every check corner promises 0,", "so none of them mentions any particular secret."]):
    body += text(355, 812 + 22 * k, line, 13, 400, QUIET)

# ------------------------------------------------------------ one secret at a time
body += text(40, 900, "The register one secret at a time (1 back), and the same cube with PAC's real taps (133)", 18, 700, anchor="start")
panels = [(s, ONE_STEP) for s in secrets] + [(None, PAC)]
for k, (s, back) in enumerate(panels):
    px0 = 20 + k * 274
    last = s is None
    body += f"<rect x='{px0}' y='916' width='264' height='320' rx='12' fill='{'#fff8ec' if last else '#f8f9fa'}' stroke='{'#e0c48a' if last else '#ddd'}'/>"
    body += text(px0 + 132, 944, "PAC's taps 133 on this cube" if last else f"{name[s]} at {s:03b} (visit {s})", 15, 700)
    mpts = {c: cube3(c, px0 + 62, 1030, 110) for c in range(N)}
    body += edges(mpts, "#e2e2e2")
    if last:
        u = u133
        for c, (x, y) in mpts.items():
            body += circle(x, y, 11, kind(c, u))
            tx, ty = label_pos(mpts, c, 30)
            body += text(tx, ty + 4, "" if c == 0 else show(u[c]), 11, 700, INK)
        for s2 in secrets:
            for c in lands(s2, PAC)[0]:
                body += arrow(mpts, s2, c, 12, 1.8, 0.35)
        body += text(px0 + 132, 1190, "secrets copy only into later secrets;", 12, 600, INK)
        body += text(px0 + 132, 1208, "check 100 looks back at 010 and 001 (checks)", 12, 400, QUIET)
        body += text(px0 + 132, 1226, "so no check gets a copy here", 12, 400, QUIET)
        continue
    inside, past = lands(s, back)
    for c, (x, y) in mpts.items():
        on = c == s or c in inside
        body += circle(x, y, 13 if on else 10, kind(c, u1), 1 if on else 0.25, INK if c == s else None)
        if on:
            tx, ty = label_pos(mpts, c, 30)
            body += text(tx, ty + 4, f"{c:03b}", 11, 700, INK)
    for c in inside:
        body += arrow(mpts, s, c, 14, 2.2)
    hits = ", ".join(f"{c:03b}" for c in inside) or "nowhere"
    body += text(px0 + 132, 1190, f"lands on: {hits}", 12, 600, INK)
    if inside:
        body += text(px0 + 132, 1208, "(+1 visit later)", 12, 400, INK)
    body += text(px0 + 132, 1226, "past the last corner: +1" if past else "", 12, 400, QUIET)

defs = ("<defs>"
        f"<marker id='g' viewBox='0 0 10 10' refX='9' refY='5' markerWidth='6' markerHeight='6' orient='auto-start-reverse'><path d='M0,0 L10,5 L0,10 z' fill='{COPY}'/></marker>"
        f"<marker id='b' viewBox='0 0 10 10' refX='9' refY='5' markerWidth='6' markerHeight='6' orient='auto-start-reverse'><path d='M0,0 L10,5 L0,10 z' fill='{SECRET}'/></marker>"
        "</defs>")
svg = (f"<svg xmlns='http://www.w3.org/2000/svg' width='{W}' height='{H}' viewBox='0 0 {W} {H}' "
       f"font-family=\"Calibri, 'Segoe UI', Arial, sans-serif\">{defs}<rect width='{W}' height='{H}' fill='white'/>{body}</svg>")
open("pac_rows3.svg", "w").write(svg)
assert [show(u1[c]) for c in range(1, N)] == ["0", "0", "d₀", "d₀", "d₁", "d₂⊕d₁", "d₃⊕d₂"]
assert [show(u133[c]) for c in range(1, N)] == ["0", "0", "d₀", "0", "d₁⊕d₀", "d₂⊕d₀", "d₃⊕d₁"]
print("ok")
