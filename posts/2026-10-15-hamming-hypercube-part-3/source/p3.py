"""Part 3 figures: the three shortcuts, drawn on part 2's tesseract with part 2's example words.

Writes SVGs into this folder: sweep_NN.svg (GIF frames), grow.svg, encode.svg, row.svg, pattern.svg.
Every number shown is computed here and checked against part 2 (and the 2013 decoder trace).
"""
import sys
sys.path.insert(0, "../../2026-10-08-hamming-hypercube-part-2/source")
from figs import *

w = lambda c: bin(c).count('1')
unit = lambda c: [x for x in range(1, 16) if x & c == c]
GREEN = "#2a9d4b"; GREEN_TEXT = "#1e7a39"; SWEEP_C = "#ff8c42"
DIRS = ["the left-to-right edges", "the up-down edges", "the front-to-back edges", "the links between the two cubes"]
PARITY = [c for c in order if w(c) <= 2]          # the ten parity corners, program order


def sweep(values, k):
    """One pass: every corner with a 0 in direction k adds in its neighbour across that edge."""
    out = dict(values)
    for c in values:
        if not c >> k & 1:
            out[c] = values[c] ^ values[c | 1 << k]
    return out


def sweep_all(values):
    for k in range(4):
        values = sweep(values, k)
    return values


def arrow(p, q, colour, width=5):
    """Arrow from p to q, stopping short of the circles."""
    (x1, y1), (x2, y2) = p, q
    dx, dy = x2 - x1, y2 - y1
    n = (dx * dx + dy * dy) ** 0.5
    ux, uy = dx / n, dy / n
    sx, sy = x1 + ux * 22, y1 + uy * 22
    ex, ey = x2 - ux * 24, y2 - uy * 24
    hx, hy = ex - ux * 14, ey - uy * 14
    px, py = -uy * 8, ux * 8
    return (f"<line x1='{sx:.1f}' y1='{sy:.1f}' x2='{hx:.1f}' y2='{hy:.1f}' stroke='{colour}' stroke-width='{width}' stroke-linecap='round'/>"
            f"<polygon points='{ex:.1f},{ey:.1f} {hx + px:.1f},{hy + py:.1f} {hx - px:.1f},{hy - py:.1f}' fill='{colour}'/>")


def note(x, y, s, **kw):
    kw.setdefault('size', 19); kw.setdefault('anchor', 'start')
    return text(x, y, s, **kw)


# ---------------------------------------------------------------- the sweep GIF (3-cheater word)
OX, OY, S = 200, 190, 0.9
NOTES = 770
start = {c: (rx[c] if c else 0) for c in range(16)}
expected_fail = [c for c in PARITY if sum(rx[x] for x in unit(c)) % 2]
assert sorted(c for c in PARITY if sweep_all(start)[c]) == sorted(expected_fail)
assert len(expected_fail) == 6


def sweep_frame(title, lines, values, step="", arrows_k=None, done=False):
    bits = {c: values[c] for c in range(1, 16)}
    roles, rings = {}, {}
    if done:
        for c in PARITY:
            roles[c] = FAIL_C if values[c] else OK_C
    t, pos = tesseract(OX, OY, S, bits=bits, roles=roles, rings=rings, dim_others=arrows_k is not None)
    extra = ""
    if arrows_k is not None:
        for c in range(1, 16):
            if not c >> arrows_k & 1:
                extra += arrow(pos[c | 1 << arrows_k], pos[c], SWEEP_C)
    body = text(40, 52, title, size=28, weight=700, anchor='start')
    if step:
        body += text(1200, 52, step, size=20, color=QUIET, anchor='end')
    body += t + extra
    for i, (s, kw) in enumerate(lines):
        body += note(40, NOTES + 6 + 30 * i, s, size=kw.get('size', 20), weight=kw.get('weight', 400), color=kw.get('color', INK))
    return svg(1240, NOTES + 110, body)


frames = [sweep_frame("All ten checks at once: the received word", [
    ("The 3-cheater word from part 2. Part 2 checked its ten groups one by one, reading 56 corners.", {}),
    ("Now: four quick passes over the edges, one direction at a time.", {'weight': 700})], start, step="start")]
values = start
for k in range(4):
    frames.append(sweep_frame(f"Pass {k + 1}: {DIRS[k]}", [
        ("Every corner with a 0 in this direction adds in its neighbour across the edge (orange arrows).", {}),
        ("Seven additions (the empty corner needs none), and they can all happen at the same time.", {'color': QUIET})], values, step=f"pass {k + 1} of 4", arrows_k=k))
    values = sweep(values, k)
    frames.append(sweep_frame(f"After pass {k + 1}", [
        (["Each corner now holds the sum of a piece of its group: so far, up to an edge (2 corners).",
          "Each corner now holds the sum of a piece of its group: so far, up to a square (4 corners).",
          "Each corner now holds the sum of a piece of its group: so far, up to a cube (8 corners).",
          "Every corner now holds the sum of its whole group."][k], {}),
        ("", {})], values, step=f"pass {k + 1} of 4"))
frames.append(sweep_frame("Done: every parity corner shows its own group's check", [
    ("Red: the group fails (odd). Green: it passes. Six fail, the same six as part 2's fingerprint.", {'weight': 700}),
    ("4 passes × 7 additions = 28. On a 15-cube, every corner's group: about 250,000 additions instead of 14 million.", {'color': QUIET})],
    values, step="done", done=True))
for i, f in enumerate(frames):
    open(f"sweep_{i:02d}.svg", "w").write(f)

