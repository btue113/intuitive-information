"""Generate all 6 SVG figures for Part 5.1 (The fast Walsh-Hadamard transform, one axis at a time).

Run from the post folder:
    python3 -I source/figures.py

Produces in figures/:
  1. score_vs_penalty.svg  (Visual bar showing total = agree + disagree, score = agree - disagree)
  2. square_patterns.svg   (The 4 flip-recipes of the 2-cube: 00, 01, 10, 11)
  3. cube_8_patterns.svg   (All 8 flip-recipes of the 3-cube: 000 through 111)
  4. fwht_square.svg       (3-stage butterfly walkthrough on [+1.2, -0.4, +0.8, +0.6])
  5. fwht_cube_passes.svg  (4-stage 3-cube sweep on [+0.4, -0.6, -0.5, +1.0 | +1.0, +1.0, +1.0, +0.5])
  6. mariner_wer.svg       (Measured Mariner 9 RM(1, 5) WER: uncoded, hard vote, hard FWHT, soft FWHT)
"""
import math

PINK = "#d63384"
RED = "#d9363e"
INK = "#222222"
GREY = "#666666"
LIGHT = "#dddddd"
GRID = "#e8e7e2"
BLUE = "#1c7ed6"
GREEN = "#2b8a3e"
ORANGE = "#e87600"
PURPLE = "#7048e8"
BIT0 = "#5b9bf0"
BIT1 = "#f08c00"

FONT = 'font-family="system-ui, -apple-system, sans-serif"'
MONO = 'font-family="ui-monospace, SFMono-Regular, Menlo, monospace"'


def fmt(v):
    if abs(v) < 1e-9:
        return "0.0"
    return f"{v:+.1f}".replace("-", "−")


def text(x, y, s, size=16, colour=INK, anchor="middle", weight="400", mono=False, halo=False):
    ff = f" {MONO}" if mono else ""
    hl = ' paint-order="stroke" stroke="#fff" stroke-width="4"' if halo else ""
    return (
        f'<text x="{x:.1f}" y="{y:.1f}" text-anchor="{anchor}" font-size="{size}" '
        f'font-weight="{weight}" fill="{colour}"{ff}{hl}>{s}</text>'
    )


def svg_wrap(w, h, body):
    return (
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" '
        f'width="{w}" height="{h}" {FONT}>\n'
        f'<rect width="100%" height="100%" fill="#ffffff"/>\n'
        + "\n".join(body)
        + "\n</svg>\n"
    )


