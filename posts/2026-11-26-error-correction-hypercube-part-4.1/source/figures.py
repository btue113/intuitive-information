"""Draws the static SVG figures for Part 4.1 (geometry without finite fields).
Matches the visual style, palette, and tesseract projection of Part 4's source/figures.py.
"""
import math
import os

PINK, RED, INK, GREY, OK = "#d63384", "#d9363e", "#222", "#666", "#2b8a3e"
COLORS = ["#1c7ed6", "#f08c00", "#2b8a3e", "#7048e8"]
FIVE = ["#1c7ed6", "#f08c00", "#2b8a3e", "#7048e8", "#c2255c"]
SEEDC = "#f08c00"
N, LINE = 15, [0, 4, 12, 13]
FONT = 'font-family="system-ui, sans-serif"'

RING = []
x = 1
for _ in range(N):
    RING.append(x)
    x <<= 1
    if x >> 4:
        x ^= 0b10011
POS_OF = {c: i for i, c in enumerate(RING)}
name = lambda c: format(c, "04b")
line = lambda l: [(l + d) % N for d in LINE]
LINES15 = [frozenset(RING[p] for p in line(l)) for l in range(N)]

# 4x4 grid matching Part 4's exact 15 lines:
# Columns X in Direction 0: 0000, 0001 (0), 0110 (5), 0111 (10)
# Rows    Y in Direction 1: 0000, 0010 (1), 1100 (6), 1110 (11)
X_AXIS = [0, RING[0], RING[5], RING[10]]
Y_AXIS = [0, RING[1], RING[6], RING[11]]
GRID = [[X_AXIS[i] ^ Y_AXIS[j] for i in range(4)] for j in range(4)]  # GRID[row j][col i]
CELL_OF = {GRID[j][i]: (i, j) for j in range(4) for i in range(4)}


def layout():
    pos = {}
    for c in range(16):
        o, d, v, h = (c >> 3) & 1, (c >> 2) & 1, (c >> 1) & 1, c & 1
        pos[c] = (560 * h + 297.5 * d, 560 * v - 92.3 * d) if o else \
                 (190.9 + 285.6 * h + 190.1 * d, 127.6 + 285.6 * v - 73.1 * d)
    return pos


XY = layout()
TW, TH = 1000, 800


def hull(points):
    cx = sum(p[0] for p in points) / len(points)
    cy = sum(p[1] for p in points) / len(points)
    return sorted(points, key=lambda p: math.atan2(p[1] - cy, p[0] - cx))


