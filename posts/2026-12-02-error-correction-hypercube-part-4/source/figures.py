"""Draws the SVG figures for part 4 and checks the claims the post makes.
Run from the post folder: python3 source/figures.py

The grid is the tesseract unfolded: the first two address bits give the column, the last two
the row. The tesseract is drawn exactly as static/js/cube.js draws it.
"""
import math
from itertools import combinations

PINK, RED, INK, GREY = "#d63384", "#d9363e", "#222", "#666"
DATA, PARITY = "#5b9bf0", "#f5b700"
BLUE, ORANGE, GREEN, PURPLE, CRIMSON = "#1c7ed6", "#f08c00", "#2b8a3e", "#7048e8", "#e03131"
FONT = 'font-family="system-ui, sans-serif"'
MONO = 'font-family="ui-monospace, SFMono-Regular, Menlo, monospace"'
name = lambda c: format(c, "04b")

# ---- the geometry ----
# A direction is three steps a, b, a ^ b. Columns and rows are straight; the three diagonal
# directions are the main diagonal of the 3x3 board of mixed steps and its two shifts.
DIRECTIONS = [
    ("Columns", BLUE, (0b0001, 0b0010, 0b0011)),
    ("Rows", ORANGE, (0b0100, 0b1000, 0b1100)),
    ("Diagonals A", GREEN, (0b0101, 0b1010, 0b1111)),
    ("Diagonals B", PURPLE, (0b0110, 0b1011, 0b1101)),
    ("Diagonals C", CRIMSON, (0b0111, 0b1001, 0b1110)),
]
SHADES = {BLUE: ["#a5d8ff", "#4dabf7", "#1c7ed6"], ORANGE: ["#ffe066", "#ffa94d", "#e8590c"],
          GREEN: ["#b2f2bb", "#51cf66", "#2b8a3e"], PURPLE: ["#d0bfff", "#9775fa", "#6741d9"],
          CRIMSON: ["#ffc9c9", "#ff8787", "#e03131"]}


def squares(steps):
    """The 4 parallel squares of a direction, the one through 0000 first."""
    out = []
    for c in range(16):
        s = frozenset([c] + [c ^ t for t in steps])
        if s not in out:
            out.append(s)
    return out


FAMILIES = [(title, colour, squares(steps)) for title, colour, steps in DIRECTIONS]
LINES = [s for _, _, fam in FAMILIES for s in fam if 0 not in s]
LINE_COLOUR = {s: colour for _, colour, fam in FAMILIES for s in fam}

DATA_CORNERS = [0b0101, 0b1010, 0b0111, 0b1011, 0b1101, 0b1110, 0b1111]
# (corner filled, another corner of the line that fills it), in encoding order
ENCODE_ORDER = [(0b1100, 0b1111), (0b0011, 0b1111),                                  # the full column and row
                (0b0001, 0b1100), (0b0010, 0b1100), (0b1000, 0b0011), (0b0100, 0b0011),  # diagonals
                (0b0110, 0b0010), (0b1001, 0b0001)]                                  # the rows with a hole
RING = [0b0001, 0b0100, 0b0110, 0b1110, 0b0101, 0b0010, 0b1000, 0b1011,
        0b0111, 0b1010, 0b0011, 0b1100, 0b1101, 0b1001, 0b1111]


def encode(data):
    word = dict(zip(DATA_CORNERS, data))
    steps = []
    for c, other in ENCODE_ORDER:
        line = next(l for l in LINES if c in l and other in l)
        word[c] = sum(word[o] for o in line if o != c) % 2
        steps.append((c, line))
    return word, steps


# The example codeword: data 1011001 on ring positions 8..14, as in the Rust code of the post.
N, PATTERN = 15, [0, 4, 12, 13]
SENT = [0, 1, 0, 0, 0, 0, 1, 1, 1, 0, 1, 1, 0, 0, 1]
WORD = {c: SENT[i] for i, c in enumerate(RING)}
EXAMPLE_DATA = [WORD[c] for c in DATA_CORNERS]
ring_line = lambda l: frozenset(RING[(l + d) % N] for d in PATTERN)


def move(c):
    """One move around the ring: first half ^= last half; last half = old first half, turned."""
    first, last = c >> 2, c & 3
    return ((first ^ last) << 2) | {0: 0, 1: 2, 2: 3, 3: 1}[first]


def fail_counts(word):
    failing = [l for l in LINES if sum(word[c] for c in l) % 2]
    return {c: sum(c in l for l in failing) for c in range(1, 16)}, len(failing)