# -------------------------------------------------------------------------
# 1. soft_square.svg: Hard rounding vs soft scores on 3-corner square
# -------------------------------------------------------------------------
def fig_soft_square(path):
    w, h = 900, 390
    body = []

    def draw_sq(ox, oy, title, subtitle, vals, rings, footer1, footer2, foot_col):
        body.append(text(ox - 30, 36, title, 21, INK, "start", "700"))
        body.append(text(ox - 30, 62, subtitle, 15, GREY, "start"))
        S = 165
        P = {"00": (ox, oy), "01": (ox + S, oy), "10": (ox, oy + S), "11": (ox + S, oy + S)}
        for a, b, dashed in (("00", "01", True), ("00", "10", True), ("01", "11", False), ("10", "11", False)):
            dash = ' stroke-dasharray="6 6"' if dashed else ""
            op = 0.25 if dashed else 0.5
            body.append(
                f'<line x1="{P[a][0]}" y1="{P[a][1]}" x2="{P[b][0]}" y2="{P[b][1]}" '
                f'stroke="{PINK}" stroke-opacity="{op}" stroke-width="3"{dash}/>'
            )
        R = 29
        offs = {"00": (-R - 8, 6, "end"), "01": (R + 8, 6, "start"), "10": (-R - 8, 6, "end"), "11": (R + 8, 6, "start")}
        for k, (px, py) in P.items():
            if k == "00":
                body.append(
                    f'<circle cx="{px}" cy="{py}" r="{R}" fill="#fff" stroke="{GREY}" '
                    f'stroke-opacity="0.5" stroke-width="2" stroke-dasharray="4 4"/>'
                )
            else:
                stroke = rings[k]
                fill = "#fff5f5" if stroke == RED else "#edf7ef"
                body.append(f'<circle cx="{px}" cy="{py}" r="{R}" fill="{fill}" stroke="{stroke}" stroke-width="5"/>')
                body.append(text(px, py + 7, vals[k], 19, stroke, weight="700"))
            dx, dy, anc = offs[k]
            body.append(text(px + dx, py + dy, k, 15, GREY, anc, mono=True))
        body.append(text(ox - 30, oy + S + 68, footer1, 16, INK, "start"))
        body.append(text(ox - 30, oy + S + 94, footer2, 17, foot_col, "start", "700"))

    draw_sq(
        105, 110, "Hard rounding (Parts 1–4)", "each reading rounded to 0 or 1 first",
        {"01": "1", "10": "1", "11": "0"}, {"01": RED, "10": RED, "11": GREEN},
        "votes: 1, 1, 0  (two shaky errors win 2 to 1)", "→ decoded 1  (wrong)", RED,
    )
    body.append(f'<line x1="450" y1="24" x2="450" y2="{h - 24}" stroke="{LIGHT}" stroke-width="1.5"/>')
    draw_sq(
        555, 110, "Soft scores (this post)", "sign = guess (+ for 0, − for 1), size = how sure",
        {"01": "−0.1", "10": "−0.1", "11": "+1.2"}, {"01": RED, "10": RED, "11": GREEN},
        "sum: +1.2 − 0.1 − 0.1 = +1.0 > 0", "→ decoded 0  (right)", GREEN,
    )
    open(path, "w").write(svg_wrap(w, h, body))


# -------------------------------------------------------------------------
# 2. score_vs_penalty.svg: Why penalty = (total - score) / 2
# -------------------------------------------------------------------------
def fig_score_vs_penalty(path):
    w, h = 880, 315
    body = []
    body.append(text(36, 36, "How agreement score turns into exact disagreement cost", 20, INK, "start", "700"))
    body.append(text(36, 61, "Example: all zeros against tallies [+0.4, −0.6, −0.5, +1.0, +1.0, +1.0, +1.0, +0.5]", 14.5, GREY, "start"))

    x0 = 190
    scale = 92.0  # px per unit (6.0 units = 552 px)
    agree_w = 4.9 * scale
    dis_w = 1.1 * scale
    score_w = 3.8 * scale

    # Row 1: Total confidence = agree + disagree = 6.0
    y1 = 92
    bh = 42
    body.append(text(x0 - 16, y1 + 27, "Total size (6.0)", 15.5, INK, "end", "700"))
    body.append(f'<rect x="{x0}" y="{y1}" width="{agree_w:.1f}" height="{bh}" rx="5" fill="#d3f9d8" stroke="{GREEN}" stroke-width="2"/>')
    body.append(text(x0 + agree_w / 2, y1 + 26, "agree = 4.9   (six corners)", 15, GREEN, weight="700"))
    body.append(f'<rect x="{x0 + agree_w:.1f}" y="{y1}" width="{dis_w:.1f}" height="{bh}" rx="5" fill="#ffe3e3" stroke="{RED}" stroke-width="2"/>')
    body.append(text(x0 + agree_w + dis_w / 2, y1 + 26, "disagree = 1.1", 13.5, RED, weight="700"))

    # Row 2: Agreement score = agree - disagree = +3.8
    y2 = 160
    body.append(text(x0 - 16, y2 + 27, "Score (+3.8)", 15.5, BLUE, "end", "700"))
    body.append(f'<rect x="{x0}" y="{y2}" width="{score_w:.1f}" height="{bh}" rx="5" fill="#d0ebff" stroke="{BLUE}" stroke-width="2"/>')
    body.append(text(x0 + score_w / 2, y2 + 26, "agree − disagree = +3.8", 15, BLUE, weight="700"))
    # Show the two copies of disagree that make up the gap from 3.8 to 6.0!
    body.append(f'<rect x="{x0 + score_w:.1f}" y="{y2}" width="{dis_w:.1f}" height="{bh}" rx="4" fill="#fff5f5" stroke="{RED}" stroke-width="2" stroke-dasharray="5 3"/>')
    body.append(text(x0 + score_w + dis_w / 2, y2 + 26, "1.1", 14, RED, weight="700"))
    body.append(f'<rect x="{x0 + score_w + dis_w:.1f}" y="{y2}" width="{dis_w:.1f}" height="{bh}" rx="4" fill="#fff5f5" stroke="{RED}" stroke-width="2" stroke-dasharray="5 3"/>')
    body.append(text(x0 + score_w + 1.5 * dis_w, y2 + 26, "1.1", 14, RED, weight="700"))

    # Bracket below the two 1.1 boxes
    bx1 = x0 + score_w
    bx2 = x0 + agree_w + dis_w
    by = y2 + bh + 12
    body.append(f'<path d="M {bx1:.1f} {by} L {bx1:.1f} {by + 9} L {bx2:.1f} {by + 9} L {bx2:.1f} {by}" fill="none" stroke="{RED}" stroke-width="2"/>')
    body.append(text((bx1 + bx2) / 2, by + 31, "gap = 6.0 − 3.8 = 2.2 = 2 × disagree", 15, RED, weight="700"))

    # Bottom takeaway box
    body.append(f'<rect x="36" y="256" width="{w - 72}" height="44" rx="8" fill="#f8f9fa" stroke="{LIGHT}" stroke-width="1.5"/>')
    body.append(text(w / 2, 284, "cost  =  (total − score) / 2  =  (6.0 − 3.8) / 2  =  1.1     (highest score  ⇔  lowest cost)", 16, INK, weight="700"))

    open(path, "w").write(svg_wrap(w, h, body))


