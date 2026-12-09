"""Tesseract figures for part 5's background section.
Run from the post folder: python3 -I source/tesseract_figs.py

The tesseract is drawn as cube.js draws it: the cube 0xyz inside, the cube 1xyz
outside, and the 8 wires 0xyz-1xyz between them. Within each cube the second bit is depth,
the third vertical, the last horizontal.
"""
PINK, RED, INK, GREY = "#d63384", "#d9363e", "#222", "#666"
BLUE, GREEN, ORANGE = "#1c7ed6", "#2b8a3e", "#f08c00"
DATA, PARITY = "#5b9bf0", "#f5b700"
FONT = 'font-family="system-ui, sans-serif"'
R = 19
name = lambda c: format(c, "04b")
weight = lambda c: bin(c).count("1")


def pos(c, cx, cy):
    """cube.js's layout for m = 4, scaled by 0.62 and centred on (cx, cy)."""
    o, d, v, h = (c >> 3) & 1, (c >> 2) & 1, (c >> 1) & 1, c & 1
    if o:
        x, y = 560 * h + 297.5 * d, 560 * v - 92.3 * d
    else:
        x, y = 190.9 + 285.6 * h + 190.1 * d, 127.6 + 285.6 * v - 73.1 * d
    k = 0.62
    return cx + k * (x - 428.75), cy + k * (y - 233.85)


def label(x, y, s, size=17, colour=GREY, anchor="middle", weight="400"):
    return (f'<text x="{x:.1f}" y="{y:.1f}" text-anchor="{anchor}" font-size="{size}" '
            f'font-weight="{weight}" fill="{colour}">{s}</text>')


def face_points(corners, P):
    """Corners of a square, in drawing order around it."""
    cs = list(corners)
    ox, oy = sum(P[c][0] for c in cs) / 4, sum(P[c][1] for c in cs) / 4
    import math
    cs.sort(key=lambda c: math.atan2(P[c][1] - oy, P[c][0] - ox))
    return " ".join(f"{P[c][0]:.1f},{P[c][1]:.1f}" for c in cs)


def tesseract(cx, cy, edges=None, faces=(), names=True, dim=()):
    """edges: (a, b) -> (colour, width, opacity); faces: [(4 corners, colour, opacity)]."""
    edges = edges or {}
    P = {c: pos(c, cx, cy) for c in range(16)}
    out = []
    for corners, colour, op in faces:
        out.append(f'<polygon points="{face_points(corners, P)}" fill="{colour}" fill-opacity="{op}" '
                   f'stroke="{colour}" stroke-width="3" stroke-linejoin="round"/>')
    drawn = []
    for a in range(16):
        for j in range(4):
            b = a | (1 << j)
            if b == a:
                continue
            colour, width, op = edges.get((a, b), (PINK, 2, 0.25))
            dash = ' stroke-dasharray="6 5"' if a == 0 else ""
            line = (f'<line x1="{P[a][0]:.1f}" y1="{P[a][1]:.1f}" x2="{P[b][0]:.1f}" y2="{P[b][1]:.1f}" '
                    f'stroke="{colour}" stroke-opacity="{op}" stroke-width="{width}" '
                    f'stroke-linecap="round"{dash}/>')
            drawn.append((width, line))
    out += [l for _, l in sorted(drawn, key=lambda t: t[0])]  # thick edges on top
    for c in range(16):
        x, y = P[c]
        op = ' opacity="0.35"' if c in dim else ""
        if c == 0:
            out.append(f'<circle cx="{x:.1f}" cy="{y:.1f}" r="{R}" fill="#fff" stroke="{GREY}" '
                       f'stroke-width="2" stroke-dasharray="4 4"/>')
        else:
            fill = PARITY if weight(c) <= 2 else DATA
            out.append(f'<circle cx="{x:.1f}" cy="{y:.1f}" r="{R}" fill="{fill}" stroke="#fff" '
                       f'stroke-width="2"{op}/>')
        if names:
            out.append(f'<g{op}>' + label(x, y + 5, name(c), 12, INK, weight="600") + '</g>')
    return out


