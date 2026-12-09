"""Part 4 figures: soft list decoding on the hypercube.

Generates SVGs in this folder:
  1. soft_3bit.svg        (1240 x 540)
  2. cube_7bit_errors.svg (1240 x 620)
  3. cube_fold_tree.svg   (1240 x 680)
  4. scl_tree_walk.svg    (1240 x 640)
"""
import math

FONT = "Calibri, 'Segoe UI', Arial, sans-serif"
EDGE = "#d63384"
INK = "#222"
QUIET = "#666"
RED = "#d62828"
DATA = "#1f6fd1"
DATA_C = "#5b9bf0"
P1_C = "#f5b700"
FAIL_C = "#f28b8b"
OK_C = "#7fd08f"
SWEEP_C = "#ff8c42"
GREEN_TEXT = "#1e7a39"
BG_SOFT = "#f8f9fa"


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


def note(x, y, s, **kw):
    kw.setdefault("size", 19)
    kw.setdefault("anchor", "start")
    return text(x, y, s, **kw)


def arrow(p, q, colour, width=4, shrink1=26, shrink2=28):
    (x1, y1), (x2, y2) = p, q
    dx, dy = x2 - x1, y2 - y1
    n = math.hypot(dx, dy) or 1.0
    ux, uy = dx / n, dy / n
    sx, sy = x1 + ux * shrink1, y1 + uy * shrink1
    ex, ey = x2 - ux * shrink2, y2 - uy * shrink2
    hx, hy = ex - ux * 13, ey - uy * 13
    px, py = -uy * 7, ux * 7
    return (
        f"<line x1='{sx:.1f}' y1='{sy:.1f}' x2='{hx:.1f}' y2='{hy:.1f}' "
        f"stroke='{colour}' stroke-width='{width}' stroke-linecap='round'/>"
        f"<polygon points='{ex:.1f},{ey:.1f} {hx + px:.1f},{hy + py:.1f} "
        f"{hx - px:.1f},{hy - py:.1f}' fill='{colour}'/>"
    )


def cube3_pos(c, ox, oy, size=240, dx=110, dy=-55):
    """3-cube corner c in 0..8: b2=back(1)/front(0), b1=bottom(1)/top(0), b0=right(1)/left(0)."""
    b2, b1, b0 = (c >> 2) & 1, (c >> 1) & 1, c & 1
    depth = b2  # as in Parts 1-3: front face is 0.. (depth 0), back face is 1.. (shifted up-right)
    x = ox + b0 * size + depth * dx
    y = oy + b1 * size + depth * dy
    return x, y


def draw_cube3(ox, oy, size=240, dx=110, dy=-55, labels=None, roles=None, rings=None,
               r=24, names=True, edges_hi=(), dim_dir=None):
    pos = {c: cube3_pos(c, ox, oy, size, dx, dy) for c in range(8)}
    cx = sum(p[0] for p in pos.values()) / 8
    cy = sum(p[1] for p in pos.values()) / 8
    out = []
    for a in range(8):
        for k in range(3):
            b = a ^ (1 << k)
            if a < b:
                dashed = (a == 0 or b == 0)
                col = "#ccc" if (dashed or (dim_dir is not None and k != dim_dir)) else EDGE
                sw = 1.4 if dashed else (3.0 if dim_dir == k else 2.0)
                dash = "stroke-dasharray='5 5'" if dashed else ""
                out.append(
                    f"<line x1='{pos[a][0]:.1f}' y1='{pos[a][1]:.1f}' "
                    f"x2='{pos[b][0]:.1f}' y2='{pos[b][1]:.1f}' "
                    f"stroke='{col}' stroke-width='{sw}' {dash}/>"
                )
    for a, b, col in edges_hi:
        out.append(
            f"<line x1='{pos[a][0]:.1f}' y1='{pos[a][1]:.1f}' "
            f"x2='{pos[b][0]:.1f}' y2='{pos[b][1]:.1f}' "
            f"stroke='{col}' stroke-width='6' stroke-linecap='round' stroke-opacity='0.85'/>"
        )
    for c in range(8):
        x, y = pos[c]
        if c == 0 and (labels is None or 0 not in labels):
            out.append(
                f"<circle cx='{x:.1f}' cy='{y:.1f}' r='{r}' fill='white' "
                f"stroke='#bbb' stroke-width='1.5' stroke-dasharray='4 4'/>"
            )
            if names:
                lx, ly = x - 34, y - 16
                out.append(text(lx, ly, "000", size=15, color="#999"))
            continue
        fill = (roles or {}).get(c, "white")
        ring = (rings or {}).get(c, EDGE if c != 0 else "#888")
        sw = 3.5 if ring != EDGE else 2.2
        out.append(
            f"<circle cx='{x:.1f}' cy='{y:.1f}' r='{r}' fill='{fill}' "
            f"stroke='{ring}' stroke-width='{sw}'/>"
        )
        if labels and c in labels:
            s = str(labels[c])
            fsize = 16 if len(s) >= 4 else 19
            out.append(text(x, y + 6, s, size=fsize, weight=700, color=INK))
        if names:
            vx, vy = x - cx, y - cy
            n = math.hypot(vx, vy) or 1.0
            lx, ly = x + vx / n * (r + 18), y + vy / n * (r + 16) + 5
            out.append(text(lx, ly, format(c, "03b"), size=15, color=QUIET, weight=600))
    return "".join(out), pos


