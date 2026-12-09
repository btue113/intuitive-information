"""Generate all 3 custom SVG diagrams and charts for Part 6 (Lists, larger cubes, and the limits of folding).

Run from the post folder:
    python3 -I source/figures.py

Produces in figures/:
  1. list_fork.svg     (L = 1 trap vs L = 2 rescue on the 3-cube (8, 4))
  2. nested_fold.svg   (Flat tilting for n <= 256 vs nested Plotkin ensemble for n >= 512)
  3. rm_ladder.svg     ((128, 64) decoder ladder WER + 3.5 dB 1-thread Pareto plot)
"""
import math
from statistics import NormalDist

# Palette matching static/style.css and Parts 1-5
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

FONT = 'font-family="system-ui, -apple-system, sans-serif"'
MONO = 'font-family="ui-monospace, SFMono-Regular, Menlo, monospace"'


def fmt(v):
    if abs(v) < 1e-9:
        return "0"
    return f"{v:+.1f}".replace("-", "−")


def min_sum(a, b):
    m = min(abs(a), abs(b))
    return -m if (a < 0) != (b < 0) else m


def text(x, y, s, size=18, colour=INK, anchor="middle", weight="400", mono=False):
    ff = f" {MONO}" if mono else ""
    esc = s.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")
    return (
        f'<text x="{x:.1f}" y="{y:.1f}" text-anchor="{anchor}" font-size="{size}" '
        f'font-weight="{weight}" fill="{colour}"{ff}>{esc}</text>'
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
# Helper: 3-cube drawing (matching cube.js projection)
# -------------------------------------------------------------------------
R3 = 26
NAME3 = {
    0: (-R3 - 8, 6, "end"),
    1: (R3 + 4, R3 + 15, "start"),
    2: (-R3 - 8, 6, "end"),
    3: (0, R3 + 23, "middle"),
    4: (0, -R3 - 10, "middle"),
    5: (0, -R3 - 10, "middle"),
    6: (-R3 - 8, 6, "end"),
    7: (R3 + 8, 6, "start"),
}


def pos3(c, ox, oy, sx=220, sy=190, dx=125, dy=-95):
    d, v, h = (c >> 2) & 1, (c >> 1) & 1, c & 1
    return ox + sx * h + dx * d, oy + sy * v + dy * d


def draw_cube3(
    ox,
    oy,
    labels,
    ring=None,
    wires=False,
    wire_text=None,
    wire_col=None,
    scale=1.0,
):
    ring, wire_col = ring or {}, wire_col or {}
    r = R3 * scale
    P = {c: pos3(c, ox, oy, 220 * scale, 190 * scale, 125 * scale, -95 * scale) for c in range(8)}
    out = []
    for c in range(8):
        for j in range(3):
            b = c ^ (1 << j)
            if b < c:
                continue
            is_wire = j == 2
            if wires and is_wire:
                col = wire_col.get(c, BLUE)
                sw, op = 4.5 * scale, 0.9
            else:
                col, sw, op = PINK, 2.3 * scale, 0.28
            out.append(
                f'<line x1="{P[c][0]:.1f}" y1="{P[c][1]:.1f}" x2="{P[b][0]:.1f}" y2="{P[b][1]:.1f}" '
                f'stroke="{col}" stroke-opacity="{op}" stroke-width="{sw:.1f}"/>'
            )
            if wires and is_wire and wire_text:
                mx, my = (P[c][0] + P[b][0]) / 2, (P[c][1] + P[b][1]) / 2
                bw, bh = 58 * scale, 26 * scale
                out.append(
                    f'<rect x="{mx - bw / 2:.1f}" y="{my - bh / 2:.1f}" width="{bw:.1f}" '
                    f'height="{bh:.1f}" rx="6" fill="#fff" stroke="{col}" stroke-width="1.6"/>'
                )
                out.append(text(mx, my + 6.5 * scale, wire_text[c], 18 * scale, col, weight="700"))
    for c in range(8):
        px, py = P[c]
        stroke = ring.get(c, PINK)
        sw = (4.5 if c in ring else 2.4) * scale
        out.append(
            f'<circle cx="{px:.1f}" cy="{py:.1f}" r="{r:.1f}" fill="#fff" '
            f'stroke="{stroke}" stroke-width="{sw:.1f}"/>'
        )
        if c in labels:
            s = labels[c]
            col = RED if s.startswith("−") else INK
            out.append(text(px, py + 6.5 * scale, s, 18 * scale, col, weight="700"))
        dx, dy, anc = NAME3[c]
        out.append(text(px + dx * scale, py + dy * scale, format(c, "03b"), 15 * scale, GREY, anc, mono=True))
    return out


# -------------------------------------------------------------------------
# 1. list_fork.svg: L = 1 trap vs L = 2 rescue on (8, 4)
# -------------------------------------------------------------------------
def fig_list_fork(path):
    tallies = {0: 0.4, 1: -0.6, 2: -0.5, 3: 1.0, 4: 1.0, 5: 1.0, 6: 1.0, 7: 0.5}
    f = {c: min_sum(tallies[c], tallies[c | 4]) for c in range(4)}
    w, h = 1170, 540
    body = []

    ox, oy = 95, 225
    body.append(text(40, 36, "Step 1: a close wire vote", 21, INK, "start", "700"))
    body.append(text(40, 62, "all zeros sent; 001 (−0.6) and 010 (−0.5) wrong", 15, GREY, "start"))
    wcol = {c: RED if f[c] < 0 else BLUE for c in range(4)}
    body += draw_cube3(
        ox,
        oy,
        {c: fmt(v) for c, v in tallies.items()},
        ring={1: RED, 2: RED},
        wires=True,
        wire_text={c: fmt(v) for c, v in f.items()},
        wire_col=wcol,
        scale=0.88,
    )
    body.append(text(40, 456, "wires: +0.4  −0.6  −0.5  +0.5  =  −0.2", 16, INK, "start"))
    body.append(text(40, 484, "narrowly leans opposite (u = 1) — by just 0.2!", 16, RED, "start", "700"))

    body.append(f'<path d="M 455 250 C 500 250, 495 140, 535 140" fill="none" stroke="{RED}" stroke-width="3"/>')
    body.append(f'<polygon points="535,140 524,134 524,146" fill="{RED}"/>')
    body.append(f'<path d="M 455 250 C 500 250, 495 380, 535 380" fill="none" stroke="{GREEN}" stroke-width="3"/>')
    body.append(f'<polygon points="535,380 524,374 524,386" fill="{GREEN}"/>')

    bx, bw, bh = 545, 595, 200
    by1 = 42
    body.append(
        f'<rect x="{bx}" y="{by1}" width="{bw}" height="{bh}" rx="10" fill="#fff7f7" '
        f'stroke="{RED}" stroke-width="2.5"/>'
    )
    body.append(text(bx + 18, by1 + 32, "Branch A: u = 1 (opposite)  — greedy L = 1 commits here", 17, RED, "start", "700"))
    body.append(text(bx + 18, by1 + 62, "Step 1 cost (disagrees with +0.4, +0.5):   0.9   (in the lead!)", 15, INK, "start"))
    body.append(text(bx + 18, by1 + 92, "Step 2 back square (b − a):   100:+0.6   101:+1.6   110:+1.5   111:−0.5", 15, INK, "start"))
    body.append(text(bx + 18, by1 + 122, "Signs give 0, 0, 0, 1 (ODD): parity check flips weakest corner 111:", 15, GREY, "start"))
    body.append(text(bx + 18, by1 + 150, "Step 2 cost: +0.5    →    total cost = 0.9 + 0.5 = 1.4", 16, RED, "start", "700"))
    body.append(text(bx + 18, by1 + 178, "Returns wrong codeword 1111 0000  (exact disagreement cost = 0.4 + 1.0 = 1.4)", 14, GREY, "start"))

    by2 = 282
    body.append(
        f'<rect x="{bx}" y="{by2}" width="{bw}" height="{bh}" rx="10" fill="#f3fbf5" '
        f'stroke="{GREEN}" stroke-width="2.5"/>'
    )
    body.append(text(bx + 18, by2 + 32, "Branch B: u = 0 (same)  — kept alive by list L = 2", 17, GREEN, "start", "700"))
    body.append(text(bx + 18, by2 + 62, "Step 1 cost (disagrees with −0.6, −0.5):   1.1   (behind by 0.2)", 15, INK, "start"))
    body.append(text(bx + 18, by2 + 92, "Step 2 back square (b + a):   100:+1.4   101:+0.4   110:+0.5   111:+1.5", 15, INK, "start"))
    body.append(text(bx + 18, by2 + 122, "Signs give 0, 0, 0, 0 (EVEN): every corner agrees; zero flips needed:", 15, GREY, "start"))
    body.append(text(bx + 18, by2 + 150, "Step 2 cost: +0.0    →    total cost = 1.1 + 0.0 = 1.1  (WINNER)", 16, GREEN, "start", "700"))
    body.append(text(bx + 18, by2 + 178, "Returns true codeword 0000 0000  (exact disagreement cost = 0.6 + 0.5 = 1.1)", 14, GREY, "start"))

    open(path, "w").write(svg_wrap(w, h, body))


# -------------------------------------------------------------------------
# 2. nested_fold.svg: Flat tilting (n <= 256) vs Nested Plotkin (n >= 512)
# -------------------------------------------------------------------------
def fig_nested_fold(path):
    w, h = 1120, 470
    body = []

    def arrow(x1, y1, x2, y2, col=GREY):
        body.append(f'<line x1="{x1:.1f}" y1="{y1:.1f}" x2="{x2:.1f}" y2="{y2:.1f}" stroke="{col}" stroke-width="2.4"/>')
        ang = math.atan2(y2 - y1, x2 - x1)
        ax1 = x2 - 9 * math.cos(ang - 0.45)
        ay1 = y2 - 9 * math.sin(ang - 0.45)
        ax2 = x2 - 9 * math.cos(ang + 0.45)
        ay2 = y2 - 9 * math.sin(ang + 0.45)
        body.append(f'<polygon points="{x2:.1f},{y2:.1f} {ax1:.1f},{ay1:.1f} {ax2:.1f},{ay2:.1f}" fill="{col}"/>')

    def box(x, y, bw, bh, title_s, sub1, sub2="", bg="#f8f9fa", stroke=GREY, tcol=INK):
        body.append(f'<rect x="{x}" y="{y}" width="{bw}" height="{bh}" rx="9" fill="{bg}" stroke="{stroke}" stroke-width="2.2"/>')
        if sub2:
            body.append(text(x + bw / 2, y + 24, title_s, 14.5, tcol, weight="700"))
            body.append(text(x + bw / 2, y + 45, sub1, 13, INK))
            body.append(text(x + bw / 2, y + 65, sub2, 12.5, GREY))
        elif sub1:
            body.append(text(x + bw / 2, y + 26, title_s, 14.5, tcol, weight="700"))
            body.append(text(x + bw / 2, y + 48, sub1, 13, GREY))
        else:
            body.append(text(x + bw / 2, y + bh / 2 + 5, title_s, 14.5, tcol, weight="700"))

    body.append(text(30, 34, "Scaling to n = 512: flat tilting vs. nested Plotkin ensemble", 20, INK, "start", "700"))
    body.append(text(30, 58, "At n ≥ 512, the left half u is itself a 256-corner cube behind min_sum — so ecc-hypercube runs an inner ensemble on each half.", 14, GREY, "start"))

    # ---- Left panel: Flat ensemble (n <= 256) ----
    lx = 30
    lw = 330
    body.append(text(lx + lw / 2, 95, "Flat ensemble  (n = 128, 256)", 16.5, BLUE, weight="700"))
    box(lx + 25, 112, 280, 56, "n received tallies", "(128, 64) or (256, 163)", bg="#f1f3f5", stroke=GREY)
    arrow(lx + lw / 2, 168, lx + lw / 2, 198, BLUE)
    box(lx + 25, 198, 280, 62, "M random affine tilts  (Ax ⊕ b)", "copy 0 untilted; rest random", bg="#e7f5ff", stroke=BLUE, tcol=BLUE)
    arrow(lx + lw / 2, 260, lx + lw / 2, 290, BLUE)
    box(lx + 25, 290, 280, 62, "One list fold per copy  (L = 4 or 8)", "untilt, keep cheapest, check ML", bg="#edf7ef", stroke=GREEN, tcol=GREEN)

    body.append(text(lx + lw / 2, 386, "Fast & near-ML up to n = 256", 14, GREEN, weight="700"))
    body.append(text(lx + lw / 2, 408, "3.1 µs at n = 128 · 15–25 µs at n = 256", 13, GREY))
    body.append(text(lx + lw / 2, 430, "Breaks at n = 512: u is too big for one list", 13, RED, weight="600"))

    # Vertical divider
    body.append(f'<line x1="392" y1="84" x2="392" y2="444" stroke="{LIGHT}" stroke-width="1.8"/>')

    # ---- Right panel: Nested Plotkin ensemble (n = 512) ----
    rx = 422
    rw = 668
    body.append(text(rx + rw / 2, 95, "Nested Plotkin ensemble  (n = 512,  RM(4, 9))", 16.5, ORANGE, weight="700"))

    # Top bar: outer split
    box(rx + 64, 112, 540, 56, "Outer split: cycle all 9 axes, then random affine tilts", "splits 512 tallies into 256 inner (a) and 256 outer (b)", bg="#fff4e6", stroke=ORANGE, tcol=ORANGE)

    # Branch left -> Stage 1 (u), Branch right -> Stage 2 (c)
    arrow(rx + 200, 168, rx + 150, 204, ORANGE)
    box(rx + 10, 204, 295, 82, "1. Fold top axis: f(a, b)", "u ∈ RM(3, 8)  (weaker 256-cube)", "inner ensemble: up to 16 × L", bg="#fff5f5", stroke=RED, tcol=RED)

    # Arrow passing decoded u from Stage 1 to Stage 2
    arrow(rx + 305, 245, rx + 365, 245, INK)
    body.append(text(rx + 335, 236, "u", 14.5, INK, weight="700"))

    # Also input (a, b) into Stage 2
    arrow(rx + 485, 168, rx + 515, 204, GREEN)
    box(rx + 365, 204, 295, 82, "2. Combine: g = b ± a  (+3 dB!)", "c ∈ RM(4, 8)  (stronger 256-cube)", "inner ensemble: up to 4 × 4", bg="#edf7ef", stroke=GREEN, tcol=GREEN)

    # Both feed into Stage 3 (Rebuild)
    arrow(rx + 158, 286, rx + 265, 322, GREY)
    arrow(rx + 512, 286, rx + 405, 322, GREY)
    box(rx + 124, 322, 420, 54, "3. Rebuild (c ⊕ u, c), score & check ML certificate", "keep cheapest across copy 0 (flat) + outer splits", bg="#e7f5ff", stroke=BLUE, tcol=BLUE)

    body.append(text(rx + rw / 2, 408, "Keeps RM ahead of 5G polar on WER at n = 512 (2.48 vs. 2.62 dB)", 13.5, BLUE, weight="700"))
    body.append(text(rx + rw / 2, 430, "…but outer × inner work pushes time to 437 µs — and ~2.5 ms at n = 1024", 13, RED, weight="600"))

    open(path, "w").write(svg_wrap(w, h, body))


# -------------------------------------------------------------------------
# 3. rm_ladder.svg: (128, 64) decoder ladder (WER vs Eb/N0 + 3.5 dB Pareto)
# -------------------------------------------------------------------------
def normal_approx_wer(n, k, ebn0_db):
    sigma = math.sqrt(1.0 / (2.0 * (k / n) * 10 ** (ebn0_db / 10.0)))
    lo, hi, steps = 1.0 - 10.0 * sigma, 1.0 + 10.0 * sigma, 1200
    h = (hi - lo) / steps
    m1 = m2 = 0.0
    for j in range(steps + 1):
        y = lo + j * h
        w = 1 if j in (0, steps) else (4 if j % 2 else 2)
        pdf = math.exp(-((y - 1.0) ** 2) / (2 * sigma * sigma)) / (sigma * math.sqrt(2 * math.pi))
        a = -2.0 * y / (sigma * sigma)
        sp = (a + math.log1p(math.exp(-a))) / math.log(2) if a > 0 else math.log1p(math.exp(a)) / math.log(2)
        iv = 1.0 - sp
        m1 += w * pdf * iv
        m2 += w * pdf * iv * iv
    c = m1 * h / 3
    v = m2 * h / 3 - c * c
    return 1.0 - NormalDist().cdf((n * c - k + 0.5 * math.log2(n)) / math.sqrt(n * v))


def fig_rm_ladder(path):
    w, h = 1120, 500
    body = []

    lx0, ly0, lw, lh = 82, 76, 510, 340
    xmin, xmax = 2.0, 4.15
    ymin_log, ymax_log = -5.5, 0.0

    def map_x(db):
        return lx0 + (db - xmin) / (xmax - xmin) * lw

    def map_y(wer):
        ly = math.log10(max(wer, 10 ** ymin_log))
        return ly0 + (ymax_log - ly) / (ymax_log - ymin_log) * lh

    body.append(text(lx0, 30, "From hard voting to tilted lists on the 7-cube (128, 64)", 20, INK, "start", "700"))
    body.append(text(lx0, 54, "Left: word error rate on Gaussian noise (same 64-bit payload). Right: error rate vs. 1-thread time at 3.5 dB.", 14, GREY, "start"))

    for exp in range(-5, 1):
        y = map_y(10 ** exp)
        body.append(f'<line x1="{lx0}" x2="{lx0 + lw}" y1="{y:.1f}" y2="{y:.1f}" stroke="{GRID}"/>')
        sup = {1: "¹", 2: "²", 3: "³", 4: "⁴", 5: "⁵"}.get(-exp, "")
        lbl = "1" if exp == 0 else f"10⁻{sup}"
        body.append(text(lx0 - 10, y + 5, lbl, 13, GREY, "end"))
    for db in (2.0, 2.5, 3.0, 3.5, 4.0):
        x = map_x(db)
        body.append(f'<line x1="{x:.1f}" x2="{x:.1f}" y1="{ly0}" y2="{ly0 + lh}" stroke="{GRID}"/>')
        body.append(text(x, ly0 + lh + 22, f"{db:.1f}", 13, GREY))
    body.append(text(lx0 + lw / 2, ly0 + lh + 48, "Signal-to-noise ratio Eb/N0 (dB)", 14, INK, weight="600"))
    body.append(
        f'<text x="24" y="{ly0 + lh / 2:.1f}" text-anchor="middle" font-size="14" font-weight="600" '
        f'fill="{INK}" transform="rotate(-90 24 {ly0 + lh / 2:.1f})">Word error rate</text>'
    )
    yref = map_y(1e-4)
    body.append(f'<line x1="{lx0}" x2="{lx0 + lw}" y1="{yref:.1f}" y2="{yref:.1f}" stroke="{GREY}" stroke-dasharray="4 4" stroke-width="1.2"/>')
    body.append(f'<rect x="{lx0}" y="{ly0}" width="{lw}" height="{lh}" fill="none" stroke="{GREY}" stroke-width="1.2"/>')

    lpts = []
    for i in range(60):
        db = 2.0 + i * (1.8 / 59)
        wv = normal_approx_wer(128, 64, db)
        if 10 ** ymin_log <= wv <= 0.95:
            lpts.append((map_x(db), map_y(wv)))
    body.append(
        '<polyline fill="none" stroke="#444" stroke-width="1.8" stroke-dasharray="7 5" points="'
        + " ".join(f"{x:.1f},{y:.1f}" for x, y in lpts)
        + '"/>'
    )
    body.append(text(map_x(2.78), map_y(2.5e-4) + 18, "theoretical limit", 12.5, "#444", "end"))

    curves = [
        ("Part 3 hard voter", "#777777", "4 3", [(2.0, 0.931), (2.5, 0.860), (3.0, 0.728), (3.5, 0.560), (4.0, 0.373)], (2.95, 0.35, "start")),
        ("Soft folding (1×1)", "#c92a2a", "", [(2.0, 0.311), (2.5, 0.172), (3.0, 0.0758), (3.5, 0.0269), (4.0, 0.00826)], (3.35, 0.062, "start")),
        ("5G Polar SCL8 + CRC-11", "#b0419e", "6 4", [(2.0, 0.107), (2.5, 0.0373), (3.0, 0.00826), (3.5, 1.64e-3), (4.0, 1.59e-4)], (3.44, 4.2e-3, "start")),
        ("Plain list (1×8)", "#e87600", "", [(2.0, 0.0689), (2.5, 0.0196), (3.0, 0.00490), (3.5, 7.63e-4), (4.0, 8.0e-5)], (3.08, 2.0e-3, "start")),
        ("List 1×32", "#7048e8", "", [(2.0, 0.0266), (2.5, 0.00584), (3.0, 0.00106), (3.5, 1.36e-4), (4.0, 1.1e-5)], (2.53, 8.0e-3, "start")),
        ("Tilted + list (8×4)", BLUE, "", [(2.0, 0.0187), (2.5, 0.00372), (3.0, 8.90e-4), (3.5, 1.10e-4), (4.0, 1.1e-5)], (3.72, 2.5e-5, "end")),
    ]
    for name, col, dash, pts, (lx, ly, lanc) in curves:
        d_attr = f' stroke-dasharray="{dash}"' if dash else ""
        sw = 3.0 if "8×4" in name else 2.2
        body.append(
            f'<polyline fill="none" stroke="{col}" stroke-width="{sw}"{d_attr} points="'
            + " ".join(f"{map_x(x):.1f},{map_y(y):.1f}" for x, y in pts)
            + '"/>'
        )
        for x, y in pts:
            body.append(f'<circle cx="{map_x(x):.1f}" cy="{map_y(y):.1f}" r="3.6" fill="{col}" stroke="#fff" stroke-width="1"/>')
        wt = "700" if "8×4" in name else "600"
        body.append(
            f'<text x="{map_x(lx):.1f}" y="{map_y(ly):.1f}" text-anchor="{lanc}" font-size="12.5" '
            f'font-weight="{wt}" fill="{col}" paint-order="stroke" stroke="#fff" stroke-width="4">{name}</text>'
        )

    rx0, ry0, rw, rh = 685, 76, 405, 340
    tmin_log, tmax_log = -0.2, 1.75
    rmin_log, rmax_log = -4.6, -1.0

    def rmap_x(us):
        return rx0 + (math.log10(us) - tmin_log) / (tmax_log - tmin_log) * rw

    def rmap_y(wer):
        return ry0 + (rmax_log - math.log10(wer)) / (rmax_log - rmin_log) * rh

    for exp in (-4, -3, -2, -1):
        y = rmap_y(10 ** exp)
        body.append(f'<line x1="{rx0}" x2="{rx0 + rw}" y1="{y:.1f}" y2="{y:.1f}" stroke="{GRID}"/>')
        sup = {1: "¹", 2: "²", 3: "³", 4: "⁴"}[-exp]
        body.append(text(rx0 - 10, y + 5, f"10⁻{sup}", 13, GREY, "end"))
    for us in (1, 2, 5, 10, 20, 40):
        x = rmap_x(us)
        body.append(f'<line x1="{x:.1f}" x2="{x:.1f}" y1="{ry0}" y2="{ry0 + rh}" stroke="{GRID}"/>')
        body.append(text(x, ry0 + rh + 22, f"{us}", 13, GREY))
    body.append(text(rx0 + rw / 2, ry0 + rh + 48, "1-thread decode time at 3.5 dB (µs, log)", 14, INK, weight="600"))
    body.append(f'<rect x="{rx0}" y="{ry0}" width="{rw}" height="{rh}" fill="none" stroke="{GREY}" stroke-width="1.2"/>')
    body.append(text(rx0 + 12, ry0 + rh - 14, "↙ faster & fewer errors", 12.5, GREEN, "start", "600"))

    pts_path = [(1.9, 2.69e-2), (12.5, 7.63e-4), (33.2, 1.36e-4), (3.1, 1.10e-4)]
    body.append(
        f'<polyline fill="none" stroke="{LIGHT}" stroke-width="2" stroke-dasharray="4 3" points="'
        + " ".join(f"{rmap_x(u):.1f},{rmap_y(e):.1f}" for u, e in pts_path)
        + '"/>'
    )

    scatter = [
        ("Folding 1×1", 1.9, 2.69e-2, "#c92a2a", 10, 4, "start"),
        ("Plain list 1×8", 12.5, 7.63e-4, "#e87600", 10, 5, "start"),
        ("Plain list 1×32", 33.2, 1.36e-4, "#7048e8", -10, -10, "end"),
        ("Tilts only 32×1", 4.4, 9.80e-5, "#158f64", 10, 16, "start"),
        ("8×4 (fast)", 3.1, 1.10e-4, BLUE, -6, 20, "end"),
        ("32×8", 4.0, 1.01e-4, "#1864ab", 6, -13, "start"),
        ("5G SCL8", 9.15, 1.64e-3, "#b0419e", 10, -6, "start"),
        ("5G ASCL128", 0.94, 1.53e-4, "#d0628e", -4, -13, "start"),
    ]
    for lbl, us, wer, col, dx, dy, anc in scatter:
        cx, cy = rmap_x(us), rmap_y(wer)
        r = 6.5 if lbl in ("8×4 (fast)", "32×8") else 5.2
        body.append(f'<circle cx="{cx:.1f}" cy="{cy:.1f}" r="{r}" fill="{col}" stroke="#fff" stroke-width="1.5"/>')
        body.append(text(cx + dx, cy + dy, lbl, 12.5, col, anc, "700" if lbl == "8×4 (fast)" else "600"))

    open(path, "w").write(svg_wrap(w, h, body))


if __name__ == "__main__":
    fig_list_fork("figures/list_fork.svg")
    fig_nested_fold("figures/nested_fold.svg")
    fig_rm_ladder("figures/rm_ladder.svg")
    print("Generated all 3 custom SVGs for Part 6")