def tesseract(ox, oy, k, lines=(), fill=None, text=None, ring=None, names=True, r=22, dim=(), fs=1.0, lw=None,
              tcol=None, labels=None):
    fill, text, ring = fill or {}, text or {}, ring or {}
    P = {c: (ox + k * (XY[c][0] + 70), oy + k * (XY[c][1] + 160)) for c in range(16)}
    out = []
    for c in range(16):
        for j in range(4):
            b = c ^ (1 << j)
            if b > c:
                dash = ' stroke-dasharray="5 5"' if c == 0 else ""
                out.append(f'<line x1="{P[c][0]:.1f}" y1="{P[c][1]:.1f}" x2="{P[b][0]:.1f}" y2="{P[b][1]:.1f}" '
                           f'stroke="{GREY if c == 0 else PINK}" stroke-opacity="{0.35 if c == 0 else 0.3}" stroke-width="{max(1, 2 * k):.1f}"{dash}/>')
    for positions, colour in lines:
        pts = hull([P[RING[p]] for p in positions])
        d = " ".join(f"{px:.1f},{py:.1f}" for px, py in pts)
        out.append(f'<polygon points="{d}" fill="{colour}" fill-opacity="0.16" stroke="{colour}" '
                   f'stroke-width="{lw or max(2, 5 * k):.1f}" stroke-linejoin="round" stroke-linecap="round"/>')
    cx = sum(p[0] for p in P.values()) / 16
    cy = sum(p[1] for p in P.values()) / 16
    for c in range(16):
        px, py = P[c]
        rr = r * k
        if c == 0:
            out.append(f'<circle cx="{px:.1f}" cy="{py:.1f}" r="{rr:.1f}" fill="{fill.get(0, "#fff")}" stroke="{ring.get(0, GREY)}" '
                       f'stroke-opacity="0.85" stroke-width="{max(1.5, (5 if 0 in ring else 2) * k):.1f}" stroke-dasharray="4 4"/>')
            if 0 in text:
                out.append(f'<text x="{px:.1f}" y="{py:.1f}" dy="0.35em" text-anchor="middle" font-size="{18 * k * fs:.0f}" '
                           f'font-weight="700" fill="{(tcol or {}).get(0, INK)}">{text[0]}</text>')
        else:
            op = ' opacity="0.3"' if c in dim else ""
            out.append(f'<circle cx="{px:.1f}" cy="{py:.1f}" r="{rr:.1f}" fill="{fill.get(c, "#fff")}" '
                       f'stroke="{ring.get(c, PINK)}" stroke-width="{max(1.5, (6 if c in ring else 3) * k):.1f}"{op}/>')
            if c in text:
                out.append(f'<text x="{px:.1f}" y="{py:.1f}" dy="0.35em" text-anchor="middle" font-size="{20 * k * fs:.0f}" '
                           f'font-weight="700" fill="{(tcol or {}).get(c, INK)}">{text[c]}</text>')
        if names:
            dx, dy = px - cx, py - cy
            ln = math.hypot(dx, dy) or 1
            out.append(f'<text x="{px + dx / ln * (rr + 24 * k * fs):.1f}" y="{py + dy / ln * (rr + 15 * k * fs):.1f}" dy="0.35em" '
                       f'text-anchor="middle" font-size="{15 * k * fs:.0f}" fill="{GREY}">{(labels or {}).get(c, name(c))}</text>')
    return out


ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def save(path, w, h, body):
    full = os.path.join(ROOT, path)
    os.makedirs(os.path.dirname(full), exist_ok=True)
    open(full, "w").write(
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w:.0f} {h:.0f}" width="{w:.0f}" height="{h:.0f}" {FONT}>\n'
        f'<rect width="100%" height="100%" fill="#fff"/>\n' + "\n".join(body) + "\n</svg>\n")


def label(x, y, s, size=16, colour=GREY, anchor="middle", weight="400"):
    return f'<text x="{x:.1f}" y="{y:.1f}" text-anchor="{anchor}" font-size="{size}" font-weight="{weight}" fill="{colour}">{s}</text>'