# ==============================================================================
# 1. soft_3bit.svg: 2-cube (square) hard vs soft voting
# ==============================================================================
def make_soft_3bit():
    body = text(40, 48, "Two hesitant liars beat one confident truth-teller: CubeCode(2, 1)", size=27, weight=700, anchor="start")
    body += text(40, 78, "Sent all 1s (+1.0) on the 3-bit square. Corner 11 arrives rock-solid (+0.95); corners 10 and 01 barely cross zero (-0.05, -0.08).", size=17, color=QUIET, anchor="start")

    def draw_square(ox, oy, vals, sub, verdict, vcol, is_soft=False):
        s = 200
        pts = {0: (ox, oy), 1: (ox + s, oy), 2: (ox, oy + s), 3: (ox + s, oy + s)}
        g = []
        g.append(text(ox + s / 2, oy - 48, sub, size=21, weight=700))
        for a, b in [(0, 1), (0, 2), (1, 3), (2, 3)]:
            dashed = (a == 0 or b == 0)
            col = "#ccc" if dashed else EDGE
            dash = "stroke-dasharray='5 5'" if dashed else ""
            g.append(f"<line x1='{pts[a][0]}' y1='{pts[a][1]}' x2='{pts[b][0]}' y2='{pts[b][1]}' stroke='{col}' stroke-width='2.2' {dash}/>")
        for c in range(4):
            x, y = pts[c]
            if c == 0:
                g.append(f"<circle cx='{x}' cy='{y}' r='26' fill='white' stroke='#bbb' stroke-width='1.5' stroke-dasharray='4 4'/>")
                g.append(text(x - 38, y - 16, "00", size=15, color="#999"))
                continue
            val_str, fill, ring = vals[c]
            g.append(f"<circle cx='{x}' cy='{y}' r='28' fill='{fill}' stroke='{ring}' stroke-width='3'/>")
            g.append(text(x, y + 6, val_str, size=17 if len(val_str) > 2 else 21, weight=700))
            dx = -54 if (c & 1) == 0 else 54
            dy = -26 if (c >> 1) == 0 else 38
            role = "secret" if c == 3 else "parity"
            g.append(text(x + dx, y + dy, f"{c:02b} ({role})", size=14, color=QUIET, weight=600))
        g.append(f"<rect x='{ox - 62}' y='{oy + s + 55}' width='{s + 124}' height='56' rx='10' fill='{BG_SOFT}' stroke='{vcol}' stroke-width='2'/>")
        g.append(text(ox + s / 2, oy + s + 89, verdict, size=18, weight=700, color=vcol))
        return "".join(g)

    # Panel 1: Received on wire
    body += draw_square(
        110, 175,
        {3: ("+0.95", OK_C, GREEN_TEXT), 2: ("-0.05", FAIL_C, RED), 1: ("-0.08", FAIL_C, RED)},
        "1. Received voltages on wire",
        "11 shouts 1; 10 & 01 whisper 0",
        INK,
    )
    # Panel 2: Hard voting
    body += draw_square(
        520, 175,
        {3: ("1", OK_C, GREEN_TEXT), 2: ("0", FAIL_C, RED), 1: ("0", FAIL_C, RED)},
        "2. Hard voter (rounds sign first)",
        "Majority of (1, 0, 0) -> 0 (WRONG)",
        RED,
    )
    # Panel 3: Soft voting
    body += draw_square(
        930, 175,
        {3: ("+0.95", OK_C, GREEN_TEXT), 2: ("-0.05", "#fde2e2", EDGE), 1: ("-0.08", "#fde2e2", EDGE)},
        "3. Soft voter (sums confidences)",
        "+0.95 - 0.05 - 0.08 = +0.82 -> 1 (OK!)",
        GREEN_TEXT,
    )
    body += note(40, 505, "Rounding before voting gives a -0.05 whisper the exact same weight as a +0.95 shout. Soft decoding keeps the magnitudes.", size=18, color=QUIET)
    open("soft_3bit.svg", "w").write(svg(1240, 540, body))


# ==============================================================================
# 2. cube_7bit_errors.svg: 7-bit cube with 110 (+0.80) and 010 (+0.05)
# ==============================================================================
def make_cube_7bit_errors():
    body = text(40, 48, "Two errors on the 7-bit cube: two parity liars (001, 010) and one unsure secret (111)", size=27, weight=700, anchor="start")
    body += text(40, 78, "Everyone sent 0 (-0.90). Parity corners 001 and 010 crossed zero (+0.30, +0.10); secret corner 111 stayed right but only just (-0.30).", size=17, color=QUIET, anchor="start")

    wire_labels = {
        7: "-0.30", 6: "-0.90", 5: "-0.90", 3: "-0.90",
        4: "-0.90", 2: "+0.10", 1: "+0.30"
    }
    roles = {
        7: "#cfe0fb", 6: DATA_C, 5: DATA_C, 3: DATA_C,
        4: P1_C, 2: FAIL_C, 1: FAIL_C
    }
    rings = {1: RED, 2: RED, 7: SWEEP_C}
    c_svg, _ = draw_cube3(140, 210, size=250, dx=115, dy=-60, labels=wire_labels, roles=roles, rings=rings, r=28)
    body += c_svg

    # Right-side explanation card
    rx, ry = 620, 145
    body += f"<rect x='{rx}' y='{ry}' width='575' height='405' rx='12' fill='{BG_SOFT}' stroke='#ddd' stroke-width='1.5'/>"
    body += note(rx + 25, ry + 42, "Why level-by-level voting struggles here:", size=22, weight=700)
    body += note(rx + 25, ry + 84, "• Blue circles (011, 101, 110, 111): 4 secret corners (weight >= 2).", size=18, color=DATA)
    body += note(rx + 25, ry + 116, "• Yellow circles (001, 010, 100): 3 parity corners (weight 1).", size=18, color="#b37700")
    body += note(rx + 25, ry + 156, "1. Hard voting (decode):", size=19, weight=700, color=RED)
    body += note(rx + 45, ry + 186, "Sees two 1s (at 001 and 010). Since Hamming (7,4) can only", size=17)
    body += note(rx + 45, ry + 210, "correct 1 hard error, majority voting misdecodes the word.", size=17)

    body += note(rx + 25, ry + 252, "2. Weakest-link edge rule (box_plus):", size=19, weight=700, color=INK)
    body += note(rx + 45, ry + 282, "An edge check is only as reliable as its shakiest endpoint:", size=17)
    body += note(rx + 45, ry + 312, "box_plus(-0.90, +0.10) = +0.10   (whisper limits the edge!)", size=17, weight=700, color=SWEEP_C)

    body += note(rx + 25, ry + 354, "3. Why we need the tree:", size=19, weight=700, color=GREEN_TEXT)
    body += note(rx + 45, ry + 382, "Deciding corners one by one lets parity corners act as checkpoints.", size=17)

    body += note(40, 588, "Legend:  Red rings (001 = +0.30, 010 = +0.10) = flipped   |   Orange ring (111 = -0.30) = unsure   |   All other corners = -0.90 (clean 0)", size=17, color=QUIET)
    open("cube_7bit_errors.svg", "w").write(svg(1240, 620, body))


