"""Draws the SVG figures for part 5 that are not charts.
Run from the post folder: python3 -I source/figures.py

The 3-cube is drawn as static/js/cube.js draws it: the first bit is depth (front 0xy,
back 1xy, shifted up and right), the middle bit is vertical, the last bit horizontal.
"""
PINK, RED, INK, GREY = "#d63384", "#d9363e", "#222", "#666"
BLUE, GREEN, ORANGE = "#1c7ed6", "#2b8a3e", "#f08c00"
DATA, PARITY = "#5b9bf0", "#f5b700"
FONT = 'font-family="system-ui, sans-serif"'
name = lambda c: format(c, "03b")

# the worked example: all zeros sent, 001 and 110 wrong but shaky, 000 removed
TALLY = {0: 0, 1: -0.3, 2: 1.5, 3: 1.2, 4: 1.4, 5: 1.1, 6: -0.2, 7: 1.6}
R = 26  # corner radius
# where each corner's name goes: (dx, dy, anchor), on a side no edge or label uses
NAME_AT = {0: (-R - 8, 6, "end"), 1: (R + 2, R + 16, "start"), 2: (-R - 8, 6, "end"),
           3: (0, R + 24, "middle"), 4: (0, -R - 10, "middle"), 5: (0, -R - 10, "middle"),
           6: (-R - 8, 6, "end"), 7: (R + 8, 6, "start")}


def fmt(v):
    return "0" if v == 0 else f"{v:+.1f}".replace("-", "−")


def min_sum(a, b):
    m = min(abs(a), abs(b))
    return -m if (a < 0) != (b < 0) else m


def pos(c, ox, oy):
    d, v, h = (c >> 2) & 1, (c >> 1) & 1, c & 1
    return ox + 230 * h + 130 * d, oy + 200 * v - 100 * d


def label(x, y, s, size=20, colour=GREY, anchor="middle", weight="400"):
    return (f'<text x="{x:.1f}" y="{y:.1f}" text-anchor="{anchor}" font-size="{size}" '
            f'font-weight="{weight}" fill="{colour}">{s}</text>')


def cube(ox, oy, text, ring=None, dim=(), wires=False, wire_text=None, face=None, faces=(), fill=None):
    """One 3-cube. text: corner -> string inside the circle; ring: corner -> stroke colour;
    dim: corners drawn faint; wires: draw the depth edges thick blue; face: corners to shade
    green; faces: [(corners, colour)] to shade; fill: corner -> circle fill."""
    ring, fill = ring or {}, fill or {}
    P = {c: pos(c, ox, oy) for c in range(8)}
    out = []
    for corners, colour in list(faces) + ([(face, GREEN)] if face else []):
        order = sorted(corners, key=lambda c: [0, 1, 3, 2].index(c & 3))
        pts = " ".join(f"{P[c][0]:.1f},{P[c][1]:.1f}" for c in order)
        out.append(f'<polygon points="{pts}" fill="{colour}" fill-opacity="0.12" stroke="{colour}" '
                   f'stroke-width="4" stroke-linejoin="round"/>')
    for c in range(8):
        for j in range(3):
            b = c ^ (1 << j)
            if b < c:
                continue
            wire = j == 2
            if wires and wire:
                colour, width, op = BLUE, 5, 0.9
            else:
                colour, width, op = PINK, 2.5, 0.3
            dash = ' stroke-dasharray="6 6"' if c == 0 else ""
            out.append(f'<line x1="{P[c][0]:.1f}" y1="{P[c][1]:.1f}" x2="{P[b][0]:.1f}" y2="{P[b][1]:.1f}" '
                       f'stroke="{colour}" stroke-opacity="{op}" stroke-width="{width}"{dash}/>')
            if wires and wire and wire_text:
                mx, my = (P[c][0] + P[b][0]) / 2, (P[c][1] + P[b][1]) / 2
                out.append(f'<rect x="{mx - 30:.1f}" y="{my - 15:.1f}" width="60" height="28" rx="6" '
                           f'fill="#fff" stroke="{BLUE}" stroke-width="1.5"/>')
                out.append(label(mx, my + 7, wire_text[c], 19, BLUE, weight="700"))
    for c in range(8):
        px, py = P[c]
        op = ' opacity="0.3"' if c in dim else ""
        if c == 0:
            out.append(f'<circle cx="{px:.1f}" cy="{py:.1f}" r="{R}" fill="#fff" stroke="{GREY}" '
                       f'stroke-opacity="0.6" stroke-width="2" stroke-dasharray="4 4"{op}/>')
        else:
            out.append(f'<circle cx="{px:.1f}" cy="{py:.1f}" r="{R}" fill="{fill.get(c, "#fff")}" '
                       f'stroke="{ring.get(c, PINK)}" stroke-width="{5 if c in ring else 2.5}"{op}/>')
        if c in text:
            colour = RED if text[c].startswith("−") else INK
            out.append(f'<g{op}>' + label(px, py + 7, text[c], 19, colour, weight="700") + '</g>')
        dx, dy, anchor = NAME_AT[c]
        out.append(f'<g{op}>' + label(px + dx, py + dy, name(c), 17, anchor=anchor) + '</g>')
    return out