def legend(x, y, extra=(), corners=True):
    out = []
    items = ([(PARITY, "parity", None), (DATA, "data", None), ("#fff", "removed", "dash")] if corners else []) + list(extra)
    for colour, text, kind in items:
        if kind == "line":
            out.append(f'<line x1="{x}" y1="{y - 6}" x2="{x + 28}" y2="{y - 6}" stroke="{colour}" '
                       f'stroke-width="5" stroke-linecap="round"/>')
            out.append(label(x + 36, y, text, 16, INK, "start"))
            x += 48 + 8.5 * len(text)
        else:
            dash = ' stroke-dasharray="4 4"' if kind == "dash" else ""
            stroke = GREY if kind == "dash" else "#fff"
            out.append(f'<circle cx="{x + 10}" cy="{y - 6}" r="10" fill="{colour}" stroke="{stroke}" '
                       f'stroke-width="2"{dash}/>')
            out.append(label(x + 26, y, text, 16, INK, "start"))
            x += 40 + 8.5 * len(text)
    return out


def write(path, w, h, body):
    open(path, "w").write(
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{w}" height="{h}" {FONT}>\n'
        f'<rect width="100%" height="100%" fill="#fff"/>\n' + "\n".join(body) + "\n</svg>\n")


def fig_parallel_copies(path):
    """Part 2's vote of 0111: its edge 0111-1111 and the 7 parallel copies along the first bit."""
    edges = {}
    for a in range(8):
        if a == 7:
            edges[(a, a | 8)] = (GREEN, 7, 1)
        elif a == 0:
            edges[(a, a | 8)] = (GREY, 4, 0.7)
        else:
            edges[(a, a | 8)] = (BLUE, 5, 0.9)
    cx, cy = 400, 330
    body = [label(30, 38, "Part 2: 0111 polls its parallel copies", 21, INK, "start", "700"),
            label(30, 64, "the edges along the first bit, 0xyz–1xyz", 16, GREY, "start")]
    body += tesseract(cx, cy, edges)
    body.append(label(cx, cy + 250, "inner cube: 0xyz · outer cube: 1xyz", 16, GREY))
    body += legend(30, 640, [(GREEN, "0111's own edge", "line"), (BLUE, "6 copies", "line"),
                             (GREY, "through 0000", "line")])
    write(path, 800, 665, body)


def fig_cut(path):
    """The cut: inner cube 0xyz, outer cube 1xyz, and the 8 wires between them."""
    cx, cy = 400, 330
    edges = {}
    for a in range(16):
        for j in range(3):
            b = a | (1 << j)
            if b != a:
                edges[(a, b)] = (GREY, 3, 0.7)
    for a in range(8):
        edges[(a, a | 8)] = (BLUE, 6, 1)
    body = [label(30, 38, "Cut the tesseract along the first bit", 21, INK, "start", "700"),
            label(30, 64, "two 3-cubes, joined corner to corner by 8 wires", 16, GREY, "start")]
    body += tesseract(cx, cy, edges)
    body.append(label(cx, cy + 255, "inner cube: 0xyz · outer cube: 1xyz", 16, GREY))
    body += legend(30, 640, [(BLUE, "wires", "line")])
    write(path, 800, 665, body)


def fig_back_groups(path):
    """An owner 1xyz keeps its group in the outer cube: 1100 owns the square 11**."""
    cx, cy = 400, 330
    sq = [12, 13, 15, 14]
    faces = [(sq, GREEN, 0.18)]
    edges = {}
    for a in sq:
        for b in sq:
            if a < b and weight(a ^ b) == 1:
                edges[(a, b)] = (GREEN, 7, 1)
    for a in range(8):
        edges[(a, a | 8)] = (BLUE, 3, 0.3)
    body = [label(30, 38, "Owners 1xyz: the group stays in the outer cube", 21, INK, "start", "700"),
            label(30, 64, "1100 owns 11**: the square 1100, 1101, 1110, 1111", 16, GREY, "start")]
    body += tesseract(cx, cy, edges, faces, dim=[c for c in range(1, 16) if c not in sq])
    body.append(label(cx, cy + 255, "a check on the outer cube alone → c", 18, GREEN, weight="700"))
    body += legend(30, 640, [(GREEN, "1100's group", "line"), (BLUE, "wires", "line")])
    write(path, 800, 665, body)