# ==============================================================================
# 3. cube_fold_tree.svg: Folding the 3-cube from 8 corners -> 4 -> 2 -> 1
# ==============================================================================
def make_cube_fold_tree():
    body = text(40, 48, "Part 3's edge sweep, run as a tree: folding the 3-cube in half", size=27, weight=700, anchor="start")
    body += text(40, 78, "Each split pairs the 0-half (front) with the 1-half (back) across one direction of edges. Numbers show the true path.", size=17, color=QUIET, anchor="start")

    # Left: 3-cube showing front face (0..) vs back face (1..) connected by depth edges
    body += text(235, 118, "Split 1: Front face (0..) vs. Back face (1..)", size=20, weight=700)
    wire_labels = {
        0: "0.00", 1: "+0.30", 2: "+0.10", 3: "-0.90",
        4: "-0.90", 5: "-0.90", 6: "-0.90", 7: "-0.30",
    }
    roles = {c: ("#e3f2fd" if (c & 4) == 0 else "#fff3cd") for c in range(8)}
    rings = {c: (DATA if (c & 4) == 0 else SWEEP_C) for c in range(8)}
    edges_hi = [(c, c | 4, SWEEP_C) for c in range(4)]
    c_svg, pos = draw_cube3(90, 232, size=205, dx=102, dy=-52, labels=wire_labels, roles=roles, rings=rings, r=24, edges_hi=edges_hi)
    body += c_svg
    body += text(235, 515, "Front face (000..011): step LEFT via box_plus", size=17, weight=700, color=DATA)
    body += text(235, 542, "Back face (100..111): step RIGHT by adding strengths", size=17, weight=700, color=SWEEP_C)

    # Right: Recursive tree diagram from 8 -> 4 -> 2 -> 1 with exact numbers
    tx, ty = 520, 115
    body += f"<rect x='{tx}' y='{ty}' width='680' height='465' rx='12' fill='{BG_SOFT}' stroke='#ddd' stroke-width='1.5'/>"
    body += text(tx + 340, ty + 32, "How the numbers flow down the recursion tree (true path)", size=20, weight=700)

    # Tree nodes: (x, y, title, sub_values, fill, stroke, width)
    nodes = {
        "root": (tx + 340, ty + 86, "Root (000..111)", "L0=[0, +.3, +.1, -.9]   L1=[-.9, -.9, -.9, -.3]", "#fff", INK, 430),
        "L": (tx + 170, ty + 206, "Front face 0.. (000..011)", "[0.00, +0.30, +0.10, -0.30]", "#e3f2fd", DATA, 260),
        "R": (tx + 510, ty + 206, "Back face 1.. (100..111)", "[-0.90, -0.60, -0.80, -1.20]", "#fff3cd", SWEEP_C, 260),
        "LL": (tx + 90, ty + 324, "00. (000,001)", "[0.00, +0.30]", "#e3f2fd", DATA, 140),
        "LR": (tx + 252, ty + 324, "01. (010,011)", "[+0.10, 0.00]", "#e3f2fd", DATA, 140),
        "RL": (tx + 428, ty + 324, "10. (100,101)", "[-0.80, -0.60]", "#fff3cd", SWEEP_C, 140),
        "RR": (tx + 590, ty + 324, "11. (110,111)", "[-1.70, -1.80]", "#fff3cd", SWEEP_C, 140),
    }
    edges = [
        ("root", "L", "1. Left: box_plus(L0, L1)", DATA, -92),
        ("root", "R", "3. Right: L1 + L0", SWEEP_C, 68),
        ("L", "LL", "box_plus", DATA, -42),
        ("L", "LR", "L1 + L0", DATA, 42),
        ("R", "RL", "box_plus", SWEEP_C, -42),
        ("R", "RR", "L1 + L0", SWEEP_C, 42),
    ]
    for u, v, lbl, col, off in edges:
        x1, y1 = nodes[u][0], nodes[u][1] + 24
        x2, y2 = nodes[v][0], nodes[v][1] - 24
        body += f"<line x1='{x1}' y1='{y1}' x2='{x2}' y2='{y2}' stroke='{col}' stroke-width='2.8'/>"
        mx, my = (x1 + x2) / 2 + off, (y1 + y2) / 2 - 2
        body += text(mx, my, lbl, size=14, weight=700, color=col)

    for k, (nx, ny, label, sub_v, fill, stroke, wbox) in nodes.items():
        body += f"<rect x='{nx - wbox/2}' y='{ny - 24}' width='{wbox}' height='48' rx='8' fill='{fill}' stroke='{stroke}' stroke-width='2.2'/>"
        body += text(nx, ny - 4, label, size=15, weight=700, color=INK)
        body += text(nx, ny + 16, sub_v, size=13.5, weight=700, color=stroke if stroke != INK else QUIET)

    # Leaves row at bottom of box with arriving leaf scores
    leaves = [
        ("000", "0.00"), ("001", "+0.30"), ("010", "0.00"), ("011", "+0.10"),
        ("100", "-0.60"), ("101", "-1.40"), ("110", "-1.70"), ("111", "-3.50"),
    ]
    for i, (lf, lscore) in enumerate(leaves):
        lx = tx + 55 + i * 81
        ly = ty + 422
        px = nodes[["LL", "LL", "LR", "LR", "RL", "RL", "RR", "RR"][i]][0]
        py = nodes[["LL", "LL", "LR", "LR", "RL", "RL", "RR", "RR"][i]][1] + 24
        body += f"<line x1='{px}' y1='{py}' x2='{lx}' y2='{ly - 22}' stroke='#aaa' stroke-width='1.6'/>"
        is_sec = bin(i).count("1") >= 2
        fill = DATA_C if is_sec else P1_C
        if i == 0:
            fill = "#eee"
        body += f"<rect x='{lx - 34}' y='{ly - 22}' width='68' height='44' rx='6' fill='{fill}' stroke='{INK}' stroke-width='1.5'/>"
        body += text(lx, ly - 4, lf, size=14, weight=700)
        sc_col = RED if lscore.startswith("+") else (QUIET if lscore == "0.00" else "#0d3b66" if is_sec else INK)
        body += text(lx, ly + 15, lscore, size=13.5, weight=700, color=sc_col)

    body += note(40, 615, "Why the order matters: by the time the walk steps into the Back face (100..111), every corner in the Front face (000..011)", size=18)
    body += note(40, 643, "has already been decided and stripped out—so every corner benefits from every corner decided before it.", size=18, weight=700, color=GREEN_TEXT)
    open("cube_fold_tree.svg", "w").write(svg(1240, 680, body))