def fig_fold_cube(path):
    pw, top = 480, 240
    body = []
    shaky = {c: RED for c, v in TALLY.items() if v < 0}

    # panel 1: what arrived
    ox = 100
    body.append(label(ox - 20, 40, "What arrived", 22, INK, "start", "700"))
    body.append(label(ox - 20, 68, "all zeros sent; 001 and 110 wrong, but shaky", 17, GREY, "start"))
    body += cube(ox, top, {c: fmt(v) for c, v in TALLY.items()}, ring=shaky)

    # panel 2: step 1, the wires vote on u
    ox += pw
    f = {c: min_sum(TALLY[c], TALLY[c | 4]) for c in range(4)}
    body.append(label(ox - 20, 40, "Step 1: same or opposite?", 22, INK, "start", "700"))
    body.append(label(ox - 20, 68, "each wire reads f(front, back)", 17, GREY, "start"))
    body += cube(ox, top, {}, wires=True, wire_text={c: fmt(v) for c, v in f.items()})
    total = sum(f.values())
    body.append(label(ox - 20, top + 272, f"vote: {' '.join(fmt(v) for v in f.values())} = {fmt(total)}",
                      18, INK, "start"))
    body.append(label(ox - 20, top + 300, "→ same: u = 0", 18, BLUE, "start", "700"))

    # panel 3: step 2, the back half
    ox += pw
    g = {c | 4: TALLY[c | 4] + TALLY[c] for c in range(4)}
    body.append(label(ox - 20, 40, "Step 2: the back half", 22, INK, "start", "700"))
    body.append(label(ox - 20, 68, "own reading + front partner's", 17, GREY, "start"))
    body += cube(ox, top, {c: fmt(v) for c, v in g.items()}, dim=range(4), face=[4, 5, 6, 7])
    body.append(label(ox - 20, top + 272, "all positive: back = 0000, an even count", 18, INK, "start"))
    body.append(label(ox - 20, top + 300, "front = back ⊕ u = 0000", 18, GREEN, "start", "700"))

    w, h = 100 + 3 * pw - 40, top + 320
    open(path, "w").write(
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{w}" height="{h}" {FONT}>\n'
        f'<rect width="100%" height="100%" fill="#fff"/>\n' + "\n".join(body) + "\n</svg>\n")


def fig_split_cube(path):
    """Part 1's code on the 3-cube, split into a front and a back square joined by 4 wires."""
    ox, top = 150, 170
    fill = {c: PARITY if bin(c).count("1") == 1 else DATA for c in range(1, 8)}
    body = cube(ox, top, {}, wires=True, fill=fill,
                faces=[([0, 1, 2, 3], ORANGE), ([4, 5, 6, 7], GREEN)])
    body.append(label(ox + 115, top + 262, "front half 0xy", 20, ORANGE, weight="700"))
    body.append(label(ox + 400, top - 40, "back half 1xy", 20, GREEN, "start", "700"))
    body.append(label(ox + 400, top + 60, "4 wires: 0xy–1xy", 20, BLUE, "start", "700"))
    y, x = top + 320, 40
    for colour, text, dashed in ((PARITY, "parity", False), (DATA, "data", False),
                                 ("#fff", "removed", True)):
        dash = ' stroke-dasharray="4 4"' if dashed else ""
        stroke = GREY if dashed else PINK
        body.append(f'<circle cx="{x + 12}" cy="{y - 6}" r="11" fill="{colour}" stroke="{stroke}" '
                    f'stroke-width="2"{dash}/>')
        body.append(label(x + 30, y, text, 18, INK, "start"))
        x += 140
    w, h = 720, y + 30
    open(path, "w").write(
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{w}" height="{h}" {FONT}>\n'
        f'<rect width="100%" height="100%" fill="#fff"/>\n' + "\n".join(body) + "\n</svg>\n")

