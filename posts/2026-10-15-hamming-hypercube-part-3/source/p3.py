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
    for c in range(16):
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
S2 = 0.42
body = text(40, 52, "Why the passes work: watch what corner 0010 has added up", size=28, weight=700, anchor='start')
body += text(40, 84, "After each pass, the green corners are the ones whose bits 0010 now holds the sum of.", size=17, color=QUIET, anchor='start')
region = {0b0010}
captions = ["pass 1: + 0011 (an edge)", "pass 2: nothing new (0010 already has a 1 here)",
            "pass 3: + 0110, 0111 (a square)", "pass 4: + 1010, 1011, 1110, 1111 (a cube)"]
S2 = 0.55
for k in range(4):
    if not 0b0010 >> k & 1:
        region |= {c | 1 << k for c in region}
    ox, top = 40 + (k % 2) * 610, 120 + (k // 2) * 470
    oy = top + 95 + 93 * S2
    roles = {c: (OK_C if c in region else 'white') for c in range(1, 16)}
    t, pos = tesseract(ox + 50, oy, S2, roles=roles, rings={0b0010: INK}, names=True, r=13, dim_others=True)
    body += t + text(ox, top + 30, f"After pass {k + 1}: " + captions[k].split(": ", 1)[1], size=19, weight=700, anchor='start')
assert region == set(unit(0b0010))
body += note(40, 1105, "The region only ever grows toward corners with more 1s, one direction at a time, so when all four", size=19)
body += note(40, 1133, "directions are done it's every corner with 1s wherever 0010 has 1s: exactly 0010's group, the whole cube.", size=19, weight=700)
open("grow.svg", "w").write(svg(1240, 1160, body))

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

# ---------------------------------------------------------------- 64 corners per step: the row
CELL, X0 = 62, 150
row_bits = [0] + [rx[c] for c in range(1, 16)]
body = text(40, 52, "Asking a question in one step: the tesseract as one row of bits", size=28, weight=700, anchor='start')
body += text(40, 84, "Number the corners 0000 to 1111 and the whole tesseract is a row of 16 bits: one machine word (a real word holds 64).", size=17, color=QUIET, anchor='start')


def strip(y, label, mask=None, colour=GREEN):
    s = text(X0 - 14, y + 38, label, size=16, weight=700, anchor='end')
    for c in range(16):
        x = X0 + c * CELL
        on = mask is not None and mask >> c & 1
        fill = '#eee' if c == 0 else (colour if on else 'white')
        op = 0.35 if on else 1
        s += f"<rect x='{x}' y='{y}' width='{CELL - 4}' height='56' rx='6' fill='{fill}' fill-opacity='{op}' stroke='{EDGE if on else '#ccc'}' stroke-width='{2.5 if on else 1}'/>"
        if mask is None:
            s += text(x + CELL / 2 - 2, y + 37, '' if c == 0 else str(row_bits[c]), size=22, weight=700)
    return s


body += strip(130, "received")
for c in range(16):
    body += text(X0 + c * CELL + CELL / 2 - 2, 120, B(c), size=13, color=QUIET)
votes_1110 = []
for i, v in enumerate([0b1110, 0b1100, 0b1010, 0b0110, 0b1000, 0b0100, 0b0010]):
    mask = (1 << v) | (1 << (v | 1))
    y = 230 + i * 62
    ones = sum(row_bits[c] for c in (v, v | 1))
    votes_1110.append(ones % 2)
    body += strip(y, f"edge {B(v)}–{B(v | 1)}", mask)
    for c in (v, v | 1):
        body += text(X0 + c * CELL + CELL / 2 - 2, y + 37, str(row_bits[c]), size=22, weight=700)
    body += text(X0 + 16 * CELL + 20, y + 37, f"{['no 1s', 'one 1', 'two 1s'][ones]} → says {ones % 2}", size=18, weight=700,
                 color=(RED if any(x in ERR for x in (v, v | 1)) else GREEN_TEXT), anchor='start')
assert votes_1110.count(1) == 4 and votes_1110.count(0) == 3      # part 2, figure 4
body += note(40, 690, "Corner 1110's seven questions from part 2. Each one: keep the two marked bits (AND with a mask), count the 1s")
body += note(40, 718, "(one popcount instruction), look at odd or even. Same seven answers, same majority: 1.", weight=700)
body += note(40, 754, "The masks are one shape slid along the row. On a 15-cube, each step handles a voting cube's lowest six directions at once.", color=QUIET)
open("row.svg", "w").write(svg(1500, 780, body))

# ---------------------------------------------------------------- one voting plan per layer
heavy = [0b1110, 0b1101, 0b1011, 0b0111]
pattern = ["111", "110", "101", "011", "100", "010", "001"]


def place(corner, p):
    """Write pattern p onto the positions where corner has 1s (highest first); 0 elsewhere."""
    pos = [k for k in range(3, -1, -1) if corner >> k & 1]
    return sum(1 << pos[i] for i, ch in enumerate(p) if ch == '1')


expected_1110 = [0b1110, 0b1100, 0b1010, 0b0110, 0b1000, 0b0100, 0b0010]   # part 2's order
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
body += note(40, 618, "Column 1110 is exactly part 2's seven edges, in the same order. So the program keeps one short plan per layer,", weight=700)
body += note(40, 646, "instead of a list of cubes for every corner: for the 15-cube code that fixes 127 errors, 8 plans instead of 16,384 lists.", weight=700)
open("pattern.svg", "w").write(svg(1240, 672, body))
print("ok", len(frames), "sweep frames")