# ==============================================================================
# 4. scl_tree_walk.svg: The 8-leaf walk (L = 2) showing how the bait 011 = 1 is caught at 100
# ==============================================================================
def make_scl_tree_walk():
    body = text(40, 48, "Checkpoints and forks: how the list catches the bait at 011", size=27, weight=700, anchor="start")
    body += text(40, 78, "Parity leaves (yellow) force switch = 0 and tax wrong paths; secret leaves (blue) fork into 0 and 1. List size L = 2.", size=17, color=QUIET, anchor="start")

    # Draw the 8 leaf columns left-to-right: (corner, role, score on true path, true-path penalty)
    leaves = [
        ("000", "Empty", "0.00", "0.00"),
        ("001", "Parity", "+0.30", "0.30"),
        ("010", "Parity", "0.00", "0.30"),
        ("011", "Secret!", "+0.10", "0.40"),
        ("100", "Parity!", "-0.60", "0.40"),
        ("101", "Secret", "-1.40", "0.40"),
        ("110", "Secret", "-1.70", "0.40"),
        ("111", "Secret", "-3.50", "0.40"),
    ]
    # Bait path (011 = 1) from leaf 3 on: (u, penalty, note)
    bait = {
        3: ("u = 1 (bait!)", "pen: 0.30", "leads at 011!"),
        4: ("forced 0", "pen: 0.90", "taxed +0.60!"),
        5: ("u = 0", "pen: 0.90", ""),
        6: ("u = 0", "pen: 0.90", ""),
        7: ("u = 0", "pen: 0.90", "loses"),
    }

    x0 = 155
    dx = 135
    # Column headers
    body += text(40, 135, "Corner:", size=17, weight=700, anchor="start")
    body += text(40, 168, "Role:", size=17, weight=700, anchor="start")
    body += text(40, 202, "Score:", size=17, weight=700, anchor="start")

    for i, (code, role, llr, p_true) in enumerate(leaves):
        cx = x0 + i * dx
        is_sec = "Secret" in role
        fill = "#eee" if i == 0 else (DATA_C if is_sec else P1_C)
        ring = RED if code in ("011", "100") else INK
        body += f"<rect x='{cx - 48}' y='110' width='96' height='36' rx='8' fill='{fill}' stroke='{ring}' stroke-width='2.2'/>"
        body += text(cx, 134, code, size=18, weight=700)
        body += text(cx, 168, role, size=15, weight=600, color=RED if "!" in role else QUIET)
        lcol = RED if llr.startswith("+") else (QUIET if llr == "0.00" else GREEN_TEXT)
        body += text(cx, 202, llr, size=17, weight=700, color=lcol)

    # Path tracks
    ty_true = 310
    ty_bait = 470
    body += note(40, ty_true - 40, "True path (all switches = 0):", size=19, weight=700, color=GREEN_TEXT)
    body += note(40, ty_bait - 4, "Bait path (011 = 1):", size=19, weight=700, color=RED)
    body += note(40, ty_bait + 22, "the only path a greedy L = 1 decoder keeps", size=15, weight=600, color=RED)

    for i in range(7):
        x1 = x0 + i * dx + 42
        x2 = x0 + (i + 1) * dx - 42
        body += arrow((x1 - 18, ty_true), (x2 + 18, ty_true), GREEN_TEXT, width=3.5, shrink1=18, shrink2=18)

    # Fork from 010 to the bait path at 011, then along the bait track
    body += arrow((x0 + 2 * dx + 20, ty_true + 20), (x0 + 3 * dx - 35, ty_bait - 10), RED, width=3.5, shrink1=10, shrink2=10)
    for i in range(3, 7):
        body += arrow((x0 + i * dx + 42 - 18, ty_bait), (x0 + (i + 1) * dx - 42 + 18, ty_bait), RED, width=3.5, shrink1=18, shrink2=18)

    for i, (code, role, llr, p_true) in enumerate(leaves):
        cx = x0 + i * dx
        # True path node: yellow at 011, where it falls behind
        t_fill = "#fff3cd" if i == 3 else "#e6f4ea"
        t_stroke = SWEEP_C if i == 3 else GREEN_TEXT
        body += f"<rect x='{cx - 52}' y='{ty_true - 24}' width='104' height='48' rx='8' fill='{t_fill}' stroke='{t_stroke}' stroke-width='2.5'/>"
        body += text(cx, ty_true - 3, "u = 0", size=15, weight=700, color=INK)
        body += text(cx, ty_true + 16, f"pen: {p_true}", size=14, weight=700, color=t_stroke)
    body += text(x0 + 7 * dx, ty_true + 46, "WINS", size=15, weight=700, color=GREEN_TEXT)

    for i, (u_str, pen_str, sub_str) in bait.items():
        cx = x0 + i * dx
        col = SWEEP_C if i == 3 else RED
        body += f"<rect x='{cx - 56}' y='{ty_bait - 28}' width='112' height='58' rx='8' fill='#fde2e2' stroke='{col}' stroke-width='2.5'/>"
        body += text(cx, ty_bait - 8, u_str, size=15, weight=700, color=RED)
        body += text(cx, ty_bait + 10, pen_str, size=14, weight=700, color=INK)
        if sub_str:
            body += text(cx, ty_bait + 25, sub_str, size=12, weight=600, color=col)
    body += text(x0 + 4 * dx, ty_bait + 52, "score +0.60", size=14, weight=700, color=RED)

    body += note(40, 575, "Why list size L >= 2 wins: at 011, the two lies make the bait path cheaper (0.30) than the true path (0.40). A greedy decoder (L = 1)", size=17)
    body += note(40, 602, "keeps only the bait. Keeping both alive for one more step lets parity checkpoint 100 tax the bait 0.60 and put the true path ahead for good.", size=17, weight=700, color=GREEN_TEXT)
    open("scl_tree_walk.svg", "w").write(svg(1240, 640, body))