def fig_crossing_group(path):
    """0100's group crosses the cut: square 01** inside, 11** outside, 4 wires."""
    cx, cy = 400, 330
    front_sq, back_sq = [4, 5, 7, 6], [12, 13, 15, 14]
    faces = [(front_sq, ORANGE, 0.25), (back_sq, ORANGE, 0.12)]
    edges = {}
    for sq in (front_sq, back_sq):
        for a in sq:
            for b in sq:
                if a < b and weight(a ^ b) == 1:
                    edges[(a, b)] = (ORANGE, 5, 0.95)
    for a in range(8):
        edges[(a, a | 8)] = (BLUE, 7, 1) if a in front_sq else (BLUE, 3, 0.35)
    body = [label(30, 38, "Owners 0xyz: the group crosses the cut", 21, INK, "start", "700"),
            label(30, 64, "0100 owns *1**: the square 01** inside, 11** outside, joined by 4 wires",
                  16, GREY, "start")]
    others = [c for c in range(1, 16) if c not in front_sq + back_sq]
    body += tesseract(cx, cy, edges, faces, dim=others)
    body.append(label(cx, cy + 255, "even ⇔ both squares have the same parity → a check on u",
                      18, ORANGE, weight="700"))
    body += legend(30, 640, [(ORANGE, "crossing group", "line"), (BLUE, "its 4 wires", "line")])
    write(path, 800, 665, body)


def fmt(v):
    return "0" if v == 0 else f"{v:+.1f}".replace("-", "−")


def min_sum(a, b):
    m = min(abs(a), abs(b))
    return -m if (a < 0) != (b < 0) else m


# the walkthrough: all zeros sent, four corners wrong but shaky, 0000 removed
WALK = {c: 1.5 for c in range(16)}
WALK[0] = 0.0
for c in (0b0011, 0b0100, 0b1011, 0b1111):
    WALK[c] = -0.4
RV = 24  # corner radius when the circle holds a tally


def tesseract_values(cx, cy, values, ring=(), wires=None, dim=(), wire_text=None, r=None):
    """Corners hold tallies (red when negative), names sit above; wires: thick blue with
    optional value boxes; ring: corners circled red; dim: corners and their edges faded."""
    r = r or RV
    P = {c: pos(c, cx, cy) for c in range(16)}
    out, drawn, names = [], [], []
    for a in range(16):
        for j in range(4):
            b = a | (1 << j)
            if b == a:
                continue
            faded = a in dim or b in dim
            if j == 3 and wires:
                colour, width, op = BLUE, 6, (0.35 if faded and not wire_text else 1)
            else:
                colour, width, op = GREY, 2.5, (0.2 if faded else 0.6)
            dash = ' stroke-dasharray="6 5"' if a == 0 else ""
            drawn.append((width, f'<line x1="{P[a][0]:.1f}" y1="{P[a][1]:.1f}" x2="{P[b][0]:.1f}" '
                                 f'y2="{P[b][1]:.1f}" stroke="{colour}" stroke-opacity="{op}" '
                                 f'stroke-width="{width}" stroke-linecap="round"{dash}/>'))
    out += [l for _, l in sorted(drawn, key=lambda t: t[0])]
    for c in range(16):
        x, y = P[c]
        op = ' opacity="0.3"' if c in dim else ""
        if c == 0:
            out.append(f'<circle cx="{x:.1f}" cy="{y:.1f}" r="{r}" fill="#fff" stroke="{GREY}" '
                       f'stroke-width="2" stroke-dasharray="4 4"/>')
        else:
            stroke, sw = (RED, 5) if c in ring else (PARITY if weight(c) <= 2 else DATA, 3)
            out.append(f'<circle cx="{x:.1f}" cy="{y:.1f}" r="{r}" fill="#fff" stroke="{stroke}" '
                       f'stroke-width="{sw}"{op}/>')
        if c in values:
            v = values[c]
            out.append(f'<g{op}>' + label(x, y + 6, fmt(v), 16, RED if v < 0 else INK, weight="700") + '</g>')
        nm = label(x, y - r - 6, name(c), 13, GREY, weight="600").replace(
            "<text ", '<text stroke="#fff" stroke-width="4" paint-order="stroke" ')
        names.append(f'<g{op}>' + nm + '</g>')
    out += names
    if wire_text:
        for a, v in wire_text.items():
            b = a | 8
            mx, my = (P[a][0] + P[b][0]) / 2, (P[a][1] + P[b][1]) / 2
            out.append(f'<rect x="{mx - 24:.1f}" y="{my - 13:.1f}" width="48" height="24" rx="6" '
                       f'fill="#fff" stroke="{BLUE}" stroke-width="1.5"/>')
            out.append(label(mx, my + 5, fmt(v), 15, RED if v < 0 else BLUE, weight="700"))
    return out