# -------------------------------------------------------------------------
# 3. square_patterns.svg: The 4 flip-recipes on the 2-cube (4, 3)
# -------------------------------------------------------------------------
def fig_square_patterns(path):
    w, h = 980, 320
    body = []
    body.append(text(30, 34, "The 4 patterns of the square (each also has a bit-flipped opposite, 8 codewords in all)", 18.5, INK, "start", "700"))

    specs = [
        (0b00, "00", "same, same", "flat", "0000  (+ + + +)"),
        (0b01, "01", "same, flip", "vertical stripe", "0101  (+ − + −)"),
        (0b10, "10", "flip, same", "horizontal stripe", "0011  (+ + − −)"),
        (0b11, "11", "flip, flip", "checkerboard", "0110  (+ − − +)"),
    ]
    S = 104
    R = 20
    for idx, (a, recipe, desc, title, bits_s) in enumerate(specs):
        ox = 72 + idx * 238
        oy = 110
        body.append(text(ox + S / 2, 66, f"recipe {recipe}: {title}", 16, INK, weight="700"))
        body.append(text(ox + S / 2, 86, desc, 13.5, GREY))

        P = {0: (ox, oy), 1: (ox + S, oy), 2: (ox, oy + S), 3: (ox + S, oy + S)}
        # Highlight axes that flip in orange, same in blue
        h_flip = (a & 1) != 0
        v_flip = (a & 2) != 0
        h_col = BIT1 if h_flip else BIT0
        v_col = BIT1 if v_flip else BIT0
        for p1, p2, col in ((0, 1, h_col), (2, 3, h_col), (0, 2, v_col), (1, 3, v_col)):
            body.append(f'<line x1="{P[p1][0]}" y1="{P[p1][1]}" x2="{P[p2][0]}" y2="{P[p2][1]}" stroke="{col}" stroke-width="3.5" stroke-opacity="0.7"/>')

        for x in range(4):
            bit = bin(a & x).count("1") & 1
            px, py = P[x]
            col = BIT1 if bit else BIT0
            body.append(f'<circle cx="{px}" cy="{py}" r="{R}" fill="{col}" stroke="#fff" stroke-width="2.5"/>')
            body.append(text(px, py + 6, "1 (−)" if bit else "0 (+)", 12, "#fff", weight="700"))
            # Corner address
            dx = -26 if (x & 1) == 0 else 26
            dy = -16 if (x & 2) == 0 else 22
            body.append(text(px + dx, py + dy, format(x, "02b"), 12, GREY, mono=True))

        body.append(text(ox + S / 2, oy + S + 50, bits_s, 13.5, INK, mono=True, weight="600"))

    # Legend at bottom
    ly = 300
    body.append(f'<circle cx="44" cy="{ly - 5}" r="8" fill="{BIT0}"/>')
    body.append(text(58, ly, "0 (+): add this corner", 14, GREY, "start"))
    body.append(f'<circle cx="250" cy="{ly - 5}" r="8" fill="{BIT1}"/>')
    body.append(text(264, ly, "1 (−): subtract this corner", 14, GREY, "start"))
    body.append(text(510, ly, "recipe bits = (vertical, horizontal): 0 = same across axis, 1 = flip", 14, GREY, "start"))
    open(path, "w").write(svg_wrap(w, h, body))