# ---- figure 1: 4x4 grid and its 5 slopes (20 lines = 5 through 0000 + 15 checks) ----
def fig_grid_slopes():
    R_map = {0: 0, 1: 2, 2: 3, 3: 1}
    R2_map = {0: 0, 1: 3, 2: 1, 3: 2}
    families = [
        ("Columns: X = c", "lines 0, 5, 10", FIVE[1],
         [[(c, j) for j in range(4)] for c in range(4)]),
        ("Rows: Y = c", "lines 4, 9, 14", FIVE[0],
         [[(i, c) for i in range(4)] for c in range(4)]),
        ("Slope 1: Y = X ⊕ c", "lines 3, 8, 13", FIVE[2],
         [[(i, i ^ c) for i in range(4)] for c in range(4)]),
        ("Slope R: Y = R(X) ⊕ c", "lines 2, 7, 12", FIVE[3],
         [[(i, R_map[i] ^ c) for i in range(4)] for c in range(4)]),
        ("Slope R²: Y = R²(X) ⊕ c", "lines 1, 6, 11", FIVE[4],
         [[(i, R2_map[i] ^ c) for i in range(4)] for c in range(4)]),
    ]
    shades = [
        ["#999", "#1c7ed6", "#4dabf7", "#1864ab"],
        ["#999", "#f08c00", "#ffa94d", "#d9480f"],
        ["#999", "#2b8a3e", "#69db7c", "#087f5b"],
        ["#999", "#7048e8", "#b197fc", "#5f3dc4"],
        ["#999", "#c2255c", "#f783ac", "#a61e4d"],
    ]
    # Reorder shades to match family colour:
    fam_shades = [shades[1], shades[0], shades[2], shades[3], shades[4]]

    cell = 44
    pad_x, top_y = 26, 72
    pw = 3 * cell + 58
    body = []
    for idx, ((title, sub, base_col, groups), sh) in enumerate(zip(families, fam_shades)):
        ox = pad_x + idx * pw
        oy = top_y
        body.append(label(ox + 1.5 * cell, 24, title, 15, INK, weight="700"))
        body.append(label(ox + 1.5 * cell, 44, sub, 13, GREY))
        # faint grid
        for g in range(4):
            body.append(f'<line x1="{ox + g * cell}" y1="{oy}" x2="{ox + g * cell}" y2="{oy + 3 * cell}" stroke="#eee" stroke-width="1"/>')
            body.append(f'<line x1="{ox}" y1="{oy + g * cell}" x2="{ox + 3 * cell}" y2="{oy + g * cell}" stroke="#eee" stroke-width="1"/>')
        # draw the 4 parallel lines of this family
        for c_idx, pts in enumerate(groups):
            col = sh[c_idx]
            dash = ' stroke-dasharray="4 4" stroke-opacity="0.55"' if c_idx == 0 else ""
            sw = 2.0 if c_idx == 0 else 3.2
            coords = [(ox + i * cell, oy + j * cell) for i, j in pts]
            poly = " ".join(f"{x:.1f},{y:.1f}" for x, y in coords)
            body.append(f'<polyline points="{poly}" fill="none" stroke="{col}" stroke-width="{sw}" stroke-linecap="round" stroke-linejoin="round"{dash}/>')
        # draw corner circles
        cell_color = {}
        for c_idx, pts in enumerate(groups):
            for ij in pts:
                cell_color[ij] = sh[c_idx]
        for j in range(4):
            for i in range(4):
                cx, cy = ox + i * cell, oy + j * cell
                c_val = GRID[j][i]
                if c_val == 0:
                    body.append(f'<circle cx="{cx}" cy="{cy}" r="15" fill="#fff" stroke="#888" stroke-width="1.8" stroke-dasharray="3 3"/>')
                    body.append(label(cx, cy + 4, "0000", 9.5, GREY))
                else:
                    col = cell_color[(i, j)]
                    is_orig_line = (i, j) in groups[0]
                    fill = "#fff" if is_orig_line else col
                    tcol = GREY if is_orig_line else "#fff"
                    stroke = "#aaa" if is_orig_line else col
                    body.append(f'<circle cx="{cx}" cy="{cy}" r="15" fill="{fill}" stroke="{stroke}" stroke-width="2"/>')
                    body.append(f'<text x="{cx}" y="{cy}" dy="0.35em" text-anchor="middle" font-size="9.5" font-weight="700" fill="{tcol}">{name(c_val)}</text>')
    body.append(label((pad_x * 2 + 5 * pw - 58) / 2, top_y + 3 * cell + 34,
                      "Dashed grey: the 1 line through 0000 (not a check). Coloured: the 3 parallel check lines of that slope.", 13.5, GREY))
    save("figures/grid_slopes.svg", pad_x * 2 + 5 * pw - 32, top_y + 3 * cell + 52, body)