def legend_values(x, y, extra=(), wrong="wrong, shaky"):
    out = []
    for colour, text, kind in [(PARITY, "parity", "ring"), (DATA, "data", "ring")] + \
            ([(RED, wrong, "ring")] if wrong else []) + list(extra):
        if kind == "line":
            out.append(f'<line x1="{x}" y1="{y - 6}" x2="{x + 28}" y2="{y - 6}" stroke="{colour}" '
                       f'stroke-width="5" stroke-linecap="round"/>')
            out.append(label(x + 36, y, text, 16, INK, "start"))
            x += 48 + 8.5 * len(text)
        else:
            out.append(f'<circle cx="{x + 10}" cy="{y - 6}" r="10" fill="#fff" stroke="{colour}" '
                       f'stroke-width="3"/>')
            out.append(label(x + 26, y, text, 16, INK, "start"))
            x += 40 + 8.5 * len(text)
    return out


SHAKY = [c for c in range(1, 16) if WALK[c] < 0]


def fig_walk_received(path):
    cx, cy = 400, 340
    body = [label(30, 38, "What arrived", 21, INK, "start", "700"),
            label(30, 64, "all zeros sent: 11 corners sure at +1.5, 4 wrong but shaky at −0.4", 16, GREY, "start")]
    body += tesseract_values(cx, cy, WALK, ring=SHAKY)
    body += legend_values(30, 660)
    write(path, 800, 685, body)


def fig_walk_fold1(path):
    cx, cy = 400, 340
    f = {a: min_sum(WALK[a], WALK[a | 8]) for a in range(8)}
    body = [label(30, 38, "Fold 1: same or opposite?", 21, INK, "start", "700"),
            label(30, 64, "each wire reads f(inner, outer); red corners are the shaky ones", 16, GREY, "start")]
    body += tesseract_values(cx, cy, {}, ring=SHAKY, wires=True, wire_text=f, r=9)
    total = sum(f.values())
    body.append(label(cx, cy + 270, f"total {fmt(total)} → same, u = 0", 19, BLUE, weight="700"))
    body += legend_values(30, 660, [(BLUE, "wires", "line")])
    write(path, 800, 685, body)


def fig_walk_combine(path):
    cx, cy = 400, 340
    g = {c: WALK[c] + WALK[c ^ 8] for c in range(8, 16)}
    ring = [c for c, v in g.items() if v < 0]
    body = [label(30, 38, "Combine: the outer cube", 21, INK, "start", "700"),
            label(30, 64, "u = 0, so each outer corner adds its inner twin's tally", 16, GREY, "start")]
    body += tesseract_values(cx, cy, g, ring=ring, wires=True, dim=range(8))
    body.append(label(cx, cy + 270, "one error left: 1011 at −0.8 (0011 and 1011 were both wrong)",
                      18, INK, weight="700"))
    body += legend_values(30, 660, [(BLUE, "wires", "line")], wrong="still wrong")
    write(path, 800, 685, body)