# -------------------------------------------------------------------------
# 4. cube_8_patterns.svg: All 8 flip-recipes of the 3-cube (8, 4)
# -------------------------------------------------------------------------
def pos3(c, ox, oy, sx, sy, dx, dy):
    d, v, h = (c >> 2) & 1, (c >> 1) & 1, c & 1
    return ox + sx * h + dx * d, oy + sy * v + dy * d


def fig_cube_8_patterns(path):
    w, h = 1040, 560
    body = []
    body.append(text(32, 34, "All 8 patterns of the 3-cube (each plus its bit-flip gives all 16 codewords of (8, 4))", 19, INK, "start", "700"))
    body.append(text(32, 58, "3-bit recipe = (depth, vertical, horizontal): 0 = stay the same across that axis, 1 = flip across that axis.", 14.5, GREY, "start"))

    names = {
        0: "solid cube",
        1: "left / right",
        2: "top / bottom",
        3: "front/back checks",
        4: "front / back",
        5: "top/bot checks",
        6: "left/right checks",
        7: "3D checkerboard",
    }

    for a in range(8):
        col_i = a % 4
        row_i = a // 4
        ox = 66 + col_i * 252
        oy = 152 + row_i * 234
        sx, sy, dx, dy = 108, 92, 56, -42
        P = {c: pos3(c, ox, oy, sx, sy, dx, dy) for c in range(8)}

        # Title above mini cube
        cx = ox + (sx + dx) / 2
        body.append(text(cx, oy - 62, f"slot {a:03b} — {names[a]}", 14.5, INK, weight="700"))

        # Edges
        for c in range(8):
            for j in range(3):
                b = c ^ (1 << j)
                if b < c:
                    continue
                flips = ((a >> j) & 1) != 0
                ec = BIT1 if flips else "#b8c7db"
                ew = 2.6 if flips else 1.8
                body.append(f'<line x1="{P[c][0]:.1f}" y1="{P[c][1]:.1f}" x2="{P[b][0]:.1f}" y2="{P[b][1]:.1f}" stroke="{ec}" stroke-width="{ew}" stroke-opacity="0.75"/>')

        # Corners
        bits = []
        for c in range(8):
            bit = bin(a & c).count("1") & 1
            bits.append(str(bit))
            px, py = P[c]
            fc = BIT1 if bit else BIT0
            body.append(f'<circle cx="{px:.1f}" cy="{py:.1f}" r="13.5" fill="{fc}" stroke="#fff" stroke-width="2"/>')
            body.append(text(px, py + 4.5, "1" if bit else "0", 12, "#fff", weight="700"))

        cw_str = "".join(bits[:4]) + " " + "".join(bits[4:])
        body.append(text(cx, oy + sy + 32, cw_str, 13.5, GREY, mono=True, weight="600"))

    # Bottom legend
    ly = h - 18
    body.append(f'<circle cx="44" cy="{ly - 5}" r="8" fill="{BIT0}"/>')
    body.append(text(58, ly, "0 (+)", 14, GREY, "start"))
    body.append(f'<circle cx="130" cy="{ly - 5}" r="8" fill="{BIT1}"/>')
    body.append(text(144, ly, "1 (−)", 14, GREY, "start"))
    body.append(f'<line x1="220" y1="{ly - 5}" x2="246" y2="{ly - 5}" stroke="{BIT1}" stroke-width="3"/>')
    body.append(text(254, ly, "edges along flipped axes", 14, GREY, "start"))
    body.append(text(470, ly, "order of 8 bits: 000 001 010 011   100 101 110 111", 13.5, GREY, "start", mono=True))

    open(path, "w").write(svg_wrap(w, h, body))