# ---- figure 2: why beads 5 apart XOR to 0000 (fixed-point proof) ----
def fig_ring_fixed_point():
    cx, cy, R = 250, 268, 158
    at = lambda i, rr: (cx + rr * math.sin(2 * math.pi * i / N), cy - rr * math.cos(2 * math.pi * i / N))
    body = [f'<circle cx="{cx}" cy="{cy}" r="{R}" fill="none" stroke="{PINK}" stroke-opacity="0.28" stroke-width="3"/>']
    tri = [0, 5, 10]
    pts = [at(i, R) for i in tri]
    body.append(f'<polygon points="{" ".join(f"{a:.1f},{b:.1f}" for a, b in pts)}" fill="{FIVE[0]}" fill-opacity="0.12" '
                f'stroke="{FIVE[0]}" stroke-width="3" stroke-linejoin="round"/>')
    # curved +5 arrows outside the ring
    body.append(f'<defs><marker id="arr" viewBox="0 0 10 10" refX="7" refY="5" markerWidth="6" markerHeight="6" orient="auto-start-reverse">'
                f'<path d="M 0 1 L 10 5 L 0 9 z" fill="{FIVE[0]}"/></marker></defs>')
    for a_i, b_i, lab_i in [(0, 5, 2.5), (5, 10, 7.5), (10, 0, 12.5)]:
        th1 = 2 * math.pi * (a_i + 0.35) / N
        th2 = 2 * math.pi * (b_i - 0.35) / N
        r_arc = R + 68
        x1, y1 = cx + r_arc * math.sin(th1), cy - r_arc * math.cos(th1)
        x2, y2 = cx + r_arc * math.sin(th2), cy - r_arc * math.cos(th2)
        body.append(f'<path d="M {x1:.1f},{y1:.1f} A {r_arc},{r_arc} 0 0,1 {x2:.1f},{y2:.1f}" '
                    f'fill="none" stroke="{FIVE[0]}" stroke-width="2.2" stroke-dasharray="5 3" marker-end="url(#arr)"/>')
        lx, ly = at(lab_i, r_arc + 16)
        body.append(label(lx, ly + 5, "+5", 13, FIVE[0], weight="700"))

    for i in range(N):
        px, py = at(i, R)
        hit = i in tri
        body.append(f'<circle cx="{px:.1f}" cy="{py:.1f}" r="17" fill="{FIVE[0] if hit else "#fff"}" '
                    f'stroke="{FIVE[0] if hit else PINK}" stroke-width="3"/>')
        body.append(f'<text x="{px:.1f}" y="{py:.1f}" dy="0.35em" text-anchor="middle" font-size="15" font-weight="700" '
                    f'fill="{"#fff" if hit else INK}">{i}</text>')
        lx, ly = at(i, R + 40)
        body.append(f'<text x="{lx:.1f}" y="{ly:.1f}" dy="0.35em" text-anchor="middle" font-size="13.5" '
                    f'fill="{FIVE[0] if hit else GREY}" font-weight="{"700" if hit else "400"}">{name(RING[i])}</text>')

    body.append(label(cx, 24, "Move 5 beads: {0, 5, 10} lands on {5, 10, 0}", 18, INK, weight="700"))
    body.append(label(cx, 46, "so their XOR s = 0001 ⊕ 0110 ⊕ 0111 does not move", 15, GREY))

    # Right panel: tesseract where 0000 is highlighted as the ONLY fixed corner
    k = 0.5
    ox = 530
    body += tesseract(
        ox, 56, k,
        lines=[([0, 5, 10], FIVE[0])],
        fill={0: "#e6f4ea", RING[0]: "#d0ebff", RING[5]: "#d0ebff", RING[10]: "#d0ebff"},
        ring={0: OK, RING[0]: FIVE[0], RING[5]: FIVE[0], RING[10]: FIVE[0]},
        text={0: "s"},
        tcol={0: OK},
        dim=[RING[i] for i in range(N) if i not in tri],
        r=32, fs=1.85, lw=3.5
    )
    body.append(label(ox + TW * k / 2, 24, "Only 0000 stays put when the ring turns", 18, INK, weight="700"))
    body.append(label(ox + TW * k / 2, 46, "every bead moves +5 places, so s must be 0000", 15, GREY))
    save("figures/ring_fixed_point.svg", ox + TW * k + 30, 515, body)