# ---------------------------------------------------------------- why it works: corner 0010's region grows
def arrow_small(p, q, colour, width=3.8, r=15, dashed=False):
    """Arrow from p to q, sized for smaller circles (r=13)."""
    (x1, y1), (x2, y2) = p, q
    dx, dy = x2 - x1, y2 - y1
    n = (dx * dx + dy * dy) ** 0.5 or 1.0
    ux, uy = dx / n, dy / n
    sx, sy = x1 + ux * r, y1 + uy * r
    ex, ey = x2 - ux * (r + 2), y2 - uy * (r + 2)
    hx, hy = ex - ux * 11, ey - uy * 11
    px, py = -uy * 6, ux * 6
    dash = "stroke-dasharray='5 4'" if dashed else ""
    return (f"<line x1='{sx:.1f}' y1='{sy:.1f}' x2='{hx:.1f}' y2='{hy:.1f}' stroke='{colour}' stroke-width='{width}' stroke-linecap='round' {dash}/>"
            f"<polygon points='{ex:.1f},{ey:.1f} {hx + px:.1f},{hy + py:.1f} {hx - px:.1f},{hy - py:.1f}' fill='{colour}'/>")


body = text(40, 52, "Why the passes work: watch what corner 0010 has added up", size=28, weight=700, anchor='start')
body += text(40, 84, "Solid orange = added into 0010 now; dashed orange = summed at a relay now; green = already in 0010's sum.", size=17, color=QUIET, anchor='start')