def check():
    for _, _, steps in DIRECTIONS:
        assert steps[0] ^ steps[1] == steps[2]
    assert sorted(t for _, _, s in DIRECTIONS for t in s) == list(range(1, 16))
    assert len(LINES) == 15 and all(len(l) == 4 for l in LINES)
    assert all(len(a & b) <= 1 for a, b in combinations(LINES, 2))
    assert all(sum(c in l for l in LINES) == 4 for c in range(1, 16))
    # exactly two ways to fill the 3x3 board with three directions
    mixed = [t for t in range(1, 16) if t >> 2 and t & 3]
    rooks = [frozenset(t) for t in combinations(mixed, 3) if t[0] ^ t[1] == t[2]]
    assert len(rooks) == 6 and sum(len(a | b | c) == 9 for a, b, c in combinations(rooks, 3)) == 2
    # 128 codewords, distance 5, and the 7 data corners are free
    masks = [sum(1 << c for c in l) for l in LINES]
    words = [w for w in range(0, 1 << 16, 2) if all(bin(w & m).count("1") % 2 == 0 for m in masks)]
    assert len(words) == 128 and min(bin(w).count("1") for w in words if w) == 5
    assert len({tuple(w >> c & 1 for c in DATA_CORNERS) for w in words}) == 128
    # the five triples through 0000 have the same parity in every codeword
    for w in words:
        assert len({sum(w >> t & 1 for t in s) % 2 for _, _, s in DIRECTIONS}) == 1
    # completing 8 lines makes all 15 even
    for w in words:
        word, _ = encode([w >> c & 1 for c in DATA_CORNERS])
        assert all(word[c] == w >> c & 1 for c in range(1, 16))
    # one or two flips: flipped corners count 3 or 4, every other corner 2 or fewer
    word, _ = encode(EXAMPLE_DATA)
    for n in (1, 2):
        for flips in combinations(range(1, 16), n):
            got = dict(word)
            for c in flips:
                got[c] ^= 1
            counts, _ = fail_counts(got)
            assert all((counts[c] >= 3) == (c in flips) for c in range(1, 16))
    # the move walks RING, every fifth bead is a direction, every line is the pattern rotated
    assert all(move(RING[i]) == RING[(i + 1) % N] for i in range(N))
    assert all(move(a) ^ move(b) == move(a ^ b) for a in range(16) for b in range(16))
    assert {frozenset(RING[r + 5 * j] for j in range(3)) for r in range(5)} == {frozenset(d) for _, _, d in DIRECTIONS}
    assert {ring_line(l) for l in range(N)} == set(LINES)
    # no ring that rotates lines onto lines has the grid's 7 data corners on 7 beads in a row
    from itertools import product
    for cols in product(range(1, 16), repeat=4):
        f = lambda v: (cols[0] * (v & 1)) ^ (cols[1] * (v >> 1 & 1)) ^ (cols[2] * (v >> 2 & 1)) ^ (cols[3] * (v >> 3))
        if len({f(v) for v in range(16)}) < 16 or any(frozenset(map(f, l)) not in LINES for l in LINES):
            continue
        walk = [1]
        while f(walk[-1]) != 1:
            walk.append(f(walk[-1]))
        if len(walk) == N:
            assert all({walk[(i + j) % N] for j in range(7)} != set(DATA_CORNERS) for i in range(N))
    # the example codeword of the Rust code is the grid encoding of EXAMPLE_DATA
    assert encode(EXAMPLE_DATA)[0] == WORD and EXAMPLE_DATA == [0, 0, 1, 1, 0, 0, 1]
    # 12 straight squares are free; 105 tilted squares miss 0000
    tilted = {frozenset([c, c ^ a, c ^ b, c ^ a ^ b]) for c in range(16) for a, b in combinations(range(1, 16), 2)}
    tilted = {t for t in tilted if 0 not in t}
    assert len(tilted) == 105
    straight = [t for t in tilted if any(bin(a).count("1") == 1 for a in {x ^ y for x in t for y in t}) and
                sum(bin(a).count("1") == 1 for a in {x ^ y for x in t for y in t}) == 2]
    assert len(straight) == 18
    odd = lambda w, t: sum(w >> c & 1 for c in t) % 2
    assert sum(any(odd(w, t) for w in words) for t in straight) == 12
    # Part 2's codewords (2 parity layers) and the Hamming code are nested around this code
    rm = [w for w in range(0, 1 << 16, 2) if all(
        sum(w >> c & 1 for c in range(16) if c & v == v) % 2 == 0
        for v in range(1, 16) if bin(v).count("1") <= 2)]
    ham = [w for w in range(0, 1 << 16, 2) if all(
        sum(w >> c & 1 for c in range(16) if c & v == v) % 2 == 0 for v in (1, 2, 4, 8))]
    assert len(rm) == 32 and len(ham) == 2048 and set(rm) <= set(words) <= set(ham)