# ==============================================================================
# 5./6. round1_front_face.svg, round2_back_face.svg: the cube with one face lit
# ==============================================================================
WIRE = {0: "0.00", 1: "+0.30", 2: "+0.10", 3: "-0.90",
        4: "-0.90", 5: "-0.90", 6: "-0.90", 7: "-0.30"}
DIM_FILL, DIM_RING = "#f3f3f3", "#c8c8c8"


def face_cube(ox, oy, face, scores, fill, ring, size=210, dx=100, dy=-50, r=27, red=()):
    """Cube with only `face` (0 = front 0.., 1 = back 1..) lit; lit corners show `scores`."""
    lit = [c for c in range(8) if (c >> 2) == face]
    labels = {c: scores[c & 3] for c in lit}
    roles = {c: (fill if c in lit else DIM_FILL) for c in range(8)}
    rings = {c: (RED if c in red else ring if c in lit else DIM_RING) for c in range(8)}
    face_edges = [(a, a ^ (1 << k), ring) for a in lit for k in range(2) if a < a ^ (1 << k)]
    c_svg, pos = draw_cube3(ox, oy, size=size, dx=dx, dy=dy, labels=labels, roles=roles,
                            rings=rings, r=r, edges_hi=face_edges, dim_dir=2)
    out = ""
    out += c_svg
    # dimmed corners keep their wire values, in grey
    for c in range(1, 8):
        if c not in lit:
            out += text(pos[c][0], pos[c][1] + 6, WIRE[c], size=15, weight=600, color="#aaa")
    return out


def make_round1_front_face():
    body = text(40, 48, "Round 1: fold the back face onto the front face", size=27, weight=700, anchor="start")
    body += text(40, 78, "Each front corner pairs with its back twin across one depth edge (pink). Only the front face (000..011) is decided now.", size=17, color=QUIET, anchor="start")
    body += face_cube(120, 230, 0, ["0.00", "+0.30", "+0.10", "-0.30"], "#e3f2fd", DATA)
    body += text(330, 545, "Lit: front face after box_plus   |   Grey: wire values", size=16, color=QUIET)

    rx, ry = 640, 130
    body += f"<rect x='{rx}' y='{ry}' width='560' height='390' rx='12' fill='{BG_SOFT}' stroke='#ddd' stroke-width='1.5'/>"
    body += note(rx + 25, ry + 42, "Step Left: box_plus(front, back)", size=22, weight=700, color=DATA)
    rows = [
        ("000 + 100", "box_plus( 0.00, -0.90)", "0.00", "empty corner, no signal"),
        ("001 + 101", "box_plus(+0.30, -0.90)", "+0.30", "signs differ, min 0.30"),
        ("010 + 110", "box_plus(+0.10, -0.90)", "+0.10", "signs differ, min 0.10"),
        ("011 + 111", "box_plus(-0.90, -0.30)", "-0.30", "signs agree, min 0.30"),
    ]
    for i, (pair, expr, res, why) in enumerate(rows):
        y = ry + 100 + i * 66
        body += note(rx + 25, y, pair, size=18, weight=700)
        body += note(rx + 135, y, f"{expr} = {res}", size=18, weight=700, color=RED if res.startswith("+") else INK)
        body += note(rx + 135, y + 24, why, size=15, color=QUIET)
    body += note(rx + 25, ry + 370, "The back face waits until the front face is decided.", size=17, weight=700, color=GREEN_TEXT)
    open("round1_front_face.svg", "w").write(svg(1240, 570, body))