COMBINED = {c: WALK[c] + WALK[c ^ 8] for c in range(8, 16)}  # the outer cube after Combine


CUBE_SCALE = 0.72  # the outer cube drawn alone, closer together than inside the tesseract


def cube_values(cx, cy, values, ring=(), wire_text=None, dim=()):
    """The outer cube 1xyz alone, laid out as in the tesseract figures but shrunk by CUBE_SCALE
    (corners and text keep their size). Wires run along the second bit (depth), 10yz-11yz,
    thick blue with value boxes when wire_text is given."""
    P = {c: (cx + CUBE_SCALE * pos(c, 0, 0)[0], cy + CUBE_SCALE * pos(c, 0, 0)[1]) for c in range(8, 16)}
    out, drawn, names = [], [], []
    for a in range(8, 16):
        for j in range(3):
            b = a | (1 << j)
            if b == a:
                continue
            faded = a in dim or b in dim
            if j == 2 and wire_text is not None:
                colour, width, op = BLUE, 6, 1
            else:
                colour, width, op = GREY, 2.5, (0.2 if faded else 0.6)
            drawn.append((width, f'<line x1="{P[a][0]:.1f}" y1="{P[a][1]:.1f}" x2="{P[b][0]:.1f}" '
                                 f'y2="{P[b][1]:.1f}" stroke="{colour}" stroke-opacity="{op}" '
                                 f'stroke-width="{width}" stroke-linecap="round"/>'))
    out += [l for _, l in sorted(drawn, key=lambda t: t[0])]
    for c in range(8, 16):
        x, y = P[c]
        op = ' opacity="0.3"' if c in dim else ""
        stroke, sw = (RED, 5) if c in ring else (PARITY if weight(c) <= 2 else DATA, 3)
        out.append(f'<circle cx="{x:.1f}" cy="{y:.1f}" r="{RV}" fill="#fff"/>')
        out.append(f'<circle cx="{x:.1f}" cy="{y:.1f}" r="{RV}" fill="#fff" stroke="{stroke}" '
                   f'stroke-width="{sw}"{op}/>')
        if c in values:
            v = values[c]
            out.append(f'<g{op}>' + label(x, y + 6, fmt(v), 16, RED if v < 0 else INK, weight="700") + '</g>')
        nm = label(x, y - RV - 6, name(c), 13, GREY, weight="600").replace(
            "<text ", '<text stroke="#fff" stroke-width="4" paint-order="stroke" ')
        names.append(f'<g{op}>' + nm + '</g>')
    out += names
    if wire_text:
        for a, v in wire_text.items():
            b = a | 4
            mx, my = (P[a][0] + P[b][0]) / 2, (P[a][1] + P[b][1]) / 2
            out.append(f'<rect x="{mx - 24:.1f}" y="{my - 13:.1f}" width="48" height="24" rx="6" '
                       f'fill="#fff" stroke="{BLUE}" stroke-width="1.5"/>')
            out.append(label(mx, my + 5, fmt(v), 15, RED if v < 0 else BLUE, weight="700"))
    return out


def fig_walk_fold2(path):
    cx, cy = 280, 262
    f = {a: min_sum(COMBINED[a], COMBINED[a | 4]) for a in range(8, 12)}
    ring = [c for c, v in COMBINED.items() if v < 0]
    body = [label(30, 38, "Fold 2: the outer cube's wires", 21, INK, "start", "700"),
            label(30, 60, "10yz in front, 11yz behind; each wire reads f", 16, GREY, "start")]
    body += cube_values(cx, cy, COMBINED, ring=ring, wire_text=f)
    body.append(label(cx, cy + 205, f"total {fmt(sum(f.values()))} → same", 19, BLUE, weight="700"))
    body += legend_values(30, 505, [(BLUE, "wires", "line")], wrong="still wrong")
    write(path, 560, 525, body)