check()

# ---- drawing ----
def layout():
    pos = {}
    for c in range(16):
        o, d, v, h = (c >> 3) & 1, (c >> 2) & 1, (c >> 1) & 1, c & 1
        pos[c] = (560 * h + 297.5 * d, 560 * v - 92.3 * d) if o else \
                 (190.9 + 285.6 * h + 190.1 * d, 127.6 + 285.6 * v - 73.1 * d)
    return pos


XY = layout()
TW, TH = 1000, 800  # size of one tesseract drawing at k = 1


def hull(points):
    cx = sum(p[0] for p in points) / len(points)
    cy = sum(p[1] for p in points) / len(points)
    return sorted(points, key=lambda p: math.atan2(p[1] - cy, p[0] - cx))


def tesseract(ox, oy, k, lines=(), fill=None, text=None, ring=None, r=30, dim=(), fs=1.6, names=True, lw=None):
    """One tesseract at (ox, oy), scaled by k. lines: [(corners, colour)]; fill/text/ring:
    dicts from corner to circle fill, inner text and stroke colour."""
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
    for corners, colour in lines:
        pts = hull([P[c] for c in corners])
        d = " ".join(f"{px:.1f},{py:.1f}" for px, py in pts)
        out.append(f'<polygon points="{d}" fill="{colour}" fill-opacity="0.16" stroke="{colour}" '
                   f'stroke-width="{lw or max(2, 5 * k):.1f}" stroke-linejoin="round" stroke-linecap="round"/>')
    cx = sum(p[0] for p in P.values()) / 16
    cy = sum(p[1] for p in P.values()) / 16
    for c in range(16):
        px, py = P[c]
        rr = r * k
        if c == 0:
            out.append(f'<circle cx="{px:.1f}" cy="{py:.1f}" r="{rr:.1f}" fill="#fff" stroke="{GREY}" '
                       f'stroke-opacity="0.6" stroke-width="{max(1, 2 * k):.1f}" stroke-dasharray="4 4"/>')
        else:
            op = ' opacity="0.3"' if c in dim else ""
            out.append(f'<circle cx="{px:.1f}" cy="{py:.1f}" r="{rr:.1f}" fill="{fill.get(c, "#fff")}" '
                       f'stroke="{ring.get(c, PINK)}" stroke-width="{max(1.5, (6 if c in ring else 3) * k):.1f}"{op}/>')
            if c in text:
                out.append(f'<text x="{px:.1f}" y="{py:.1f}" dy="0.35em" text-anchor="middle" font-size="{20 * k * fs:.0f}" '
                           f'font-weight="700" fill="{INK}">{text[c]}</text>')
        if not names:
            continue
        dx, dy = px - cx, py - cy
        ln = math.hypot(dx, dy) or 1
        out.append(f'<text x="{px + dx / ln * (rr + 24 * k * fs):.1f}" y="{py + dy / ln * (rr + 15 * k * fs):.1f}" dy="0.35em" '
                   f'text-anchor="middle" font-size="{15 * k * fs:.0f}" fill="{GREY}">{name(c)}</text>')
    return out