def make_round2_back_face():
    body = text(40, 48, "Round 2: step into the back face, one path at a time", size=27, weight=700, anchor="start")
    body += text(40, 78, "Each back corner meets its decided front twin across a pink depth edge: add L0 where u_front = 0, subtract where u_front = 1.", size=17, color=QUIET, anchor="start")
    body += text(320, 125, "True path (u_front = 0000): L1 + L0", size=20, weight=700, color=GREEN_TEXT)
    body += face_cube(110, 255, 1, ["-0.90", "-0.60", "-0.80", "-1.20"], "#fff3cd", SWEEP_C)
    body += text(920, 125, "Bait path (u_front = 1111): L1 - L0", size=20, weight=700, color=RED)
    body += face_cube(710, 255, 1, ["-0.90", "-1.20", "-1.00", "+0.60"], "#fff3cd", SWEEP_C, red=(7,))
    body += note(40, 555, "On the true path every back corner leans toward 0. On the bait path, 111 flips to +0.60,", size=18)
    body += note(40, 583, "and parity checkpoint 100 inherits it: box_plus(-0.90, +0.60) = +0.60, so the bait path pays 0.60.", size=18, weight=700, color=RED)
    open("round2_back_face.svg", "w").write(svg(1240, 610, body))


# ==============================================================================
# 7. soft_voter_trap.svg: Part 2's level voter, fed soft scores, takes the bait at 011
# ==============================================================================
def edge_label(pos, a, b, s, color, dx=0, dy=0):
    mx = (pos[a][0] + pos[b][0]) / 2 + dx
    my = (pos[a][1] + pos[b][1]) / 2 + dy
    w = 11 * len(s) + 10
    return (f"<rect x='{mx - w/2:.1f}' y='{my - 14:.1f}' width='{w}' height='24' rx='5' fill='white' "
            f"stroke='{color}' stroke-width='1.6'/>" + text(mx, my + 4, s, size=15, weight=700, color=color))


def make_soft_voter_trap():
    body = text(40, 48, "Part 2's voter with soft scores: one close call, never re-checked", size=27, weight=700, anchor="start")
    body += text(40, 78, "Left: 011 asks its 3 parallel edges (the 1.. direction). Right: its answer is stripped out and 111 sums what is left.", size=17, color=QUIET, anchor="start")

    # Left: the vote at 011
    body += text(300, 128, "Level 1: 011 votes from its 3 edges", size=20, weight=700, color=SWEEP_C)
    roles = {c: "#f3f3f3" for c in range(8)}
    roles.update({1: FAIL_C, 2: FAIL_C, 3: DATA_C, 7: "#cfe0fb"})
    rings = {c: DIM_RING for c in range(8)}
    rings.update({1: RED, 2: RED, 3: SWEEP_C, 7: SWEEP_C, 5: SWEEP_C, 6: SWEEP_C})
    asked = [(3, 7, SWEEP_C), (2, 6, SWEEP_C), (1, 5, SWEEP_C)]
    c_svg, pos = draw_cube3(90, 270, size=200, dx=150, dy=-75, labels={c: WIRE[c] for c in range(1, 8)}, roles=roles,
                            rings=rings, r=27, edges_hi=asked, dim_dir=2)
    body += c_svg
    body += edge_label(pos, 3, 7, "-0.30", INK)
    body += edge_label(pos, 2, 6, "+0.10", RED)
    body += edge_label(pos, 1, 5, "+0.30", RED)
    body += note(60, 545, "vote(011) = -0.30 + 0.10 + 0.30 = +0.10  ->  011 = 1 (wrong)", size=17, weight=700, color=RED)
    body += note(60, 572, "101 votes -0.90 and 110 votes -1.10: both correctly 0", size=16, color=QUIET)

    # Right: after stripping 011 = 1
    body += text(920, 128, "Level 2: strip 011 = 1, then 111 sums the rest", size=20, weight=700, color=DATA)
    after = {1: "-0.30", 2: "-0.10", 3: "+0.90", 4: "-0.90", 5: "-0.90", 6: "-0.90", 7: "-0.30"}
    roles2 = {c: "#e3f2fd" for c in range(8)}
    roles2.update({1: "#fde2e2", 2: "#fde2e2", 3: "#fde2e2"})
    rings2 = {c: DATA for c in range(8)}
    rings2.update({1: RED, 2: RED, 3: RED})
    c_svg2, _ = draw_cube3(700, 270, size=200, dx=150, dy=-75, labels=after, roles=roles2, rings=rings2, r=27)
    body += c_svg2
    body += note(660, 545, "vote(111) = sum of all 7 = -2.50  ->  111 = 0, done", size=17, weight=700, color=DATA)
    body += note(660, 572, "Red: flipped by the strip. 011 now shouts +0.90 against the rest.", size=16, color=QUIET)

    body += note(40, 620, "Nobody asks whether 011 = 0 would have explained the wire better. It would: the answer above disagrees with the wire", size=18)
    body += note(40, 648, "by 0.90 (corner 011), while all zeros disagrees by only 0.40 (corners 001 and 010). The voter keeps the 0.90 answer.", size=18, weight=700, color=RED)
    open("soft_voter_trap.svg", "w").write(svg(1240, 680, body))


# ==============================================================================
# 8. decision_tree.svg: the cube as a binary tree, and the 16-leaf search tree
# ==============================================================================
Y7 = [0.0, 0.3, 0.1, -0.9, -0.9, -0.9, -0.9, -0.3]   # + means 1; 000 is empty
FREE7 = [3, 5, 6, 7]                                   # secret corners, in sweep order


def box_plus(a, b):
    if a == 0 or b == 0:
        return 0.0
    return -math.copysign(1, a) * math.copysign(1, b) * min(abs(a), abs(b))