# ---- figure 3: Part 1's Hamming cube 1*** = two parallel check lines (line 9 + line 14) ----
def fig_cubes_from_lines():
    body = []
    # Left panel: 4x4 grid showing top half 0*** vs bottom half 1*** = line 9 + line 14
    ox, oy, cell = 75, 95, 76
    body.append(label(ox + 1.5 * cell, 26, "On the 4 × 4 grid: bottom half is 1***", 18, INK, weight="700"))
    body.append(label(ox + 1.5 * cell, 48, "tiled by two parallel check lines: row 2 (line 9) and row 3 (line 14)", 15, GREY))
    # Shading behind bottom half
    body.append(f'<rect x="{ox - 28}" y="{oy + 1.55 * cell}" width="{3 * cell + 56}" height="{1.9 * cell}" rx="12" '
                f'fill="#fff4e6" stroke="#ffd8a8" stroke-width="1.5"/>')
    for g in range(4):
        body.append(f'<line x1="{ox + g * cell}" y1="{oy}" x2="{ox + g * cell}" y2="{oy + 3 * cell}" stroke="#eee" stroke-width="1.5"/>')
        body.append(f'<line x1="{ox}" y1="{oy + g * cell}" x2="{ox + 3 * cell}" y2="{oy + g * cell}" stroke="#eee" stroke-width="1.5"/>')
    # Draw row 2 (line 9) and row 3 (line 14)
    for row_j, col, l_name in [(2, COLORS[0], "line 9 (even)"), (3, COLORS[2], "line 14 (even)")]:
        y = oy + row_j * cell
        body.append(f'<line x1="{ox}" y1="{y}" x2="{ox + 3 * cell}" y2="{y}" stroke="{col}" stroke-width="5" stroke-linecap="round"/>')
        body.append(label(ox + 3 * cell + 36, y + 5, l_name, 14, col, anchor="start", weight="700"))
    body.append(label(ox - 36, oy + 0.5 * cell + 5, "0***", 15, GREY, anchor="end", weight="700"))
    body.append(label(ox - 36, oy + 2.5 * cell + 5, "1***", 15, INK, anchor="end", weight="700"))

    for j in range(4):
        for i in range(4):
            cx, cy = ox + i * cell, oy + j * cell
            c_val = GRID[j][i]
            if c_val == 0:
                body.append(f'<circle cx="{cx}" cy="{cy}" r="22" fill="#fff" stroke="#888" stroke-width="2" stroke-dasharray="4 4"/>')
                body.append(label(cx, cy + 5, "0000", 13, GREY))
            else:
                col = COLORS[0] if j == 2 else (COLORS[2] if j == 3 else "#ccc")
                fill = col if j >= 2 else "#fff"
                tcol = "#fff" if j >= 2 else GREY
                body.append(f'<circle cx="{cx}" cy="{cy}" r="22" fill="{fill}" stroke="{col}" stroke-width="2.5"/>')
                body.append(f'<text x="{cx}" y="{cy}" dy="0.35em" text-anchor="middle" font-size="13" font-weight="700" fill="{tcol}">{name(c_val)}</text>')

    # Right panel: same two lines tiling 1*** on the tesseract
    k = 0.5
    tx = 490
    l9, l14 = line(9), line(14)
    fills = {RING[p]: COLORS[0] for p in l9}
    fills.update({RING[p]: COLORS[2] for p in l14})
    tcols = {c: "#fff" for c in fills}
    body += tesseract(
        tx, 56, k,
        lines=[(l9, COLORS[0]), (l14, COLORS[2])],
        fill=fills,
        ring={c: col for c, col in fills.items()},
        dim=[c for c in range(1, 8)],
        r=32, fs=1.85, lw=4.5
    )
    body.append(label(tx + TW * k / 2, 26, "On the tesseract: 1*** = line 9 ⊕ line 14", 18, INK, weight="700"))
    body.append(label(tx + TW * k / 2, 48, "even ⊕ even = even, so Part 1's cube check comes for free", 15, GREY))
    save("figures/cubes_from_lines.svg", tx + TW * k + 30, 480, body)