def grid(ox, oy, s, fill=None, text=None, ring=None, badge=None, dim=(), axes=True, names=True, opacity=0.3):
    """The 4x4 grid with its bottom-left cell (0000) at (ox, oy + 3s). s is the cell size.
    fill: corner -> colour; text: corner -> large text; badge: corner -> small text top right."""
    fill, text, ring, badge = fill or {}, text or {}, ring or {}, badge or {}
    out = []
    for c in range(16):
        x, y = ox + (c >> 2) * s, oy + (3 - (c & 3)) * s
        if c == 0:
            out.append(f'<rect x="{x + 2:.1f}" y="{y + 2:.1f}" width="{s - 4}" height="{s - 4}" rx="6" fill="#fff" '
                       f'stroke="{GREY}" stroke-opacity="0.6" stroke-width="1.5" stroke-dasharray="4 4"/>')
        else:
            f = f'fill="{fill[c]}" fill-opacity="{opacity}"' if c in fill else 'fill="#fff"'
            op = ' opacity="0.35"' if c in dim else ""
            out.append(f'<g{op}><rect x="{x + 2:.1f}" y="{y + 2:.1f}" width="{s - 4}" height="{s - 4}" rx="6" {f} '
                       f'stroke="{ring.get(c, fill.get(c, PINK))}" stroke-width="{4 if c in ring else 1.5}"/></g>')
        if names:
            big = c in text
            out.append(f'<text x="{x + s / 2:.1f}" y="{y + (s * 0.24 if big else s / 2):.1f}" dy="0.35em" text-anchor="middle" '
                       f'{MONO} font-size="{s * (0.15 if big else 0.19):.0f}" fill="{GREY if big or c == 0 else INK}"'
                       f'{" opacity=" + chr(34) + "0.35" + chr(34) if c in dim else ""}>{name(c)}</text>')
        if c in text:
            out.append(f'<text x="{x + s / 2:.1f}" y="{y + s * 0.6:.1f}" dy="0.35em" text-anchor="middle" '
                       f'font-size="{s * 0.36:.0f}" font-weight="700" fill="{INK}">{text[c]}</text>')
        if c in badge:
            out.append(f'<text x="{x + s - 9:.1f}" y="{y + s - 10:.1f}" text-anchor="end" font-size="{s * 0.15:.0f}" '
                       f'fill="{GREY}">{badge[c]}</text>')
    if axes:
        for i in range(4):
            h = format(i, "02b")
            out.append(f'<text x="{ox + i * s + s / 2:.1f}" y="{oy + 4 * s + 20:.1f}" text-anchor="middle" {MONO} '
                       f'font-size="14" fill="{GREY}">{h}**</text>')
            out.append(f'<text x="{ox - 8:.1f}" y="{oy + (3 - i) * s + s / 2:.1f}" dy="0.35em" text-anchor="end" {MONO} '
                       f'font-size="14" fill="{GREY}">**{h}</text>')
    return out


def save(path, w, h, body):
    open(path, "w").write(
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w:.0f} {h:.0f}" width="{w:.0f}" height="{h:.0f}" {FONT}>\n'
        f'<rect width="100%" height="100%" fill="#fff"/>\n' + "\n".join(body) + "\n</svg>\n")


def label(x, y, s, size=16, colour=GREY, anchor="middle", weight="400"):
    return f'<text x="{x:.1f}" y="{y:.1f}" text-anchor="{anchor}" font-size="{size}" font-weight="{weight}" fill="{colour}">{s}</text>'


def pair(path, lines, ring=None, dim=(), titles=("The tesseract", "The same 16 corners, unfolded"), fill_ring=False):
    """A tesseract and the grid side by side, with the same squares coloured on both."""
    k, s = 0.56, 96
    fill = {c: colour for corners, colour in lines for c in corners if fill_ring or c not in (ring or {})}
    body = tesseract(10, 40, k, lines=lines, ring=ring, dim=dim, fill={c: f for c, f in fill.items() if fill_ring})
    gx = TW * k + 110
    body += grid(gx, 70, s, fill=fill, ring=ring, dim=dim)
    body.append(label(10 + TW * k / 2, 28, titles[0], 18, INK, weight="700"))
    body.append(label(gx + 2 * s, 28, titles[1], 18, INK, weight="700"))
    save(path, gx + 4 * s + 30, TH * k + 60, body)


def square(pattern):
    return [c for c in range(16) if all(p == "*" or p == b for p, b in zip(pattern, name(c)))]


# ---- figure: the tesseract unfolds into a grid; a column and a row through 1111 ----
def fig_unfold():
    pair("figures/unfold.svg", [(square("11**"), BLUE), (square("**11"), ORANGE)], ring={0b1111: INK})


# ---- figure: the 15 steps sorted into 5 directions ----
def fig_steps():
    s = 104
    fill = {t: colour for _, colour, steps in DIRECTIONS for t in steps}
    body = grid(70, 50, s, fill=fill, axes=False, opacity=0.38)
    body.append(f'<rect x="{70 + s - 4}" y="{50 - 4}" width="{3 * s + 8}" height="{3 * s + 8}" rx="10" fill="none" '
                f'stroke="{INK}" stroke-width="2" stroke-dasharray="7 5"/>')
    body.append(label(70 + 2.5 * s, 34, "the board: steps that change both halves", 15))
    x0 = 70 + 4 * s + 40
    for i, (title, colour, steps) in enumerate(DIRECTIONS):
        y = 84 + i * 76
        body.append(f'<rect x="{x0}" y="{y - 18}" width="26" height="26" rx="5" fill="{colour}" fill-opacity="0.38" stroke="{colour}" stroke-width="1.5"/>')
        body.append(label(x0 + 38, y - 3, title, 17, INK, "start", "700"))
        body.append(f'<text x="{x0 + 38}" y="{y + 22}" {MONO} font-size="15" fill="{GREY}">{"  ".join(name(t) for t in steps)}</text>')
    save("figures/steps.svg", x0 + 290, 50 + 4 * s + 20, body)