# -------------------------------------------------------------------------
# 5. fwht_square.svg: 3-stage visual FWHT on [+1.2, -0.4, +0.8, +0.6]
# -------------------------------------------------------------------------
def fig_fwht_square(path):
    w, h = 1120, 445
    body = []
    body.append(text(32, 34, "Scoring all 4 square patterns in 2 passes (8 adds/subtracts instead of 16)", 20, INK, "start", "700"))
    body.append(text(32, 58, "Each pass walks one axis and replaces every pair (x, y) with (x + y, x − y).", 14.5, GREY, "start"))

    # Stage data
    s0 = [1.2, -0.4, 0.8, 0.6]
    s1 = [0.8, 1.6, 1.4, 0.2]
    s2 = [2.2, 1.8, -0.6, 1.4]

    S = 148
    R = 30
    stages = [
        (85, 165, "Start: received tallies", "total size = 3.0", s0, None, ["00", "01", "10", "11"], None),
        (450, 165, "Pass 1: horizontal axis", "row pairs → (x + y, x − y)", s1, "h", ["top +", "top −", "bot +", "bot −"], None),
        (815, 165, "Pass 2: vertical axis", "col pairs → (x + y, x − y)", s2, "v", ["00 (flat)", "01 (stripe)", "10 (horiz)", "11 (check)"], 0),
    ]

    for ox, oy, ttl, sub, vals, axis, lbls, winner in stages:
        body.append(text(ox + S / 2, 92, ttl, 16.5, INK, weight="700"))
        body.append(text(ox + S / 2, 113, sub, 13.5, GREY))
        P = {0: (ox, oy + 20), 1: (ox + S, oy + 20), 2: (ox, oy + 20 + S), 3: (ox + S, oy + 20 + S)}

        # Draw edges (highlight active pass axis)
        for p1, p2, ax in ((0, 1, "h"), (2, 3, "h"), (0, 2, "v"), (1, 3, "v")):
            active = axis == ax
            col = BLUE if active else PINK
            sw = 4.5 if active else 2.2
            op = 0.85 if active else 0.28
            body.append(f'<line x1="{P[p1][0]}" y1="{P[p1][1]}" x2="{P[p2][0]}" y2="{P[p2][1]}" stroke="{col}" stroke-width="{sw}" stroke-opacity="{op}"/>')

        # Labels on active edges
        if axis == "h":
            for py in (P[0][1], P[2][1]):
                body.append(text(ox + S / 2, py - 10, "+ / −", 14, BLUE, weight="700", halo=True))
        elif axis == "v":
            for px in (P[0][0], P[1][0]):
                body.append(text(px, oy + 20 + S / 2 + 5, "+ / −", 14, BLUE, weight="700", halo=True))

        for i in range(4):
            px, py = P[i]
            is_win = winner == i
            stroke = GREEN if is_win else (RED if vals[i] < 0 else PINK)
            fill = "#edf7ef" if is_win else ("#fff5f5" if vals[i] < 0 else "#ffffff")
            sw = 4.5 if is_win else 2.5
            body.append(f'<circle cx="{px}" cy="{py}" r="{R}" fill="{fill}" stroke="{stroke}" stroke-width="{sw}"/>')
            vcol = GREEN if is_win else (RED if vals[i] < 0 else INK)
            body.append(text(px, py + 6.5, fmt(vals[i]), 17, vcol, weight="700"))
            # Corner label above top row, below bottom row
            ly = py - R - 10 if i < 2 else py + R + 20
            body.append(text(px, ly, lbls[i], 13, GREEN if is_win else GREY, weight="700" if is_win else "400", mono=(axis is None)))

    # Transition arrows between stages
    for ax_x in (300, 665):
        y_mid = 259
        body.append(f'<line x1="{ax_x}" y1="{y_mid}" x2="{ax_x + 76}" y2="{y_mid}" stroke="{GREY}" stroke-width="2.5"/>')
        body.append(f'<polygon points="{ax_x + 82},{y_mid} {ax_x + 70},{y_mid - 7} {ax_x + 70},{y_mid + 7}" fill="{GREY}"/>')

    # Bottom summary
    body.append(text(32, 420, "Winner: slot 00 (flat 0000) with score +2.2  →  cost = (3.0 − 2.2) / 2 = 0.4.  Slot 10 (−0.6) means its flip 1100 scores +0.6 (cost 1.2).", 14.5, INK, "start", "600"))
    open(path, "w").write(svg_wrap(w, h, body))


