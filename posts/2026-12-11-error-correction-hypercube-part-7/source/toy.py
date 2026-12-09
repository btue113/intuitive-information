"""Part 7's toy code: a 4 x 4 grid, every row and every column an even-parity check.
Computes the worked example (min-sum, rows then columns) and draws its figures.
Run from the post folder: python3 -I source/toy.py
"""
INK, GREY, RED, BLUE, ORANGE, GREEN = "#222", "#666", "#d9363e", "#1c7ed6", "#f08c00", "#2b8a3e"
FONT = 'font-family="system-ui, sans-serif"'
SURE, SHAKY = 2.0, -0.5
ERRORS = [(0, 0), (0, 1), (1, 0)]


def f(vals):
    """Part 5's f, over any number of tallies: product of signs, smallest size."""
    s, m = 1, float("inf")
    for v in vals:
        s = -s if v < 0 else s
        m = min(m, abs(v))
    return s * m


ROWS = [[(r, c) for c in range(4)] for r in range(4)]
COLS = [[(r, c) for r in range(4)] for c in range(4)]


def half(ch, other, groups):
    """Each group hears channel + the other group's hint, and returns its own hint (extrinsic)."""
    ext = {}
    for g in groups:
        heard = {b: ch[b] + other.get(b, 0.0) for b in g}
        for b in g:
            ext[b] = f([heard[o] for o in g if o != b])
    return ext


def received(errors=ERRORS):
    ch = {(r, c): SURE for r in range(4) for c in range(4)}
    for b in errors:
        ch[b] = SHAKY
    return ch


def total(ch, a, b):
    return {x: ch[x] + a.get(x, 0.0) + b.get(x, 0.0) for x in ch}


def fmt(v):
    return "0" if v == 0 else f"{v:+.1f}".replace("-", "−")


def wrong(t):
    return sorted(x for x, v in t.items() if v < 0)


def trace():
    ch = received()
    a = half(ch, {}, ROWS)
    t1 = total(ch, a, {})
    b = half(ch, a, COLS)
    t2 = total(ch, a, b)
    rows_alone = total(ch, half(ch, {}, ROWS), {})
    cols_alone = total(ch, {}, half(ch, {}, COLS))
    return ch, a, t1, b, t2, rows_alone, cols_alone


# ---------- drawing ----------
def label(x, y, s, size=16, colour=GREY, anchor="middle", weight="400"):
    return (f'<text x="{x:.1f}" y="{y:.1f}" text-anchor="{anchor}" font-size="{size}" '
            f'font-weight="{weight}" fill="{colour}">{s}</text>')


def write(path, w, h, body):
    open(path, "w").write(
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{w}" height="{h}" {FONT}>\n'
        f'<rect width="100%" height="100%" fill="#fff"/>\n' + "\n".join(body) + "\n</svg>\n")


CELL = 92


def grid(x0, y0, values, hints=None, hint_name="", hint_colour=BLUE, ring=(), box=None, box_colour=ORANGE):
    """values: total tally per cell; hints: small second line per cell; ring: cells to circle."""
    out = []
    if box:
        for kind, i in box:
            if kind == "row":
                out.append(f'<rect x="{x0 - 6}" y="{y0 + i * CELL - 6}" width="{4 * CELL + 12}" height="{CELL + 12}" '
                           f'rx="10" fill="{box_colour}" fill-opacity="0.12" stroke="{box_colour}" stroke-width="3"/>')
            else:
                out.append(f'<rect x="{x0 + i * CELL - 6}" y="{y0 - 6}" width="{CELL + 12}" height="{4 * CELL + 12}" '
                           f'rx="10" fill="{box_colour}" fill-opacity="0.12" stroke="{box_colour}" stroke-width="3"/>')
    for r in range(4):
        for c in range(4):
            x, y = x0 + c * CELL, y0 + r * CELL
            v = values[(r, c)]
            bad = v < 0
            out.append(f'<rect x="{x + 4}" y="{y + 4}" width="{CELL - 8}" height="{CELL - 8}" rx="8" fill="#fff" '
                       f'stroke="{RED if (r, c) in ring else "#bbb"}" stroke-width="{4 if (r, c) in ring else 1.5}"/>')
            ty = y + CELL / 2 + (2 if hints is None else -4)
            out.append(label(x + CELL / 2, ty, fmt(v), 22, RED if bad else INK, weight="700"))
            if hints is not None and (r, c) in hints:
                h = hints[(r, c)]
                out.append(label(x + CELL / 2, y + CELL / 2 + 22, f"{hint_name} {fmt(h)}", 13,
                                 RED if h < 0 else hint_colour, weight="600"))
    for i in range(4):
        out.append(label(x0 - 18, y0 + i * CELL + CELL / 2 + 5, f"row {i}", 13, GREY, "end"))
        out.append(label(x0 + i * CELL + CELL / 2, y0 - 12, f"col {i}", 13, GREY))
    return out