# ---- figure: each direction gives 4 parallel squares ----
def fig_families():
    s, gap = 54, 34
    body = []
    for i, (title, colour, fam) in enumerate(FAMILIES):
        ox = 16 + i * (4 * s + gap)
        fill = {c: SHADES[colour][j] for j, sq in enumerate(fam[1:]) for c in sq}
        fill.update({c: "#adb5bd" for c in fam[0]})
        body += grid(ox, 44, s, fill=fill, axes=False, opacity=0.75)
        body.append(label(ox + 2 * s, 28, title, 17, INK, weight="700"))
    w = 16 + 5 * (4 * s + gap)
    body.append(label(w / 2, 44 + 4 * s + 30, "Cells with the same colour are one square. Grey: the square through 0000, which is not a check.", 15))
    save("figures/families.svg", w, 44 + 4 * s + 46, body)


# ---- figure: the four lines through 1111 ----
def fig_lines_through(c):
    ls = [(sorted(l), LINE_COLOUR[l]) for l in LINES if c in l]
    covered = {x for l, _ in ls for x in l}
    pair(f"figures/lines_through_{name(c)}.svg", ls, ring={c: INK}, dim=[x for x in range(1, 16) if x not in covered],
         titles=(f"Four lines through {name(c)}", "The same four lines on the grid"))


# ---- figure: the three lines of diagonals A hold every corner but triple A ----
def fig_triple_a():
    fam = FAMILIES[2][2]
    ls = [(sorted(l), colour) for l, colour in zip(fam[1:], ("#2b8a3e", "#0c8599", "#e67700"))]
    ls.append((sorted(fam[0]), "#868e96"))
    pair("figures/triple_a.svg", ls, ring={c: INK for c in fam[0] if c}, fill_ring=True,
         titles=("Diagonals A: three lines and triple A", "12 corners on lines, 3 corners left"))


# ---- figure: the three triples, each a square through 0000 ----
def fig_triples():
    ls = [(sorted(fam[0]), colour) for _, colour, fam in FAMILIES[2:]]
    pair("figures/triples.svg", ls, fill_ring=True,
         titles=("The three triples on the tesseract", "The three triples on the grid"))


# ---- figure: edges are row and column parity; the three triples of the block ----
def fig_block():
    s = 104
    fill = {t: colour for _, colour, steps in DIRECTIONS[2:] for t in steps}
    fill.update({t: PARITY for _, _, steps in DIRECTIONS[:2] for t in steps})
    text = {t: "P" for _, _, steps in DIRECTIONS[:2] for t in steps}
    body = grid(150, 30, s, fill=fill, text=text, opacity=0.38)
    for i in range(1, 4):
        y = 30 + (3 - i) * s + s * 0.78
        body.append(f'<path d="M {150 + 3.9 * s:.0f} {y:.0f} H {150 + s * 0.75:.0f}" stroke="{GREY}" stroke-width="1.5" '
                    f'fill="none" marker-end="url(#arrow)" stroke-dasharray="5 4"/>')
        x = 150 + i * s + s * 0.2
        body.append(f'<path d="M {x:.0f} {30 + s * 0.1:.0f} V {30 + 3.25 * s:.0f}" stroke="{GREY}" stroke-width="1.5" '
                    f'fill="none" marker-end="url(#arrow)" stroke-dasharray="5 4"/>')
    body.insert(0, f'<defs><marker id="arrow" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" markerHeight="7" orient="auto">'
                   f'<path d="M0 0 L10 5 L0 10 z" fill="{GREY}"/></marker></defs>')
    x0 = 150 + 4 * s + 36
    notes = [(PARITY, "Edge corners", "parity of a row or a column"), (GREEN, "Triple A", "0101  1010  1111"),
             (PURPLE, "Triple B", "0110  1011  1101"), (CRIMSON, "Triple C", "0111  1001  1110")]
    for i, (colour, title, sub) in enumerate(notes):
        y = 90 + i * 76
        body.append(f'<rect x="{x0}" y="{y - 18}" width="26" height="26" rx="5" fill="{colour}" fill-opacity="0.38" stroke="{colour}" stroke-width="1.5"/>')
        body.append(label(x0 + 38, y - 3, title, 17, INK, "start", "700"))
        body.append(label(x0 + 38, y + 20, sub, 15, GREY, "start"))
    body.append(label(x0, 90 + 4 * 76, "The three triples must", 15, INK, "start"))
    body.append(label(x0, 90 + 4 * 76 + 20, "have the same parity.", 15, INK, "start"))
    save("figures/block.svg", x0 + 250, 30 + 4 * s + 40, body)