def tree_walk(vals, path="", p=1, out=None):
    """The folding recursion run all the way to single corners. Records every node's
    tallies; a leaf is frozen (parity) when its path has at most p rights."""
    out = {} if out is None else out
    out[path] = vals
    if len(vals) == 1:
        frozen = path.count("1") <= p
        bits = [0 if frozen else int(vals[0] < 0)]
        out[path + "!"] = (frozen, bits[0])
        return bits, out
    h = len(vals) // 2
    a, b = vals[:h], vals[h:]
    u, _ = tree_walk([min_sum(x, y) for x, y in zip(a, b)], path + "0", p, out)
    c, _ = tree_walk([y - x if ui else y + x for x, y, ui in zip(a, b, u)], path + "1", p, out)
    return [ui ^ ci for ui, ci in zip(u, c)] + c, out


def fig_tree(out_path):
    """The 3-cube example as a binary tree: left branches min-sum, right branches add."""
    _, nodes = tree_walk([TALLY[c] for c in range(8)])
    leaf_w, cell, row_h, top = 140, 46, 120, 120
    W = 8 * leaf_w + 40
    body = []

    def centre(path):
        d = len(path)
        span = 8 >> d
        i = int(path, 2) if path else 0
        return 20 + (i * span + span / 2) * leaf_w

    def box(path):
        vals = nodes[path]
        x, y = centre(path), top + len(path) * row_h
        w = len(vals) * cell + 12
        return x, y, w

    for path in [k for k in nodes if not k.endswith("!") and len(k) < 3]:
        x, y, w = box(path)
        for side, colour, sym in (("0", BLUE, "f"), ("1", GREEN, "g")):
            cx, cy, cw = box(path + side)
            body.append(f'<line x1="{x:.1f}" y1="{y + 18:.1f}" x2="{cx:.1f}" y2="{cy - 18:.1f}" '
                        f'stroke="{colour}" stroke-width="3"/>')
            mx, my = (x + cx) / 2, (y + 18 + cy - 18) / 2
            off = -14 if side == "0" else 14
            body.append(label(mx + off, my + 6, sym, 19, colour, "end" if side == "0" else "start", "700"))
    for path in [k for k in nodes if not k.endswith("!")]:
        x, y, w = box(path)
        vals = nodes[path]
        leaf = len(path) == 3
        frozen, bit = nodes[path + "!"] if leaf else (None, None)
        fillc = (PARITY if frozen else DATA) if leaf else "#fff"
        body.append(f'<rect x="{x - w / 2:.1f}" y="{y - 18:.1f}" width="{w:.1f}" height="36" rx="6" '
                    f'fill="{fillc}" fill-opacity="{0.35 if leaf else 1}" stroke="{GREY}" stroke-width="1.5"/>')
        for i, v in enumerate(vals):
            vx = x - w / 2 + 6 + cell * (i + 0.5)
            body.append(label(vx, y + 7, fmt(round(v, 2)), 18, RED if v < 0 else INK, weight="700"))
        if leaf:
            body.append(label(x, y + 44, name(int(path, 2)), 17, GREY))
            verdict = "parity: 0" if frozen else f"data: {bit}"
            body.append(label(x, y + 68, verdict, 17, INK, weight="700"))
    body.append(label(20, 36, "The 8 corners in a row, folded down to single corners", 22, INK, "start", "700"))
    body.append(label(20, 64, "left branch f: min-sum across the wires (u);  right branch g: "
                      "add the two readings (c)", 17, GREY, "start"))
    h = top + 3 * row_h + 90
    open(out_path, "w").write(
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {h}" width="{W}" height="{h}" {FONT}>\n'
        f'<rect width="100%" height="100%" fill="#fff"/>\n' + "\n".join(body) + "\n</svg>\n")


if __name__ == "__main__":
    fig_split_cube("figures/split_cube.svg")
    fig_fold_cube("figures/fold_cube.svg")
    fig_tree("figures/fold_tree.svg")