def fig_walk_combine2(path):
    cx, cy = 280, 262
    g = {c: COMBINED[c] + COMBINED[c ^ 4] for c in range(12, 16)}
    body = [label(30, 38, "Combine: the square 11yz", 21, INK, "start", "700"),
            label(30, 60, "each corner of 11yz adds its twin's tally from 10yz", 16, GREY, "start")]
    body += cube_values(cx, cy, g, wire_text={}, dim=range(8, 12))
    body.append(label(cx, cy + 205, "no error left: 1011's −0.8 lost to 1111's +1.1", 18, INK, weight="700"))
    body += legend_values(30, 505, [(BLUE, "wires", "line")], wrong=None)
    write(path, 560, 525, body)


def walk_tree(vals, path="", out=None):
    """Folding run all the way down to single corners, recording every node's tallies.
    A node's path is its lefts (0) and rights (1); a leaf is parity at <= p = 2 rights."""
    out = {} if out is None else out
    out[path] = vals
    if len(vals) == 1:
        frozen = path.count("1") <= 2
        bit = 0 if frozen else int(vals[0] < 0)
        out[path + "!"] = (frozen, bit)
        return [bit], out
    h = len(vals) // 2
    a, b = vals[:h], vals[h:]
    u, _ = walk_tree([min_sum(x, y) for x, y in zip(a, b)], path + "0", out)
    c, _ = walk_tree([y - x if ui else y + x for x, y, ui in zip(a, b, u)], path + "1", out)
    return [x ^ y for x, y in zip(u, c)] + c, out


def values_text(x, y, vals, size=15, prefix=""):
    """[v, v, ...] centred on x, negatives red."""
    parts = [f'<tspan fill="{GREY}" font-weight="400">{prefix}[</tspan>']
    for i, v in enumerate(vals):
        sep = ", " if i else ""
        parts.append(f'<tspan fill="{GREY}" font-weight="400">{sep}</tspan>'
                     f'<tspan fill="{RED if v < 0 else INK}">{fmt(round(v, 2))}</tspan>')
    parts.append(f'<tspan fill="{GREY}" font-weight="400">]</tspan>')
    return (f'<text x="{x:.1f}" y="{y:.1f}" text-anchor="middle" font-size="{size}" '
            f'font-weight="700">' + "".join(parts) + '</text>')