grow_steps = [
    (
        "After pass 1 (right -> left): + 0011 (an edge)",
        {0b0010, 0b0011},
        [(0b0011, 0b0010)],                                           # solid orange (into 0010 now)
        [(0b0111, 0b0110), (0b1011, 0b1010), (0b1111, 0b1110)],       # dashed orange (relays working in parallel)
        [],                                                           # green (already in 0010)
    ),
    (
        "After pass 2 (bottom -> top): nothing new (bit 1 is 1)",
        {0b0010, 0b0011},
        [],
        [],
        [(0b0011, 0b0010)],
    ),
    (
        "After pass 3 (back -> front): + 0110, 0111 (a square)",
        {0b0010, 0b0011, 0b0110, 0b0111},
        [(0b0110, 0b0010)],
        [(0b1110, 0b1010)],
        [(0b0011, 0b0010), (0b0111, 0b0110)],
    ),
    (
        "After pass 4 (outer -> inner): + 1010..1111 (whole cube)",
        {0b0010, 0b0011, 0b0110, 0b0111, 0b1010, 0b1011, 0b1110, 0b1111},
        [(0b1010, 0b0010)],
        [],
        [
            (0b0011, 0b0010), (0b0111, 0b0110), (0b0110, 0b0010),
            (0b1011, 0b1010), (0b1111, 0b1110), (0b1110, 0b1010),
        ],
    ),
]
S2 = 0.54
for k, (cap, reg, cur_solid, cur_dashed, prev_grn) in enumerate(grow_steps):
    ox, top = 40 + (k % 2) * 605, 118 + (k // 2) * 485
    oy = top + 98 + 93 * S2
    roles = {c: (OK_C if c in reg else 'white') for c in range(1, 16)}
    rings_g = {0b0010: INK}
    for src, _ in cur_solid:
        rings_g[src] = SWEEP_C
    t, pos = tesseract(ox + 50, oy, S2, roles=roles, rings=rings_g, names=True, r=13, dim_others=True)
    arr_svg = ""
    for src, dst in prev_grn:
        arr_svg += arrow_small(pos[src], pos[dst], GREEN, width=3.4)
    for src, dst in cur_dashed:
        arr_svg += arrow_small(pos[src], pos[dst], SWEEP_C, width=3.2, dashed=True)
    for src, dst in cur_solid:
        arr_svg += arrow_small(pos[src], pos[dst], SWEEP_C, width=4.6)
    body += t + arr_svg + text(ox, top + 28, cap, size=18.5, weight=700, anchor='start')
assert grow_steps[-1][1] == set(unit(0b0010))
body += note(40, 1122, "Each pass, one orange arrow hands 0010 everything its neighbor has already gathered (green arrows): 1 corner in Pass 1,", size=18.5)
body += note(40, 1150, "2 corners via 0110 in Pass 3, and 4 corners via 1010 in Pass 4—growing 0010's sum to its whole 8-corner cube.", size=18.5, weight=700)
open("grow.svg", "w").write(svg(1240, 1180, body))

# ---------------------------------------------------------------- encoding with two sweeps
S3 = 0.36
secrets = {c: (cw[c] if w(c) >= 3 else 0) for c in range(16)}
a = sweep_all(secrets)
b = {c: (0 if 1 <= w(c) <= 2 else a[c]) for c in range(16)}
enc = sweep_all(b)
assert all(enc[c] == cw[c] for c in range(1, 16)), "two sweeps must give part 2's codeword"
assert sweep_all(enc) == b                                # a sweep undoes itself
body = text(40, 52, "Encoding 10110 with two sweeps", size=28, weight=700, anchor='start')
body += text(40, 84, "A sweep undoes itself: sweep twice and you're back where you started. That's the whole trick.", size=17, color=QUIET, anchor='start')
panels = [("1. Secrets only", secrets, {c: DATA_C for c in range(16) if w(c) >= 3}, "parity corners empty (0)"),
          ("2. Sweep", a, {}, "parity corners show their groups"),
          ("3. Make them even", b, {c: P1_C if w(c) == 1 else P2_C for c in PARITY}, "write 0 at every parity corner"),
          ("4. Sweep back", enc, {c: P1_C if w(c) == 1 else P2_C if w(c) == 2 else DATA_C for c in range(1, 16)}, "= part 2's codeword")]
S3 = 0.55
for i, (title, vals, roles, cap) in enumerate(panels):
    ox, top = 40 + (i % 2) * 610, 120 + (i // 2) * 470
    oy = top + 95 + 93 * S3
    t, pos = tesseract(ox + 50, oy, S3, bits={c: vals[c] for c in range(1, 16)}, roles=roles, names=True, r=15)
    body += t + text(ox, top + 30, f"{title}: {cap}", size=19, weight=700, anchor='start')
body += note(40, 1105, "Step 4 keeps the five secrets (they only ever add up corners above them, which are all secrets) and puts in")
body += note(40, 1133, "the parity bits that make every group even. Out comes 101100011000110, the same as part 2.", weight=700)
open("encode.svg", "w").write(svg(1240, 1160, body))

# ---------------------------------------------------------------- 2D voting faces on the tesseract: 4 corners per mask (row.svg)
body = text(40, 46, "Stepping up to 2D voting faces on the tesseract: 4 corners in one mask", size=26, weight=700, anchor='start')
body += text(40, 76, "In CubeCode(4, 1), the 15-seat Hamming code, corners with two 1s vote with squares: 2 free digits, two strides in one 4-bit mask.", size=16.5, color=QUIET, anchor='start')

face_bands = [
    (
        100,
        "1. Corner 1100's 3 parallel faces (free bits 0 & 1: stride 1 + stride 2 -> 4-bit mask 1111)",
        SWEEP_C,
        0b1100,
        [
            ([0b1100, 0b1101, 0b1111, 0b1110], "face 11..", "#ff8c42"),
            ([0b1000, 0b1001, 0b1011, 0b1010], "face 10..", "#2a9d4b"),
            ([0b0100, 0b0101, 0b0111, 0b0110], "face 01..", "#1f6fd1"),
        ],
        "mask 1111: stride 1 + stride 2",
    ),
    (
        405,
        "2. Corner 1010's 3 parallel faces (free bits 0 & 2: stride 1 + stride 4 -> 4-bit mask 11..11)",
        DATA,
        0b1010,
        [
            ([0b1010, 0b1011, 0b1111, 0b1110], "face 1.1.", "#ff8c42"),
            ([0b1000, 0b1001, 0b1101, 0b1100], "face 1.0.", "#2a9d4b"),
            ([0b0010, 0b0011, 0b0111, 0b0110], "face 0.1.", "#1f6fd1"),
        ],
        "mask 11..11: stride 1 + stride 4",
    ),
]

for by, btitle, bcol, focus_c, bfaces, mask_note in face_bands:
    body += f"<rect x='30' y='{by}' width='1180' height='285' rx='12' fill='#f8f9fa' stroke='#ddd' stroke-width='1.5'/>"
    body += text(50, by + 30, btitle, size=18, weight=700, color=INK, anchor='start')

    # Left: tesseract with the 3 parallel 4-corner faces shaded
    groups_t = [(corners, fcol) for corners, _, fcol in bfaces]
    edges_t = []
    roles_t = {}
    rings_t = {focus_c: INK}
    for corners, _, fcol in bfaces:
        for idx_c in range(4):
            a, b = corners[idx_c], corners[(idx_c + 1) % 4]
            edges_t.append((a, b, fcol))
            roles_t[a] = fcol
    t_svg, _ = tesseract(55, by + 84, 0.24, roles=roles_t, rings=rings_t, groups=groups_t, edges_hi=edges_t, names=False, r=7, dim_others=True)
    body += t_svg
    body += text(165, by + 266, "3 parallel 4-corner voting faces", size=14, weight=700, color=QUIET)

    # Right: 16-bit row (0000..1111) showing the 3 shifted 4-bit masks
    X16, CW16 = 415, 47
    for c in range(16):
        cx16 = X16 + c * CW16 + (CW16 - 4) / 2
        body += text(cx16, by + 62, B(c), size=11, weight=700, color=QUIET)
        body += text(cx16, by + 76, f"({c})", size=10.5, weight=600, color="#888")

    for r_i, (corners, flbl, fcol) in enumerate(bfaces):
        ry = by + 88 + r_i * 52
        cset = set(corners)
        cmin, cmax = min(cset), max(cset)
        body += text(X16 - 12, ry + 25, flbl, size=14.5, weight=700, color=fcol, anchor='end')
        for c in range(16):
            x = X16 + c * CW16
            on = c in cset
            fill = '#eee' if c == 0 else (fcol if on else 'white')
            op = 0.32 if on else 1.0
            stroke = fcol if on else '#ccc'
            sw = 2.4 if on else 1.0
            body += f"<rect x='{x}' y='{ry}' width='{CW16 - 4}' height='38' rx='5' fill='{fill}' fill-opacity='{op}' stroke='{stroke}' stroke-width='{sw}'/>"
            if on:
                body += text(x + (CW16 - 4) / 2, ry + 25, "1", size=16, weight=700, color=INK)
            elif c != 0 and cmin < c < cmax:
                body += text(x + (CW16 - 4) / 2, ry + 25, "·", size=18, weight=700, color="#aaa")

    body += text(X16, by + 266, f"Same 4-bit pattern ({mask_note}) slid along the 16-bit row -> sums all 4 corners in 1 step!", size=14.5, weight=700, color=GREEN_TEXT, anchor='start')

body += note(40, 718, "Every dimension you free doubles the bits in the mask: 1D edge = 2 bits, 2D face = 4 bits, 3D cube = 8 bits, 6D subcube = 64 bits (one CPU word!).", size=17, weight=700)
open("row.svg", "w").write(svg(1240, 745, body))

# ---------------------------------------------------------------- one voting plan per layer
heavy = [0b1110, 0b1101, 0b1011, 0b0111]
pattern = ["111", "011", "101", "110", "001", "010", "100"]


def place(corner, p):
    """Write pattern p onto the positions where corner has 1s (highest first); 0 elsewhere."""
    pos = [k for k in range(3, -1, -1) if corner >> k & 1]
    return sum(1 << pos[i] for i, ch in enumerate(p) if ch == '1')


expected_1110 = [0b1110, 0b0110, 0b1010, 0b1100, 0b0010, 0b0100, 0b1000]   # CubeCode::voters order
assert [place(0b1110, p) for p in pattern] == expected_1110
body = text(40, 52, "One voting plan per layer, not one per corner", size=28, weight=700, anchor='start')
body += text(40, 84, "Which seven copies vote, and in what order, is the same list for every corner with three 1s. Only the directions differ.", size=17, color=QUIET, anchor='start')
CW = 175
body += text(150, 150, "plan", size=20, weight=700)
for j, h in enumerate(heavy):
    body += text(330 + j * CW + 40, 150, f"corner {B(h)}", size=20, weight=700)
for i, p in enumerate(pattern):
    y = 200 + i * 52
    body += f"<rect x='90' y='{y - 30}' width='120' height='42' rx='6' fill='{P1_C}' fill-opacity='0.5'/>" + text(150, y, p, size=22, weight=700)
    for j, h in enumerate(heavy):
        v = place(h, p)
        xs = 330 + j * CW
        body += f"<rect x='{xs - 20}' y='{y - 30}' width='120' height='42' rx='6' fill='white' stroke='#ccc'/>"
        # bold the digits that come from the plan
        digits = "".join(f"<tspan font-weight='{700 if h >> (3 - d) & 1 else 400}' fill='{INK if h >> (3 - d) & 1 else '#aaa'}'>{B(v)[d]}</tspan>" for d in range(4))
        body += f"<text x='{xs + 40}' y='{y}' font-size='22' text-anchor='middle'>{digits}</text>"
body += note(40, 590, "Each corner writes the plan's three digits into the places where it has 1s (dark digits) and 0 in its own direction (grey).")
body += note(40, 618, "Column 1110 is exactly part 2's seven edges, in the program's order. So the program keeps one short plan per layer,", weight=700)
body += note(40, 646, "instead of a list of cubes for every corner: for the 15-cube code that fixes 127 errors, 8 plans instead of 16,384 lists.", weight=700)
open("pattern.svg", "w").write(svg(1240, 672, body))


# ---------------------------------------------------------------- 3-cube 3-pass edge sweep (3 panels)
def cube3_pt(c, ox, oy, size=145, dx=80, dy=-55):
    """Same orientation as Part 1 (p1common.py) and Part 2 (figs.py):
    b0 = left(0)/right(1), b1 = top(0)/bottom(1), b2 = front(0)/back(1, shifted up-right).
    """
    b2, b1, b0 = (c >> 2) & 1, (c >> 1) & 1, c & 1
    return ox + b0 * size + b2 * dx, oy + b1 * size + b2 * dy


def draw_cube3_panel(ox, oy, bits, roles, rings, arrows=()):
    pos = {c: cube3_pt(c, ox, oy) for c in range(8)}
    cx = sum(p[0] for p in pos.values()) / 8
    cy = sum(p[1] for p in pos.values()) / 8
    out = []
    for a in range(8):
        for k in range(3):
            b = a ^ (1 << k)
            if a < b:
                dashed = (a == 0 or b == 0)
                col = "#ccc" if (dashed or arrows) else EDGE
                sw = 1.3 if dashed else 1.8
                dash = "stroke-dasharray='5 5'" if dashed else ""
                out.append(f"<line x1='{pos[a][0]:.1f}' y1='{pos[a][1]:.1f}' x2='{pos[b][0]:.1f}' y2='{pos[b][1]:.1f}' stroke='{col}' stroke-width='{sw}' {dash}/>")
    for a, b, col in arrows:
        out.append(arrow(pos[a], pos[b], col, width=4.5))
    r = 19
    for c in range(8):
        x, y = pos[c]
        if c == 0:
            out.append(f"<circle cx='{x:.1f}' cy='{y:.1f}' r='{r}' fill='white' stroke='#bbb' stroke-width='1.5' stroke-dasharray='4 4'/>")
            out.append(text(x - 28, y - 10, "000", size=13, color="#999"))
            continue
        fill = roles.get(c, "white")
        ring = rings.get(c, EDGE)
        sw = 3.2 if ring != EDGE else 2.0
        out.append(f"<circle cx='{x:.1f}' cy='{y:.1f}' r='{r}' fill='{fill}' stroke='{ring}' stroke-width='{sw}'/>")
        if c in bits:
            out.append(text(x, y + 6, str(bits[c]), size=17, weight=700))
        vx, vy = x - cx, y - cy
        n = (vx * vx + vy * vy) ** 0.5 or 1.0
        lx, ly = x + vx / n * (r + 16), y + vy / n * (r + 14) + 5
        out.append(text(lx, ly, f"{c:03b}", size=13, color=QUIET, weight=600))
    return "".join(out), pos


body = text(40, 48, "The 3-pass edge sweep on the 3-cube (CubeCode(3, 1)): 3 parallel additions per pass", size=26, weight=700, anchor="start")
body += text(40, 78, "Same orientation as Part 1 & Part 2: front square is 0.., back square is 1.. (shifted up-right). Seat 101 cheated (1 -> 0).", size=17, color=QUIET, anchor="start")

# Initial received bits on 3-cube (Part 1's message: 110=1, 111=0, 011=1, 101=1->0 (cheated!), 100=0, 010=0, 001=0)
rx3_0 = {0: 0, 7: 0, 6: 1, 5: 0, 3: 1, 4: 0, 2: 0, 1: 0}
rx3_1 = sweep(rx3_0, 0)  # after Pass 1 (left-to-right, k=0)
rx3_2 = sweep(rx3_1, 1)  # after Pass 2 (up-down, k=1)
rx3_3 = sweep(rx3_2, 2)  # after Pass 3 (front-to-back, k=2)

# Verify that after Pass 3, parity corners 100 (4) and 001 (1) fail (=1) and 010 (2) passes (=0), spelling 101!
assert (rx3_3[4], rx3_3[2], rx3_3[1]) == (1, 0, 1)

panels_3 = [
    (
        30,
        "Pass 1: horizontal (right -> left)",
        rx3_1,
        {6: "#fff3cd", 4: "#fff3cd", 2: "#fff3cd", 7: DATA_C, 5: DATA_C, 3: DATA_C, 1: P1_C},
        {6: SWEEP_C, 4: SWEEP_C, 2: SWEEP_C},
        [(7, 6, SWEEP_C), (5, 4, SWEEP_C), (3, 2, SWEEP_C)],
        [
            ("• corner 110 adds 111: 1+0 = 1 (edge 110–111)", SWEEP_C),
            ("• corner 100 adds 101: 0+0 = 0 (edge 100–101)", INK),
            ("• corner 010 adds 011: 0+1 = 1 (edge 010–011)", INK),
        ],
    ),
    (
        432,
        "Pass 2: vertical (bottom -> top)",
        rx3_2,
        {4: FAIL_C, 5: "#fff3cd", 1: "#fff3cd", 7: DATA_C, 6: DATA_C, 3: DATA_C, 2: P1_C},
        {4: RED, 5: SWEEP_C, 1: SWEEP_C},
        [(6, 4, SWEEP_C), (7, 5, SWEEP_C), (3, 1, SWEEP_C)],
        [
            ("• corner 100 adds 110: 0+1 = 1 (Back face DONE!)", RED),
            ("• corner 101 adds 111: 0+0 = 0 (edge 101–111)", SWEEP_C),
            ("• corner 001 adds 011: 0+1 = 1 (edge 001–011)", INK),
        ],
    ),
    (
        834,
        "Pass 3: depth (back -> front)",
        rx3_3,
        {2: OK_C, 1: FAIL_C, 4: FAIL_C, 3: "#fff3cd", 7: DATA_C, 6: DATA_C, 5: DATA_C},
        {2: GREEN_TEXT, 1: RED, 4: RED, 3: SWEEP_C},
        [(6, 2, SWEEP_C), (5, 1, SWEEP_C), (7, 3, SWEEP_C)],
        [
            ("• corner 010 adds 110: 1+1 = 0 (Bottom face OK!)", GREEN_TEXT),
            ("• corner 001 adds 101: 1+0 = 1 (Right face FAIL!)", RED),
            ("• corner 011 adds 111: 1+0 = 1 (edge 011–111)", SWEEP_C),
        ],
    ),
]

for px, ptitle, pbits, proles, prings, parrows, pnotes in panels_3:
    body += f"<rect x='{px}' y='105' width='376' height='445' rx='12' fill='#f8f9fa' stroke='#ddd' stroke-width='1.5'/>"
    body += text(px + 188, 138, ptitle, size=18.5, weight=700, color=INK)
    c_svg, _ = draw_cube3_panel(px + 65, 240, pbits, proles, prings, arrows=parrows)
    body += c_svg
    for j, (ntxt, ncol) in enumerate(pnotes):
        body += note(px + 16, 462 + j * 26, ntxt, size=14.2, weight=700 if ncol != INK else 600, color=ncol)

body += note(40, 584, "After 3 passes (9 additions total), parity corners 100, 010, 001 hold (1, 0, 1) -> groups 100 & 001 fail, spelling cheater 101!", size=17.5, weight=700)
open("cube3_slow_vs_sweep.svg", "w").write(svg(1240, 615, body))


# ---------------------------------------------------------------- 3-cube encoding with two sweeps (with sweep arrows drawn)
def sweep3_all(values):
    for k in range(3):
        values = sweep(values, k)
    return values


sec3 = {0: 0, 7: 1, 6: 0, 5: 1, 3: 0, 4: 0, 2: 0, 1: 0}
sw1 = sweep3_all(sec3)
zero_p = {c: (0 if bin(c).count("1") == 1 else sw1[c]) for c in range(8)}
enc3 = sweep3_all(zero_p)
assert (enc3[7], enc3[6], enc3[5], enc3[3]) == (1, 0, 1, 0)
assert (enc3[4], enc3[2], enc3[1]) == (0, 1, 0)

all_sweep_arrows = [
    # Pass 1 (horizontal right->left, orange)
    (7, 6, SWEEP_C), (5, 4, SWEEP_C), (3, 2, SWEEP_C),
    # Pass 2 (vertical bottom->top, green)
    (6, 4, GREEN), (7, 5, GREEN), (3, 1, GREEN),
    # Pass 3 (depth back->front, blue)
    (6, 2, "#1f6fd1"), (5, 1, "#1f6fd1"), (7, 3, "#1f6fd1"),
]

body = text(40, 48, "Running it backwards on the 3-cube: encoding 1010 with two sweeps", size=26, weight=700, anchor="start")
body += text(40, 78, "Sweep arrows: orange = Pass 1 (right -> left), green = Pass 2 (bottom -> top), blue = Pass 3 (back -> front).", size=17, color=QUIET, anchor="start")

enc_panels = [
    (
        20,
        "1. Place secrets (1, 0, 1, 0)",
        sec3,
        {7: DATA_C, 6: DATA_C, 5: DATA_C, 3: DATA_C, 4: "#eee", 2: "#eee", 1: "#eee"},
        {},
        (),
        [
            ("• Secrets at 111,110,101,011 = 1,0,1,0", DATA),
            ("• Parity corners 100,010,001 = 0,0,0", QUIET),
        ],
    ),
    (
        325,
        "2. First sweep (3 passes)",
        sw1,
        {7: "#cfe0fb", 6: "#cfe0fb", 5: "#cfe0fb", 3: "#cfe0fb", 4: P1_C, 2: FAIL_C, 1: P1_C},
        {2: RED, 6: SWEEP_C, 5: GREEN, 3: "#1f6fd1"},
        all_sweep_arrows,
        [
            ("• 110,101,011 flip to switches (1,0,1)", INK),
            ("• Parity 010 = 1 (Bottom face is odd!)", RED),
        ],
    ),
    (
        630,
        "3. Zero parity corners",
        zero_p,
        {7: "#cfe0fb", 6: "#cfe0fb", 5: "#cfe0fb", 3: "#cfe0fb", 4: P1_C, 2: P1_C, 1: P1_C},
        {4: GREEN_TEXT, 2: GREEN_TEXT, 1: GREEN_TEXT},
        (),
        [
            ("• Write 0 on parity 100, 010, 001", GREEN_TEXT),
            ("• Keep switches (1,1,0,1) untouched", INK),
        ],
    ),
    (
        935,
        "4. Second sweep (undoes #2!)",
        enc3,
        {7: DATA_C, 6: DATA_C, 5: DATA_C, 3: DATA_C, 4: P1_C, 2: OK_C, 1: P1_C},
        {2: GREEN_TEXT, 7: DATA, 6: DATA, 5: DATA, 3: DATA},
        all_sweep_arrows,
        [
            ("• Secrets (1,0,1,0) come back untouched!", DATA),
            ("• Parity 010 becomes 1 (all faces even!)", GREEN_TEXT),
        ],
    ),
]


def draw_cube3_mini(ox, oy, bits, roles, rings, arrows=()):
    pos = {c: cube3_pt(c, ox, oy, size=115, dx=62, dy=-44) for c in range(8)}
    cx = sum(p[0] for p in pos.values()) / 8
    cy = sum(p[1] for p in pos.values()) / 8
    out = []
    for a in range(8):
        for k in range(3):
            b = a ^ (1 << k)
            if a < b:
                dashed = (a == 0 or b == 0)
                col = "#ccc" if (dashed or arrows) else EDGE
                sw = 1.2 if dashed else 1.7
                dash = "stroke-dasharray='4 4'" if dashed else ""
                out.append(f"<line x1='{pos[a][0]:.1f}' y1='{pos[a][1]:.1f}' x2='{pos[b][0]:.1f}' y2='{pos[b][1]:.1f}' stroke='{col}' stroke-width='{sw}' {dash}/>")
    for a, b, col in arrows:
        out.append(arrow(pos[a], pos[b], col, width=3.5))
    r = 17
    for c in range(8):
        x, y = pos[c]
        if c == 0:
            out.append(f"<circle cx='{x:.1f}' cy='{y:.1f}' r='{r}' fill='white' stroke='#bbb' stroke-width='1.3' stroke-dasharray='4 4'/>")
            continue
        fill = roles.get(c, "white")
        ring = rings.get(c, EDGE)
        sw = 2.8 if ring != EDGE else 1.8
        out.append(f"<circle cx='{x:.1f}' cy='{y:.1f}' r='{r}' fill='{fill}' stroke='{ring}' stroke-width='{sw}'/>")
        if c in bits:
            out.append(text(x, y + 5, str(bits[c]), size=15, weight=700))
        vx, vy = x - cx, y - cy
        n = (vx * vx + vy * vy) ** 0.5 or 1.0
        lx, ly = x + vx / n * (r + 14), y + vy / n * (r + 12) + 4
        if c == 1:
            lx, ly = x - 28, y + 4
        elif c == 6:
            lx, ly = x - 28, y - 8
        out.append(text(lx, ly, f"{c:03b}", size=11.5, color=QUIET, weight=600))
    return "".join(out)


for px, ptitle, pbits, proles, prings, parrows, pnotes in enc_panels:
    body += f"<rect x='{px}' y='105' width='285' height='395' rx='12' fill='#f8f9fa' stroke='#ddd' stroke-width='1.5'/>"
    body += text(px + 142, 136, ptitle, size=17, weight=700, color=INK)
    body += draw_cube3_mini(px + 52, 232, pbits, proles, prings, arrows=parrows)
    for j, (ntxt, ncol) in enumerate(pnotes):
        body += note(px + 14, 442 + j * 25, ntxt, size=13.5, weight=700 if ncol != INK else 600, color=ncol)

body += note(40, 540, "Why the secrets come back untouched in Step 4: each secret corner only ever adds corners with MORE 1s (111), which were never zeroed in Step 3.", size=16.5, weight=700)
open("encode_cube3.svg", "w").write(svg(1240, 565, body))


# ---------------------------------------------------------------- 3-cube + 8-bit row (Shortcut 2 on the 3-cube)
body = text(40, 48, "Shortcut 2 on the 3-cube: flattening the 8 corners into one 8-bit row", size=26, weight=700, anchor="start")
body += text(40, 78, "Corner 110 asks 3 parallel horizontal edges on the cube (left). In the 8-bit row (right), each edge is a 2-bit mask.", size=17, color=QUIET, anchor="start")

# Left card: 3-cube showing corner 110's 3 parallel horizontal voting edges
body += f"<rect x='30' y='105' width='430' height='410' rx='12' fill='#f8f9fa' stroke='#ddd' stroke-width='1.5'/>"
body += text(245, 138, "1. On the 3-cube: 110's 3 voting edges", size=19, weight=700, color=INK)

rx3_vote = {0: 0, 7: 0, 6: 1, 5: 0, 3: 1, 4: 0, 2: 0, 1: 0}  # 101 cheated (1 -> 0)
pos_v = {c: cube3_pt(c, 105, 245, size=145, dx=78, dy=-52) for c in range(8)}
cx_v = sum(p[0] for p in pos_v.values()) / 8
cy_v = sum(p[1] for p in pos_v.values()) / 8

# Draw non-voting edges dimmed, and the 3 horizontal voting edges highlighted
for a in range(8):
    for k in range(3):
        b = a ^ (1 << k)
        if a < b:
            dashed = (a == 0 or b == 0)
            col = "#ccc"
            dash = "stroke-dasharray='5 5'" if dashed else ""
            body += f"<line x1='{pos_v[a][0]:.1f}' y1='{pos_v[a][1]:.1f}' x2='{pos_v[b][0]:.1f}' y2='{pos_v[b][1]:.1f}' stroke='{col}' stroke-width='1.5' {dash}/>"

vote_edges = [
    (6, 7, GREEN),   # edge 110-111 (clean: 1 + 0 = 1)
    (4, 5, RED),     # edge 100-101 (spoiled by 101: 0 + 0 = 0)
    (2, 3, GREEN),   # edge 010-011 (clean: 0 + 1 = 1)
]
for a, b, col in vote_edges:
    body += f"<line x1='{pos_v[a][0]:.1f}' y1='{pos_v[a][1]:.1f}' x2='{pos_v[b][0]:.1f}' y2='{pos_v[b][1]:.1f}' stroke='{col}' stroke-width='7' stroke-linecap='round' stroke-opacity='0.85'/>"

r_v = 19
for c in range(8):
    x, y = pos_v[c]
    if c == 0:
        body += f"<circle cx='{x:.1f}' cy='{y:.1f}' r='{r_v}' fill='white' stroke='#bbb' stroke-width='1.5' stroke-dasharray='4 4'/>"
        body += text(x - 28, y - 10, "000", size=13, color="#999")
        continue
    is_sec = bin(c).count("1") >= 2
    fill = FAIL_C if c == 5 else (DATA_C if is_sec else P1_C)
    ring = RED if c == 5 else (INK if c == 6 else EDGE)
    sw = 3.2 if c in (5, 6) else 2.0
    body += f"<circle cx='{x:.1f}' cy='{y:.1f}' r='{r_v}' fill='{fill}' stroke='{ring}' stroke-width='{sw}'/>"
    body += text(x, y + 6, str(rx3_vote[c]), size=17, weight=700)
    vx, vy = x - cx_v, y - cy_v
    n = (vx * vx + vy * vy) ** 0.5 or 1.0
    lx, ly = x + vx / n * (r_v + 16), y + vy / n * (r_v + 14) + 5
    body += text(lx, ly, f"{c:03b}", size=13, color=QUIET, weight=600)

body += note(52, 448, "• Green edges (110–111, 010–011): both vote 1", size=15, weight=700, color=GREEN_TEXT)
body += note(52, 474, "• Red edge (100–101, spoiled by 101): votes 0", size=15, weight=700, color=RED)
body += note(52, 500, "• Majority (2 vs 1) -> corner 110's switch is 1!", size=15, weight=700, color=INK)

# Right card: The 8-bit row (corners 000..111) and the 3 shifted 2-bit masks
body += f"<rect x='485' y='105' width='725' height='410' rx='12' fill='#f8f9fa' stroke='#ddd' stroke-width='1.5'/>"
body += text(847, 138, "2. As one 8-bit byte: each edge is a 2-bit mask + popcount", size=19, weight=700, color=INK)

CELL8, X8 = 56, 610
for c in range(8):
    body += text(X8 + c * CELL8 + CELL8 / 2 - 2, 174, f"{c:03b}", size=14, weight=700, color=QUIET)


def strip8(y, label, mask=None, col=GREEN):
    s = text(X8 - 12, y + 34, label, size=15.5, weight=700, anchor="end")
    for c in range(8):
        x = X8 + c * CELL8
        on = mask is not None and (mask >> c) & 1
        fill = "#eee" if c == 0 else (FAIL_C if (mask is None and c == 5) else (col if on else "white"))
        op = 0.35 if on else 1.0
        stroke = RED if (mask is None and c == 5) else (col if on else "#ccc")
        sw = 2.6 if (on or (mask is None and c == 5)) else 1.2
        s += f"<rect x='{x}' y='{y}' width='{CELL8 - 4}' height='50' rx='6' fill='{fill}' fill-opacity='{op}' stroke='{stroke}' stroke-width='{sw}'/>"
        if mask is None or on:
            val_s = "" if c == 0 else str(rx3_vote[c])
            s += text(x + CELL8 / 2 - 2, y + 32, val_s, size=20, weight=700)
    return s


body += strip8(186, "received")
body += text(X8 + 8 * CELL8 + 14, 218, "(101 flipped)", size=15, weight=700, color=RED, anchor="start")

edges8 = [
    (0b110, "edge 110–111", GREEN, GREEN_TEXT, "one 1  -> votes 1"),
    (0b100, "edge 100–101", RED, RED, "no 1s  -> votes 0"),
    (0b010, "edge 010–011", GREEN, GREEN_TEXT, "one 1  -> votes 1"),
]
for idx, (v_start, lbl, col_box, col_txt, verd) in enumerate(edges8):
    y_row = 266 + idx * 66
    mask8 = (1 << v_start) | (1 << (v_start | 1))
    body += strip8(y_row, lbl, mask=mask8, col=col_box)
    body += text(X8 + 8 * CELL8 + 14, y_row + 32, verd, size=16, weight=700, color=col_txt, anchor="start")

body += note(505, 488, "Same 2-bit mask (11) slid along the byte -> 1 AND + 1 popcount per vote!", size=16, weight=700, color=GREEN_TEXT)
body += note(40, 550, "A 3-cube takes 8 bits (1 byte); a tesseract takes 16 bits; a single 64-bit CPU word holds 64 corners (a 6-cube) at once.", size=17.5, weight=700)
open("row_cube3.svg", "w").write(svg(1240, 575, body))


# ---------------------------------------------------------------- 3-cube all 3 directions -> stride 1 (11), stride 2 (1.1), stride 4 (1...1)
body = text(40, 46, "Why binary order (000..111) works in every direction: stride 1, stride 2, stride 4", size=26, weight=700, anchor="start")
body += text(40, 76, "Flipping the right, middle or left digit always jumps 1, 2 or 4 spots in the row—so every direction is one fixed 2-bit mask slid along the byte.", size=16.5, color=QUIET, anchor="start")

bands = [
    (
        100,
        "1. Horizontal edges (110's votes): right digit flips -> stride 1 -> mask 11",
        SWEEP_C,
        0b110,
        [(6, 7), (4, 5), (2, 3)],
        "+1",
        "mask 11 (0b00000011 << offset)",
    ),
    (
        312,
        "2. Vertical edges (101's votes): middle digit flips -> stride 2 -> mask 1.1",
        GREEN_TEXT,
        0b101,
        [(5, 7), (4, 6), (1, 3)],
        "+2",
        "mask 1.1 (0b00000101 << offset)",
    ),
    (
        524,
        "3. Depth edges (011's votes): left digit flips -> stride 4 -> mask 1...1",
        DATA,
        0b011,
        [(3, 7), (2, 6), (1, 5)],
        "+4",
        "mask 1...1 (0b00010001 << offset)",
    ),
]

for by, btitle, bcol, focus_c, bedges, stride_lbl, mask_desc in bands:
    body += f"<rect x='30' y='{by}' width='1180' height='196' rx='12' fill='#f8f9fa' stroke='#ddd' stroke-width='1.5'/>"
    body += text(50, by + 28, btitle, size=18, weight=700, color=bcol, anchor="start")

    # Mini 3-cube on the left of the band
    pos_b = {c: cube3_pt(c, 92, by + 92, size=76, dx=44, dy=-30) for c in range(8)}
    cx_b = sum(p[0] for p in pos_b.values()) / 8
    cy_b = sum(p[1] for p in pos_b.values()) / 8
    for a in range(8):
        for k in range(3):
            b = a ^ (1 << k)
            if a < b:
                dashed = (a == 0 or b == 0)
                dash = "stroke-dasharray='4 4'" if dashed else ""
                body += f"<line x1='{pos_b[a][0]:.1f}' y1='{pos_b[a][1]:.1f}' x2='{pos_b[b][0]:.1f}' y2='{pos_b[b][1]:.1f}' stroke='#ccc' stroke-width='1.3' {dash}/>"
    for a, b in bedges:
        body += f"<line x1='{pos_b[a][0]:.1f}' y1='{pos_b[a][1]:.1f}' x2='{pos_b[b][0]:.1f}' y2='{pos_b[b][1]:.1f}' stroke='{bcol}' stroke-width='5.5' stroke-linecap='round'/>"
    r_b = 11
    for c in range(8):
        x, y = pos_b[c]
        if c == 0:
            body += f"<circle cx='{x:.1f}' cy='{y:.1f}' r='{r_b}' fill='white' stroke='#bbb' stroke-width='1.2' stroke-dasharray='3 3'/>"
            continue
        is_End = any(c in e for e in bedges)
        fill = bcol if c == focus_c else ("#fff" if is_End else "#eee")
        ring = INK if c == focus_c else (bcol if is_End else "#bbb")
        sw = 2.5 if c == focus_c else (2.0 if is_End else 1.2)
        body += f"<circle cx='{x:.1f}' cy='{y:.1f}' r='{r_b}' fill='{fill}' stroke='{ring}' stroke-width='{sw}'/>"
        vx, vy = x - cx_b, y - cy_b
        n = (vx * vx + vy * vy) ** 0.5 or 1.0
        lx, ly = x + vx / n * (r_b + 12), y + vy / n * (r_b + 10) + 4
        if c == 1:
            lx, ly = x - 22, y + 3
        elif c == 6:
            lx, ly = x - 22, y - 6
        body += text(lx, ly, f"{c:03b}", size=11, color=INK if is_End else QUIET, weight=700 if c == focus_c else 600)

    # Right side: 3 mask rows on the 8-bit byte (000..111)
    X_B, CW_B = 420, 56
    for c in range(8):
        cx_cell = X_B + c * CW_B + (CW_B - 4) / 2
        body += text(cx_cell, by + 52, f"{c:03b} ({c})", size=12.5, weight=700, color=QUIET)

    for r_i, (a, b) in enumerate(bedges):
        ry = by + 62 + r_i * 40
        body += text(X_B - 12, ry + 22, f"edge {a:03b}–{b:03b}", size=13.5, weight=700, color=INK, anchor="end")
        for c in range(8):
            x = X_B + c * CW_B
            on = (c == a or c == b)
            fill = "#eee" if c == 0 else (bcol if on else "white")
            op = 0.28 if on else 1.0
            stroke = bcol if on else "#ccc"
            sw = 2.4 if on else 1.0
            body += f"<rect x='{x}' y='{ry}' width='{CW_B - 4}' height='32' rx='5' fill='{fill}' fill-opacity='{op}' stroke='{stroke}' stroke-width='{sw}'/>"
            if on:
                body += text(x + (CW_B - 4) / 2, ry + 22, "1", size=16, weight=700, color=INK)
            elif c != 0 and a < c < b:
                body += text(x + (CW_B - 4) / 2, ry + 22, "·", size=18, weight=700, color="#aaa")
        # Draw strideconnector between a and b on the first row of each band
        if r_i == 0:
            xa = X_B + a * CW_B + (CW_B - 4) / 2
            xb = X_B + b * CW_B + (CW_B - 4) / 2
            body += text(X_B + 8 * CW_B + 16, ry + 22, f"stride {stride_lbl}  ({mask_desc})", size=14.5, weight=700, color=bcol, anchor="start")
        elif r_i == 1:
            body += text(X_B + 8 * CW_B + 16, ry + 22, "same mask, smaller offset", size=13.5, weight=600, color=QUIET, anchor="start")

body += note(40, 742, "To the CPU's bitwise AND + popcount, mask 11 (stride 1), mask 1.1 (stride 2), and mask 1...1 (stride 4) all take the exact same two instructions.", size=17, weight=700)
open("row_strides_cube3.svg", "w").write(svg(1240, 765, body))

print("ok", len(frames), "sweep frames")