# ---- figure: data and parity corners for the three nested codes ----
def fig_data_parity():
    s, gap = 84, 70
    ones = lambda c: bin(c).count("1")
    codes = [("Part 1: 1 parity layer", "11 data, fixes 1 flip", lambda c: ones(c) >= 2),
             ("This post: 15 lines", "7 data, fixes 2 flips", lambda c: c in DATA_CORNERS),
             ("Part 2: 2 parity layers", "5 data, fixes 3 flips", lambda c: ones(c) >= 3)]
    body = []
    for i, (title, sub, is_data) in enumerate(codes):
        ox = 60 + i * (4 * s + gap)
        fill = {c: DATA if is_data(c) else PARITY for c in range(1, 16)}
        body += grid(ox, 66, s, fill=fill, opacity=0.5)
        body.append(label(ox + 2 * s, 26, title, 18, INK, weight="700"))
        body.append(label(ox + 2 * s, 50, sub, 15))
    w = 60 + 3 * (4 * s + gap) - gap + 20
    y = 66 + 4 * s + 52
    for x, colour, t in ((w / 2 - 110, DATA, "data"), (w / 2 + 30, PARITY, "parity")):
        body.append(f'<rect x="{x}" y="{y - 16}" width="22" height="22" rx="5" fill="{colour}" fill-opacity="0.5" stroke="{colour}" stroke-width="1.5"/>')
        body.append(label(x + 32, y + 1, t, 16, INK, "start"))
    save("figures/data_parity.svg", w, y + 20, body)


# ---- figure: encoding by completing one line at a time ----
def fig_encode():
    word, steps = encode(EXAMPLE_DATA)
    s = 104
    fill = {c: DATA if c in DATA_CORNERS else PARITY for c in range(1, 16)}
    badge = {c: f"step {i + 1}" for i, (c, _) in enumerate(steps)}
    body = grid(70, 20, s, fill=fill, text=word, badge=badge, opacity=0.5)
    save("figures/encode.svg", 70 + 4 * s + 20, 20 + 4 * s + 34, body)