def path_penalties(u):
    """Min-sum SC walk with every decision fixed by u; returns the penalty paid at each leaf."""
    pen = [0.0] * 8

    def rec(L, base):
        if len(L) == 1:
            l = L[0]
            if l != 0 and (l > 0) != bool(u[base]):
                pen[base] = abs(l)
            return [u[base]]
        h = len(L) // 2
        L0, L1 = L[:h], L[h:]
        xb = rec([box_plus(a, b) for a, b in zip(L0, L1)], base)
        xf = rec([l1 + (-l0 if s else l0) for l0, l1, s in zip(L0, L1, xb)], base + h)
        return [a ^ b for a, b in zip(xb, xf)] + xf

    rec(Y7, 0)
    return pen


def make_decision_tree():
    W, H = 1240, 1010
    body = text(40, 48, "Two binary trees on one cube: where each corner sits, and which paths the list keeps", size=27, weight=700, anchor="start")
    body += text(40, 78, "The 7-bit example from above: everyone sent 0, corners 001 and 010 lie, 111 is unsure.", size=17, color=QUIET, anchor="start")
    body += note(40, 116, "1. Where each corner sits", size=18, weight=700)
    body += note(40, 138, "Spell a label as turns: 0 = left, 1 = right.", size=14, color=QUIET)
    body += note(40, 156, "011 = left, right, right.", size=14, color=QUIET)
    cols = [175 + i * 132 for i in range(8)]
    role = {0: "empty", 1: "parity", 2: "parity", 4: "parity"}
    fill = {0: "#eee", 1: P1_C, 2: P1_C, 4: P1_C}

    # ---- top: the fold tree, root -> faces -> edges -> corners ----
    ys = [120, 175, 230, 290]
    levels = [[(0, 8)], [(0, 4), (4, 8)], [(0, 2), (2, 4), (4, 6), (6, 8)], [(i, i + 1) for i in range(8)]]
    names = [["cube"], ["0..", "1.."], ["00.", "01.", "10.", "11."], [format(i, "03b") for i in range(8)]]
    xs = lambda a, b: (cols[a] + cols[b - 1]) / 2
    for d in range(3):
        for (a, b) in levels[d]:
            m = (a + b) // 2
            for (c0, c1), bit in (((a, m), "0"), ((m, b), "1")):
                x1, y1, x2, y2 = xs(a, b), ys[d] + 12, xs(c0, c1), ys[d + 1] - 14
                body += f"<line x1='{x1:.1f}' y1='{y1}' x2='{x2:.1f}' y2='{y2}' stroke='#bbb' stroke-width='1.8'/>"
                body += text((x1 + x2) / 2 + (-10 if bit == "0" else 10), (y1 + y2) / 2 + 4, bit, size=13, weight=700, color=QUIET)
    for d in range(3):
        for (a, b), nm in zip(levels[d], names[d]):
            body += f"<rect x='{xs(a, b) - 26:.1f}' y='{ys[d] - 12}' width='52' height='24' rx='6' fill='white' stroke='#999'/>"
            body += text(xs(a, b), ys[d] + 5, nm, size=13, weight=700, color=QUIET)
    for i in range(8):
        f = fill.get(i, DATA_C)
        body += f"<rect x='{cols[i] - 38}' y='{ys[3] - 16}' width='76' height='40' rx='7' fill='{f}' stroke='{INK}' stroke-width='1.4'/>"
        body += text(cols[i], ys[3] + 1, format(i, "03b"), size=15, weight=700)
        body += text(cols[i], ys[3] + 18, role.get(i, "secret"), size=11.5, weight=600, color=INK)
    body += arrow((cols[0] - 30, 340), (cols[7] + 40, 340), QUIET, width=2.5, shrink1=0, shrink2=0)
    body += text(cols[0] - 40, 345, "sweep order", size=14, weight=700, color=QUIET, anchor="end")

    # ---- bottom: the decision tree ----
    top, step = 470, 27
    paths = {}
    for k in range(16):
        bits = [(k >> (3 - j)) & 1 for j in range(4)]
        u = [0] * 8
        for c, b in zip(FREE7, bits):
            u[c] = b
        pen = path_penalties(u)
        paths[tuple(bits)] = [round(sum(pen[: i + 1]), 2) for i in range(8)]

    def prefix_at(i, bits):
        nfree = sum(1 for c in FREE7 if c <= i)
        return tuple(bits[:nfree])

    # L = 2 survivors after each column
    kept = {}
    alive = [()]
    for i in range(8):
        if i in FREE7:
            cand = [p + (b,) for p in alive for b in (0, 1)]
        else:
            cand = alive
        cost = lambda p: next(v[i] for k2, v in paths.items() if k2[: len(p)] == p)
        cand.sort(key=cost)
        kept[i] = (cand, cand[:2])
        alive = cand[:2]

    def ypos(p):
        # a node with d decisions made covers 2^(4-d) of the 16 leaf rows; sit at their middle
        v = sum(b << (len(p) - 1 - j) for j, b in enumerate(p))
        span = 1 << (4 - len(p))
        return top + (v * span + (span - 1) / 2) * step

    def node_cost(i, p):
        return next(v[i] for k2, v in paths.items() if k2[: len(p)] == p)

    TRUE, BAIT = (), (1,)
    def colour(p):
        if all(b == 0 for b in p):
            return GREEN_TEXT
        if p[:1] == (1,) and all(b == 0 for b in p[1:]):
            return RED
        return None

    for i in range(8):
        body += f"<line x1='{cols[i]}' y1='{410}' x2='{cols[i]}' y2='{top + 15.5 * step + 14}' stroke='#e6e6e6' stroke-width='1.2' stroke-dasharray='4 5'/>"
    sx = cols[0] - 85
    body += f"<circle cx='{sx}' cy='{ypos(()):.1f}' r='7' fill='{INK}'/>"
    body += text(sx, ypos(()) - 14, "start", size=13, weight=700, color=QUIET)

    # every edge of the full tree, faint; then the explored ones on top
    all_prefixes = {0: [()]}
    prev_nodes = [()]
    for i in range(8):
        nodes = [p + (b,) for p in prev_nodes for b in (0, 1)] if i in FREE7 else prev_nodes
        cand, keep = kept[i]
        for p in nodes:
            parent = p[:-1] if i in FREE7 else p
            x1 = sx if i == 0 else cols[i - 1]
            y1, y2 = ypos(parent), ypos(p)
            explored = p in cand
            col = colour(p) if (explored and p in keep) else None
            if col:
                st = f"stroke='{col}' stroke-width='4'"
            elif explored:
                st = "stroke='#999' stroke-width='2'"
            else:
                st = "stroke='#ddd' stroke-width='1.3' stroke-dasharray='3 4'"
            body += f"<line x1='{x1:.1f}' y1='{y1:.1f}' x2='{cols[i]:.1f}' y2='{y2:.1f}' {st}/>"
        prev_nodes = nodes
    # nodes
    prev_nodes = [()]
    for i in range(8):
        nodes = [p + (b,) for p in prev_nodes for b in (0, 1)] if i in FREE7 else prev_nodes
        cand, keep = kept[i]
        for p in nodes:
            x, yv = cols[i], ypos(p)
            c = node_cost(i, p)
            if p in keep:
                col = colour(p) or INK
                body += f"<circle cx='{x}' cy='{yv:.1f}' r='7' fill='{col}'/>"
                body += text(x, yv - 13, f"{c:.2f}", size=13.5, weight=700, color=col).replace(
                    "<text ", "<text stroke='white' stroke-width='4' paint-order='stroke' ", 1)
            elif p in cand:
                body += f"<circle cx='{x}' cy='{yv:.1f}' r='6' fill='white' stroke='#999' stroke-width='2'/>"
                body += text(x + 9, yv + 4, f"{c:.2f} ✕", size=12, weight=600, color="#999", anchor="start")
            elif i == 7:
                body += f"<circle cx='{x}' cy='{yv:.1f}' r='3.5' fill='#ccc'/>"
                body += text(x + 9, yv + 4, f"{c:.2f}", size=11, color="#bbb", anchor="start")
        prev_nodes = nodes
    for i in range(8):
        lab = "fork" if i in FREE7 else "forced"
        body += text(cols[i], 428, f"{format(i, '03b')}: {lab}", size=13, weight=700, color=DATA if i in FREE7 else "#b37700")

    body += note(40, 384, "2. The decoder walks left to right, one corner per column. The number on each dot = total penalty so far.", size=18, weight=700)

    # callouts on the three moments that matter
    y_start = ypos(())
    body += text(cols[1], y_start - 52, "wire says +0.30 (a 1), but parity", size=13.5, weight=600, color=GREEN_TEXT)
    body += text(cols[1], y_start - 34, "must be 0: every path pays 0.30", size=13.5, weight=600, color=GREEN_TEXT)
    for p, bit, dy in (((0,), "0", -10), ((1,), "1", 22)):
        mx, my = (cols[2] + cols[3]) / 2, (y_start + ypos(p)) / 2
        body += text(mx - 14, my + dy, bit, size=15, weight=700, color=GREEN_TEXT if bit == "0" else RED)
    body += text(cols[3] - 80, ypos((1,)) + 8, "fork: up = 0, down = 1.", size=13.5, weight=600, color=RED, anchor="end")
    body += text(cols[3] - 80, ypos((1,)) + 26, "Saying 1 looks cheaper", size=13.5, weight=600, color=RED, anchor="end")
    body += text(cols[3] - 80, ypos((1,)) + 44, "here (0.30 < 0.40)", size=13.5, weight=600, color=RED, anchor="end")
    body += text(cols[4] + 10, ypos((1,)) + 44, "parity corner 100", size=13.5, weight=700, color=RED, anchor="end")
    body += text(cols[4] + 10, ypos((1,)) + 62, "bills the bait +0.60", size=13.5, weight=700, color=RED, anchor="end")

    # symbol legend
    ly = top + 16 * step + 22
    body += f"<circle cx='52' cy='{ly - 5}' r='7' fill='{GREEN_TEXT}'/><circle cx='72' cy='{ly - 5}' r='7' fill='{RED}'/>"
    body += note(86, ly, "kept paths: green = true message (all 0s), red = the bait (011 = 1)", size=15)
    body += f"<circle cx='640' cy='{ly - 5}' r='6' fill='white' stroke='#999' stroke-width='2'/>"
    body += note(654, ly, "✕ dropped: a list of L = 2 keeps only the 2 cheapest", size=15)
    body += f"<circle cx='52' cy='{ly + 21}' r='3.5' fill='#ccc'/>"
    body += note(86, ly + 26, "never visited: its total is shown only so you can check that 0.40 is the smallest of all 16 endpoints", size=15)
    body += note(40, ly + 58, "Each endpoint's total = how much that codeword disagrees with the wire. Lowest wins: 0.40, the true message.", size=17, weight=700, color=GREEN_TEXT)
    open("decision_tree.svg", "w").write(svg(W, H, body))


if __name__ == "__main__":
    make_decision_tree()
    make_soft_3bit()
    make_cube_7bit_errors()
    make_soft_voter_trap()
    make_cube_fold_tree()
    make_scl_tree_walk()
    make_round1_front_face()
    make_round2_back_face()
    print("Generated Part 4 SVGs successfully.")