# ---- figure 4: the seed + 0000 is a 6-point oval (no 3 on a line -> 0 or 2 per check line) ----
def fig_oval_seed():
    seed_pos = [0, 4, 6, 7, 8]
    seed_corners = {RING[p] for p in seed_pos}
    body = []
    ox, oy, cell = 75, 98, 76
    body.append(label(ox + 1.5 * cell, 26, "0000 + the 5 seed corners = a 6-dot oval", 18, INK, weight="700"))
    body.append(label(ox + 1.5 * cell, 48, "each of the 5 lines through 0000 holds 1 seed corner; no line holds 3", 15, GREY))

    for g in range(4):
        body.append(f'<line x1="{ox + g * cell}" y1="{oy}" x2="{ox + g * cell}" y2="{oy + 3 * cell}" stroke="#eee" stroke-width="1.5"/>')
        body.append(f'<line x1="{ox}" y1="{oy + g * cell}" x2="{ox + 3 * cell}" y2="{oy + g * cell}" stroke="#eee" stroke-width="1.5"/>')

    # Draw the 5 origin lines in the 5 direction colours (each connects 0000 to exactly one seed corner!)
    R_map = {0: 0, 1: 2, 2: 3, 3: 1}
    R2_map = {0: 0, 1: 3, 2: 1, 3: 2}
    orig_lines = [
        ([(i, 0) for i in range(4)], FIVE[0]),          # row 0 -> hits 0001
        ([(0, j) for j in range(4)], FIVE[1]),          # col 0 -> hits 1100
        ([(i, i) for i in range(4)], FIVE[2]),          # slope 1 -> hits 0011
        ([(i, R_map[i]) for i in range(4)], FIVE[3]),   # slope R -> hits 1011
        ([(i, R2_map[i]) for i in range(4)], FIVE[4]),  # slope R^2 -> hits 0101
    ]
    for pts, col in orig_lines:
        poly = " ".join(f"{ox + i * cell:.1f},{oy + j * cell:.1f}" for i, j in pts)
        body.append(f'<polyline points="{poly}" fill="none" stroke="{col}" stroke-width="2.6" stroke-opacity="0.55" stroke-dasharray="5 4"/>')

    for j in range(4):
        for i in range(4):
            cx, cy = ox + i * cell, oy + j * cell
            c_val = GRID[j][i]
            if c_val == 0:
                body.append(f'<circle cx="{cx}" cy="{cy}" r="23" fill="#fff8e6" stroke="{SEEDC}" stroke-width="3" stroke-dasharray="5 3"/>')
                body.append(label(cx, cy + 5, "0000", 13, SEEDC, weight="700"))
            elif c_val in seed_corners:
                body.append(f'<circle cx="{cx}" cy="{cy}" r="23" fill="{SEEDC}" stroke="{INK}" stroke-width="2.5"/>')
                body.append(f'<text x="{cx}" y="{cy}" dy="0.35em" text-anchor="middle" font-size="13" font-weight="700" fill="#fff">{name(c_val)}</text>')
            else:
                body.append(f'<circle cx="{cx}" cy="{cy}" r="18" fill="#fff" stroke="#ddd" stroke-width="1.8"/>')
                body.append(label(cx, cy + 4, name(c_val), 11.5, "#bbb"))

    # Right panel: tesseract with the 5 seed corners marked and 0000 erased
    k = 0.5
    tx = 490
    fills = {c: SEEDC for c in seed_corners}
    body += tesseract(
        tx, 56, k,
        fill=fills,
        ring={c: INK for c in seed_corners},
        text={c: "1" for c in seed_corners},
        tcol={c: "#fff" for c in seed_corners},
        dim=[c for c in range(1, 16) if c not in seed_corners],
        r=32, fs=1.85
    )
    body.append(label(tx + TW * k / 2, 26, "Erase 0000: 5 ones left on the tesseract", 18, INK, weight="700"))
    body.append(label(tx + TW * k / 2, 48, "every check line meets the oval in 0 or 2 corners — always even", 15, GREY))
    save("figures/oval_seed.svg", tx + TW * k + 30, 480, body)


if __name__ == "__main__":
    fig_grid_slopes()
    fig_ring_fixed_point()
    fig_cubes_from_lines()
    fig_oval_seed()
    print("Generated 4 SVGs successfully.")