def fig_fold_tree(path):
    """The walkthrough's tallies flowing down the tree: left children get f (u), right
    children get g (c); the leaves are the 16 corners."""
    _, nodes = walk_tree([WALK[c] for c in range(16)])
    W, H, x0, leaf_dx = 1000, 830, 20, 60
    ys = [172, 312, 432, 542, 652]
    titles = {"": "the tesseract", "0": "Fold 1: u", "1": "Combine: c",
              "10": "Fold 2", "11": "the last square"}

    def centre(pth):
        span = 16 >> len(pth)
        i = int(pth, 2) if pth else 0
        return x0 + (i * span + span / 2) * leaf_dx, ys[len(pth)]

    def size(pth):
        n = 16 >> len(pth)
        if not pth:
            return 470, 84
        if n == 2:
            return 108, 58
        return (46 * n + 20, 58) if n > 1 else (54, 52)

    paths = [format(i, f"0{d}b") if d else "" for d in range(5) for i in range(2 ** d)]
    edges, boxes = [], []
    for pth in paths:
        if len(pth) == 4:
            continue
        x, y = centre(pth)
        _, h = size(pth)
        for side, colour, text in (("0", BLUE, "f: min-sum across the wires"),
                                   ("1", GREEN, "g: outer + inner (u = 0)")):
            cx, cy = centre(pth + side)
            _, ch = size(pth + side)
            edges.append(f'<line x1="{x:.1f}" y1="{y + h / 2:.1f}" x2="{cx:.1f}" y2="{cy - ch / 2:.1f}" '
                         f'stroke="{colour}" stroke-width="{4 if len(pth) < 2 else 3}" stroke-linecap="round"/>')
            if not pth:
                mx, my = (x + cx) / 2, (y + h / 2 + cy - ch / 2) / 2
                edges.append(label(mx + (-14 if side == "0" else 14), my, text, 17, colour,
                                   "end" if side == "0" else "start", "700"))
    order = 0
    for pth in paths:
        x, y = centre(pth)
        w, h = size(pth)
        vals = nodes[pth]
        stroke = INK if not pth else (BLUE if pth.endswith("0") else GREEN)
        if len(pth) == 4:
            c = int(pth, 2)
            frozen, bit = nodes[pth + "!"]
            dash = ' stroke-dasharray="4 4"' if c == 0 else ""
            fill = "#fff" if c == 0 else (PARITY if frozen else DATA)
            boxes.append(f'<rect x="{x - w / 2:.1f}" y="{y - h / 2:.1f}" width="{w}" height="{h}" rx="7" '
                         f'fill="{fill}" fill-opacity="{1 if c == 0 else 0.35}" stroke="{stroke}" '
                         f'stroke-width="2"{dash}/>')
            boxes.append(label(x, y - 5, name(c), 14, INK, weight="700"))
            v = vals[0]
            boxes.append(label(x, y + 16, fmt(round(v, 2)), 15, RED if v < 0 else INK, weight="700"))
            if frozen:
                boxes.append(label(x, y + h / 2 + 24, "0", 15, GREY))
            else:
                order += 1
                boxes.append(label(x, y + h / 2 + 24, f"{order}. → {bit}", 16, BLUE, weight="700"))
            continue
        boxes.append(f'<rect x="{x - w / 2:.1f}" y="{y - h / 2:.1f}" width="{w}" height="{h}" rx="9" '
                     f'fill="#fff" stroke="{stroke}" stroke-width="{2.5 if len(pth) < 2 else 2}"/>')
        pn = 2 - pth.count("1")
        layers = f"p = {pn}" if pn >= 0 else "all data"
        head = f"{titles[pth]} · {layers}" if pth in titles else f"{pth}{'*' * (4 - len(pth))} · {layers}"
        boxes.append(label(x, y - h / 2 + 22, head, [16, 16, 14, 13][len(pth)], INK, weight="700"))
        if not pth:
            boxes.append(values_text(x, y + 10, vals[:8], 15, "inner 0xyz "))
            boxes.append(values_text(x, y + 32, vals[8:], 15, "outer 1xyz "))
        else:
            boxes.append(values_text(x, y + 19, vals, 15 if len(vals) > 2 else 14))
    body = [label(20, 38, "The same steps as a tree, on the walkthrough's tallies", 23, INK, "start", "700"),
            label(20, 66, "Every node holds a word of tallies. Its left child gets f, the wire readings (u);",
                  16, GREY, "start"),
            label(20, 88, "its right child gets g, the sums (c). Every right step drops one parity layer. "
                          "Data leaves are numbered in the order they decide.", 16, GREY, "start")]
    body += edges + boxes
    body.append(label(20, 742, "0111 decides first, on the 8 wire readings of Fold 1: +5.6.", 17, INK, "start", "600"))
    body.append(label(20, 766, "1111 decides last, on +14.9: every reading in the cube, added.", 17, INK, "start", "600"))
    body += legend(20, 812, [(BLUE, "f", "line"), (GREEN, "g", "line")])
    write(path, W, H, body)

if __name__ == "__main__":
    fig_parallel_copies("figures/parallel_copies.svg")
    fig_cut("figures/cut.svg")
    fig_walk_received("figures/walk_received.svg")
    fig_walk_fold1("figures/walk_fold1.svg")
    fig_walk_combine("figures/walk_combine.svg")
    fig_walk_fold2("figures/walk_fold2.svg")
    fig_walk_combine2("figures/walk_combine2.svg")
    fig_fold_tree("figures/walk_tree.svg")
    fig_parallel_copies("figures/parallel_copies.svg")
    fig_cut("figures/cut.svg")
    fig_walk_received("figures/walk_received.svg")
    fig_walk_fold1("figures/walk_fold1.svg")
    fig_walk_combine("figures/walk_combine.svg")