def legend(x, y, items):
    out = []
    for colour, text in items:
        out.append(f'<rect x="{x}" y="{y - 14}" width="18" height="18" rx="4" fill="#fff" stroke="{colour}" stroke-width="3"/>')
        out.append(label(x + 26, y, text, 15, INK, "start"))
        x += 50 + 8 * len(text)
    return out


def fig_received(path, ch):
    body = [label(30, 36, "What arrived", 21, INK, "start", "700"),
            label(30, 60, "all zeros sent: 13 cells sure at +2.0, three wrong but shaky at −0.5", 15, GREY, "start")]
    body += grid(110, 110, ch, ring=ERRORS)
    body += legend(30, 520, [(RED, "wrong, shaky")])
    write(path, 620, 540, body)


def fig_rows(path, ch, a, t1):
    body = [label(30, 36, "Rows speak", 21, INK, "start", "700"),
            label(30, 60, "each cell: its total, and the hint its row sent (f of the other three)", 15, GREY, "start")]
    body += grid(110, 110, t1, hints=a, hint_name="row", ring=wrong(t1), box=[("row", 0), ("row", 1)])
    body.append(label(310, 510, "row 1 fixes (1,0); row 0 can't see its two errors", 16, INK, weight="700"))
    write(path, 620, 540, body)


def fig_cols(path, ch, a, b, t2):
    body = [label(30, 36, "Columns speak", 21, INK, "start", "700"),
            label(30, 60, "each column hears channel + row hints, and sends back f of the other three", 15, GREY, "start")]
    body += grid(110, 110, t2, hints=b, hint_name="col", hint_colour=GREEN, ring=wrong(t2),
                 box=[("col", 0), ("col", 1)], box_colour=GREEN)
    body.append(label(310, 510, "every cell positive: every row and column even, stop", 16, GREEN, weight="700"))
    write(path, 620, 540, body)


def fig_trap(path):
    errs = [(0, 0), (0, 1), (1, 0), (1, 1)]
    ch = received(errs)
    body = [label(30, 36, "A pattern no check can see", 21, INK, "start", "700"),
            label(30, 60, "four flips on a rectangle: every row and every column is still even", 15, GREY, "start")]
    body += grid(110, 110, ch, ring=errs, box=[("row", 0), ("row", 1)], box_colour=ORANGE)
    body.append(label(310, 510, "it is a codeword of weight 4: rows × columns = 2 × 2", 16, RED, weight="700"))
    write(path, 620, 540, body)


if __name__ == "__main__":
    ch, a, t1, b, t2, rows_alone, cols_alone = trace()
    for name, t in [("after rows", t1), ("after columns", t2), ("rows alone", rows_alone), ("columns alone", cols_alone)]:
        print(f"{name:14} wrong: {wrong(t)}")
        for r in range(4):
            print("   ", "  ".join(f"{fmt(t[(r, c)]):>5}" for c in range(4)))
    print("row hints:", {k: v for k, v in a.items() if k[0] < 2})
    print("col hints:", {k: v for k, v in b.items() if k[1] < 3})
    fig_received("figures/grid_received.svg", ch)
    fig_rows("figures/grid_rows.svg", ch, a, t1)
    fig_cols("figures/grid_cols.svg", ch, a, b, t2)
    fig_trap("figures/grid_trap.svg")