# -------------------------------------------------------------------------
# 6. fwht_cube_passes.svg: 4-stage 3-cube FWHT on Part 5.1's 8-corner block
# -------------------------------------------------------------------------
def fig_fwht_cube_passes(path):
    w, h = 1280, 502
    body = []
    body.append(text(28, 34, "Three passes on the 3-cube score all 16 codewords of (8, 4) at once", 20, INK, "start", "700"))
    body.append(text(28, 58, "Same 8 received tallies (all zeros sent, total size = 6.0): every axis replaces each pair (x, y) with (x + y, x − y).", 14.5, GREY, "start"))

    s0 = [0.4, -0.6, -0.5, 1.0, 1.0, 1.0, 1.0, 0.5]
    s1 = [-0.2, 1.0, 0.5, -1.5, 2.0, 0.0, 1.5, 0.5]
    s2 = [0.3, -0.5, -0.7, 2.5, 3.5, 0.5, 0.5, -0.5]
    s3 = [3.8, 0.0, -0.2, 2.0, -3.2, -1.0, -1.2, 3.0]

    stages = [
        (60, "Start: received", "001 and 010 wrong", s0, -1, {1: RED, 2: RED}),
        (370, "Pass 1: horizontal", "pair 0/1, 2/3, 4/5, 6/7", s1, 0, {}),
        (680, "Pass 2: vertical", "pair 0/2, 1/3, 4/6, 5/7", s2, 1, {}),
        (990, "Pass 3: depth", "all 8 recipe scores!", s3, 2, {0: GREEN, 4: BLUE, 7: ORANGE}),
    ]
    sx, sy, dx, dy = 148, 128, 76, -60
    oy = 225
    R = 21

    lbl_off = {
        0: (-R - 5, 5, "end"),
        1: (R + 4, R + 12, "start"),
        2: (-R - 5, 5, "end"),
        3: (0, R + 18, "middle"),
        4: (0, -R - 8, "middle"),
        5: (0, -R - 8, "middle"),
        6: (-R - 5, 5, "end"),
        7: (R + 5, 5, "start"),
    }

    for ox, ttl, sub, vals, active_axis, rings in stages:
        body.append(text(ox + (sx + dx) / 2, 92, ttl, 16.5, INK, weight="700"))
        body.append(text(ox + (sx + dx) / 2, 112, sub, 13, GREY))
        P = {c: pos3(c, ox, oy, sx, sy, dx, dy) for c in range(8)}
        for c in range(8):
            for j in range(3):
                b = c ^ (1 << j)
                if b < c:
                    continue
                is_act = j == active_axis
                ec = BLUE if is_act else PINK
                ew = 3.8 if is_act else 1.8
                op = 0.85 if is_act else 0.25
                body.append(f'<line x1="{P[c][0]:.1f}" y1="{P[c][1]:.1f}" x2="{P[b][0]:.1f}" y2="{P[b][1]:.1f}" stroke="{ec}" stroke-width="{ew}" stroke-opacity="{op}"/>')
        for c in range(8):
            px, py = P[c]
            stroke = rings.get(c, PINK)
            sw = 4.0 if c in rings else 2.0
            fill = "#edf7ef" if stroke == GREEN else ("#e7f5ff" if stroke == BLUE else ("#fff4e6" if stroke == ORANGE else ("#fff5f5" if stroke == RED else "#fff")))
            body.append(f'<circle cx="{px:.1f}" cy="{py:.1f}" r="{R}" fill="{fill}" stroke="{stroke}" stroke-width="{sw}"/>')
            vcol = GREEN if stroke == GREEN else (BLUE if stroke == BLUE else (ORANGE if stroke == ORANGE else (RED if vals[c] < 0 else INK)))
            body.append(text(px, py + 5.5, fmt(vals[c]), 13.5, vcol, weight="700"))
            ldx, ldy, lanc = lbl_off[c]
            body.append(text(px + ldx, py + ldy, format(c, "03b"), 11.5, stroke if c in rings else GREY, lanc, weight="700" if c in rings else "400", mono=True))

    # Bottom ranked strip for the top 3 results
    y_bot = 426
    cards = [
        (28, 395, GREEN, "#edf7ef", "1st: slot 000  →  +3.8", "0000 0000 (solid)  ·  cost (6.0 − 3.8) / 2 = 1.1"),
        (442, 395, BLUE, "#e7f5ff", "2nd: slot 100  →  −3.2 (flipped)", "1111 0000 (back/front)  ·  cost (6.0 − 3.2) / 2 = 1.4"),
        (856, 395, ORANGE, "#fff4e6", "3rd: slot 111  →  +3.0", "0110 1001 (checkerboard)  ·  cost (6.0 − 3.0) / 2 = 1.5"),
    ]
    for cx, cw, col, bg, line1, line2 in cards:
        body.append(f'<rect x="{cx}" y="{y_bot}" width="{cw}" height="56" rx="8" fill="{bg}" stroke="{col}" stroke-width="2"/>')
        body.append(text(cx + 14, y_bot + 23, line1, 14.5, col, "start", "700"))
        body.append(text(cx + 14, y_bot + 44, line2, 13, INK, "start"))

    open(path, "w").write(svg_wrap(w, h, body))