# ---- figure: the eight encoding steps, one small grid for each ----
def fig_encode_steps():
    word, steps = encode(EXAMPLE_DATA)
    s, gx, gy = 72, 96, 84
    known = set(DATA_CORNERS)
    body = []
    for i, (c, line) in enumerate(steps):
        ox, oy = 60 + (i % 2) * (4 * s + gx), 56 + (i // 2) * (4 * s + gy)
        colour = LINE_COLOUR[line]
        fill = {x: DATA if x in DATA_CORNERS else PARITY for x in known}
        fill.update({x: colour for x in line})
        body += grid(ox, oy, s, fill=fill, text={x: word[x] for x in known | {c}}, ring={**{x: colour for x in line}, c: INK}, opacity=0.45)
        fam = next(t for t, _, f in FAMILIES if line in f)
        kind = {"Columns": "column", "Rows": "row"}.get(fam, fam.replace("Diagonals", "diagonal"))
        body.append(label(ox + 2 * s, oy - 30, f"Step {i + 1}: {kind} fills {name(c)}", 17, INK, weight="700"))
        others = sorted(x for x in line if x != c)
        body.append(label(ox + 2 * s, oy - 10, " ⊕ ".join(str(word[x]) for x in others) + f" = {word[c]}", 14))
        known.add(c)
    save("figures/encode_steps.svg", 60 + 2 * (4 * s + gx) - gx + 24, 56 + 4 * (4 * s + gy) - gy + 34, body)


# ---- figure: fail counts with two flips ----
def fig_two_flips():
    word, _ = encode(EXAMPLE_DATA)
    s, gap = 92, 80
    panels = [("Received: 1110 and 0011 flipped", [0b1110, 0b0011]), ("After flipping 0011 back", [0b1110])]
    body = []
    for i, (title, flips) in enumerate(panels):
        got = dict(word)
        for c in flips:
            got[c] ^= 1
        counts, nfail = fail_counts(got)
        ox = 64 + i * (4 * s + gap)
        fill = {c: RED for c in range(1, 16) if counts[c] >= 3}
        body += grid(ox, 66, s, fill=fill, text=counts, ring={c: RED for c in flips}, opacity=0.25)
        body.append(label(ox + 2 * s, 26, title, 18, INK, weight="700"))
        body.append(label(ox + 2 * s, 50, f"{nfail} of the 15 lines fail", 15))
    save("figures/two_flips.svg", 64 + 2 * (4 * s + gap) - gap + 20, 66 + 4 * s + 34, body)


# ---- figures that use ring positions ----
SHADE = ["#fff", "#fff3f3", "#fddcdc", "#f8a5a8", "#ef6b70"]
FIVE = [colour for _, colour, _ in DIRECTIONS]
BEAD = {t: colour for _, colour, steps in DIRECTIONS for t in steps}


def fig_glue():
    k = 0.5
    a, b = square("1**1"), square("*0*1")
    glued = [0b0001, 0b0011, 0b1101, 0b1111]
    panels = [("Two straight squares that share an edge", "1**1 and *0*1 are both even", [(a, BLUE), (b, ORANGE)],
               {0b1001: INK, 0b1011: INK}, {0b1001: "#ddd", 0b1011: "#ddd"}),
              ("XOR them: the shared edge cancels", "what is left is a tilted square, and it is even", [(glued, GREEN)], {}, {})]
    body = []
    for i, (title, sub, lines_, rings, fills) in enumerate(panels):
        ox = i * (TW * k + 50) + 34
        used = {c for g, _ in lines_ for c in g}
        body += tesseract(ox, 56, k, lines=lines_, ring=rings, fill=fills, r=34, fs=1.9,
                          dim=[c for c in range(1, 16) if c not in used])
        body.append(label(ox + TW * k / 2, 24, title, 19, INK, weight="700"))
        body.append(label(ox + TW * k / 2, 48, sub, 16))
    save("figures/glue.svg", len(panels) * (TW * k + 50) + 20, TH * k + 66, body)


def bead_at(cx, cy, i, rr):
    return cx + rr * math.sin(2 * math.pi * i / N), cy - rr * math.cos(2 * math.pi * i / N)


def fig_directions():
    cx, cy, R = 250, 262, 160
    body = [f'<circle cx="{cx}" cy="{cy}" r="{R}" fill="none" stroke="{PINK}" stroke-opacity="0.3" stroke-width="3"/>']
    for r in range(5):
        pts = [bead_at(cx, cy, r + 5 * j, R) for j in range(3)]
        colour = BEAD[RING[r]]
        body.append(f'<polygon points="{" ".join(f"{a:.1f},{b:.1f}" for a, b in pts)}" fill="{colour}" fill-opacity="0.08" '
                    f'stroke="{colour}" stroke-width="2.5" stroke-linejoin="round"/>')
    for i in range(N):
        px, py = bead_at(cx, cy, i, R)
        colour = BEAD[RING[i]]
        body.append(f'<circle cx="{px:.1f}" cy="{py:.1f}" r="17" fill="{colour}" stroke="{colour}" stroke-width="3"/>')
        body.append(f'<text x="{px:.1f}" y="{py:.1f}" dy="0.35em" text-anchor="middle" font-size="15" font-weight="700" fill="#fff">{i}</text>')
        lx, ly = bead_at(cx, cy, i, R + 44)
        body.append(f'<text x="{lx:.1f}" y="{ly:.1f}" dy="0.35em" text-anchor="middle" {MONO} font-size="14" fill="{GREY}">{name(RING[i])}</text>')
    body.append(label(cx, 24, "Every fifth bead is a direction", 19, INK, weight="700"))
    s, gx = 92, 540
    body += grid(gx, 70, s, fill=BEAD, opacity=0.38, badge={c: i for i, c in enumerate(RING)})
    body.append(label(gx + 2 * s, 24, "The ring position of every corner", 19, INK, weight="700"))
    save("figures/directions.svg", gx + 4 * s + 30, 500, body)


def ring(cx, cy, R, shift, title):
    out = [f'<circle cx="{cx}" cy="{cy}" r="{R}" fill="none" stroke="{PINK}" stroke-opacity="0.3" stroke-width="3"/>']
    on = [(shift + d) % N for d in PATTERN]
    colour = LINE_COLOUR[ring_line(shift)]
    pts = [bead_at(cx, cy, i, R) for i in sorted(on)]
    out.append(f'<polygon points="{" ".join(f"{a:.1f},{b:.1f}" for a, b in pts)}" fill="{colour}" fill-opacity="0.14" '
               f'stroke="{colour}" stroke-width="3" stroke-linejoin="round"/>')
    for i in range(N):
        px, py = bead_at(cx, cy, i, R)
        hit = i in on
        out.append(f'<circle cx="{px:.1f}" cy="{py:.1f}" r="17" fill="{colour if hit else "#fff"}" stroke="{colour if hit else PINK}" stroke-width="3"/>')
        out.append(f'<text x="{px:.1f}" y="{py:.1f}" dy="0.35em" text-anchor="middle" font-size="15" font-weight="700" '
                   f'fill="{"#fff" if hit else INK}">{i}</text>')
        lx, ly = bead_at(cx, cy, i, R + 44)
        out.append(f'<text x="{lx:.1f}" y="{ly:.1f}" dy="0.35em" text-anchor="middle" {MONO} font-size="14" fill="{GREY}">{name(RING[i])}</text>')
    out.append(label(cx, cy - 6, title, 17, INK, weight="700"))
    out.append(label(cx, cy + 16, "positions " + ", ".join(str(i) for i in sorted(on)), 14))
    return out


def fig_ring():
    body = ring(240, 250, 160, 0, "line 0: row **01") + ring(720, 250, 160, 1, "line 1: a diagonal B")
    body.append(label(480, 40, "move on by 1 →", 16))
    save("figures/ring.svg", 960, 490, body)


def fig_all_lines():
    k, cols = 0.26, 5
    cw, chh = TW * k + 6, TH * k + 30
    body = []
    for l in range(N):
        ox, oy = (l % cols) * cw + 7, (l // cols) * chh + 26
        corners = ring_line(l)
        colour = LINE_COLOUR[corners]
        body += tesseract(ox, oy, k, lines=[(sorted(corners), colour)], names=False, r=30, fill={c: colour for c in corners})
        body.append(label(ox + TW * k / 2, oy - 6, f"line {l}", 14))
    save("figures/all_lines.svg", cols * cw, 3 * chh, body)


def fig_counts(path, flips, order):
    """A row of tesseracts with fail counts: the received word, then after each correction."""
    k = 0.5
    words = [dict(WORD)]
    for c in flips:
        words[0][c] ^= 1
    for c in order:
        words.append({**words[-1], c: words[-1][c] ^ 1})
    titles = ["Received"] + [f"After flipping {name(c)} back" for c in order]
    body = []
    for i, w in enumerate(words):
        counts, nfail = fail_counts(w)
        ox = i * (TW * k + 50) + 34
        body += tesseract(ox, 56, k, fill={c: SHADE[counts[c]] for c in counts}, text=counts,
                          ring={c: RED for c in counts if w[c] != WORD[c]}, r=34, fs=1.9)
        body.append(label(ox + TW * k / 2, 24, titles[i], 19, INK, weight="700"))
        body.append(label(ox + TW * k / 2, 48, f"{nfail} of 15 lines fail", 16))
    save(path, len(words) * (TW * k + 50) + 20, TH * k + 60, body)


fig_glue()
fig_directions()
fig_ring()
fig_all_lines()
fig_counts("figures/two_flips_tesseract.svg", [0b1110, 0b0011], [0b0011, 0b1110])
fig_counts("figures/three_flips.svg", [0b1110, 0b1000, 0b0011], [0b0011, 0b1000])
fig_unfold()
fig_steps()
fig_families()
fig_lines_through(0b1111)
fig_lines_through(0b0110)
fig_lines_through(0b0001)
fig_triple_a()
fig_triples()
fig_block()
fig_data_parity()
fig_encode()
fig_encode_steps()
fig_two_flips()

if __name__ == "__main__":
    word, steps = encode(EXAMPLE_DATA)
    for c, line in steps:
        others = sorted(o for o in line if o != c)
        print(name(c), "=", word[c], "from", [(name(o), word[o]) for o in others], next(t for t, _, f in FAMILIES if line in f))
    for l in sorted(sorted(l) for l in LINES if 0b1111 in l):
        print("through 1111:", [name(c) for c in l])