# -------------------------------------------------------------------------
# 7. mariner_wer.svg: Measured Mariner 9 RM(1, 5) (32, 6) WER chart
# -------------------------------------------------------------------------
def fig_mariner_wer(path):
    w, h = 900, 460
    body = []
    body.append(text(78, 30, "Mariner 9's 5-cube code RM(1, 5) = (32, 6) on Gaussian noise", 20, INK, "start", "700"))
    body.append(text(78, 54, "Measured in ecc-hypercube (up to 200k blocks/point): hard voting barely beats uncoded; soft FWHT saves ~3.7 dB.", 13.5, GREY, "start"))

    x0, y0, pw, ph = 82, 78, 780, 310
    xmin, xmax = 1.0, 9.2
    ymin_log, ymax_log = -5.0, 0.0

    def mx(db):
        return x0 + (db - xmin) / (xmax - xmin) * pw

    def my(wer):
        return y0 + (ymax_log - math.log10(max(wer, 10 ** ymin_log))) / (ymax_log - ymin_log) * ph

    for exp in range(-5, 1):
        y = my(10 ** exp)
        body.append(f'<line x1="{x0}" x2="{x0 + pw}" y1="{y:.1f}" y2="{y:.1f}" stroke="{GRID}"/>')
        sup = {1: "¹", 2: "²", 3: "³", 4: "⁴", 5: "⁵"}.get(-exp, "")
        body.append(text(x0 - 10, y + 5, "1" if exp == 0 else f"10⁻{sup}", 13, GREY, "end"))
    for db in range(1, 10):
        x = mx(db)
        body.append(f'<line x1="{x:.1f}" x2="{x:.1f}" y1="{y0}" y2="{y0 + ph}" stroke="{GRID}"/>')
        body.append(text(x, y0 + ph + 22, f"{db}", 13, GREY))
    body.append(text(x0 + pw / 2, y0 + ph + 48, "Signal-to-noise ratio per data bit, Eb/N0 (dB)", 14, INK, weight="600"))
    body.append(
        f'<text x="24" y="{y0 + ph / 2:.1f}" text-anchor="middle" font-size="14" font-weight="600" '
        f'fill="{INK}" transform="rotate(-90 24 {y0 + ph / 2:.1f})">Word error rate (6-bit pixels)</text>'
    )

    # Dotted WER = 1e-3 reference + 3.7 dB gain arrow directly on the 1e-3 line
    y1e3 = my(1e-3)
    body.append(f'<line x1="{x0}" x2="{x0 + pw}" y1="{y1e3:.1f}" y2="{y1e3:.1f}" stroke="{GREY}" stroke-dasharray="4 4" stroke-width="1.2"/>')
    gx1, gx2 = mx(4.45), mx(8.08)
    body.append(f'<line x1="{gx1:.1f}" y1="{y1e3:.1f}" x2="{gx2:.1f}" y2="{y1e3:.1f}" stroke="{GREEN}" stroke-width="2.6"/>')
    body.append(f'<polygon points="{gx1:.1f},{y1e3:.1f} {gx1 + 9:.1f},{y1e3 - 5:.1f} {gx1 + 9:.1f},{y1e3 + 5:.1f}" fill="{GREEN}"/>')
    body.append(f'<polygon points="{gx2:.1f},{y1e3:.1f} {gx2 - 9:.1f},{y1e3 - 5:.1f} {gx2 - 9:.1f},{y1e3 + 5:.1f}" fill="{GREEN}"/>')
    body.append(text(mx(5.45), y1e3 - 12, "~3.7 dB gain", 13.5, GREEN, weight="700", halo=True))

    body.append(f'<rect x="{x0}" y="{y0}" width="{pw}" height="{ph}" fill="none" stroke="{GREY}" stroke-width="1.2"/>')

    curves = [
        ("Uncoded 6-bit pixels", "#777777", "6 4", [(1, 0.294), (2, 0.205), (3, 0.130), (4, 0.0727), (5, 0.0352), (6, 0.0142), (7, 0.00463), (8, 0.00115), (9, 2.02e-4)], (6.95, 0.014, "start")),
        ("Part 2/3 hard voting", RED, "", [(1, 0.408), (2, 0.291), (3, 0.180), (4, 0.0934), (5, 0.0398), (6, 0.0121), (7, 0.00260), (8, 3.30e-4)], (3.05, 0.30, "start")),
        ("Hard FWHT (±1 bits)", ORANGE, "", [(1, 0.249), (2, 0.152), (3, 0.0804), (4, 0.0347), (5, 0.0123), (6, 0.00311), (7, 5.90e-4), (8, 6.50e-5)], (5.8, 1.3e-4, "start")),
        ("Soft FWHT (Mariner 9)", BLUE, "", [(1, 0.0811), (2, 0.0322), (3, 0.0109), (4, 0.00222), (5, 3.35e-4), (6, 2.50e-5)], (3.85, 3.2e-4, "end")),
    ]
    for name, col, dash, pts, (lx, ly, lanc) in curves:
        d_attr = f' stroke-dasharray="{dash}"' if dash else ""
        sw = 3.2 if "Soft" in name else 2.2
        body.append(
            f'<polyline fill="none" stroke="{col}" stroke-width="{sw}"{d_attr} points="'
            + " ".join(f"{mx(x):.1f},{my(y):.1f}" for x, y in pts)
            + '"/>'
        )
        for x, y in pts:
            body.append(f'<circle cx="{mx(x):.1f}" cy="{my(y):.1f}" r="3.8" fill="{col}" stroke="#fff" stroke-width="1"/>')
        body.append(text(mx(lx), my(ly), name, 13.5, col, lanc, "700" if "Soft" in name else "600", halo=True))

    open(path, "w").write(svg_wrap(w, h, body))


if __name__ == "__main__":
    fig_score_vs_penalty("figures/score_vs_penalty.svg")
    fig_square_patterns("figures/square_patterns.svg")
    fig_cube_8_patterns("figures/cube_8_patterns.svg")
    fig_fwht_square("figures/fwht_square.svg")
    fig_fwht_cube_passes("figures/fwht_cube_passes.svg")
    fig_mariner_wer("figures/mariner_wer.svg")
    print("Generated all 6 SVGs for Part 5.1")
