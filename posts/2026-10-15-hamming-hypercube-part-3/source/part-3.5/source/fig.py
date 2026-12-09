"""The code zoo on one cube: every code as a strip of the 128 corners in decoding order."""
import sys

PROFILE, OUT = sys.argv[1], sys.argv[2]
DATA, STATIC, DYN, INK, QUIET = "#4a8fdb", "#f2a541", "#2a9d4b", "#222", "#666"

# Distances: designed bound (BCH, polar subcodes) met by the lightest codeword the list search found.
NOTES = {
    "RM(3,7)": "d = 16",
    "polar (β)": "d = 8",
    "PAC (RM set, 133)": "d = 16",
    "CRC-aided RM, CRC-6": "lightest found: 12",
    "CRC-aided RM, CRC-11": "lightest found: 12",
    "ext. BCH, t = 10": "d = 22",
    "polar subcode, BCH t = 5": "d = 12",
    "polar subcode, BCH t = 6": "d = 14 or 16",
    "polar subcode, BCH t = 9": "d = 20",
}

codes = []
for line in open(PROFILE):
    name, cells = line.rstrip("\n").split("\t")
    prof = []
    for c in cells.split(" "):
        kind, deps = c[0], c[1:]
        prof.append((kind, [int(d) for d in deps.split(",")] if deps else []))
    codes.append((name, prof))

n = len(codes[0][1])
X0, X1 = 300, 1370
cw = (X1 - X0) / n
STRIP, ARC = 18, 70
PANEL = STRIP + ARC + 22
W = 1400
H = 150 + PANEL * len(codes) + 40


def text(x, y, s, size=14, weight=400, color=INK, anchor="start"):
    return f"<text x='{x:.1f}' y='{y:.1f}' font-size='{size}' font-weight='{weight}' fill='{color}' text-anchor='{anchor}'>{s}</text>"


body = text(30, 44, "One cube, many codes: where each code puts its 64 checks (n = 128, k = 64)", 26, 700)
body += text(30, 70, "Corners in the order the cube decoder settles them (0 … 127). An arc joins a dynamic check to the earliest data corner it watches: the longer the arc, the longer a wrong guess goes unnoticed.", 14, 400, QUIET)
lx = 30
for color, name in [(DATA, "data"), (STATIC, "check fixed to 0 (static)"), (DYN, "check = XOR of earlier data (dynamic)")]:
    body += f"<rect x='{lx}' y='90' width='14' height='14' fill='{color}'/>" + text(lx + 20, 102, name, 14, 600)
    lx += 40 + 8.2 * len(name)

# Shell (weight) of each corner, once at the top.
y = 132
body += text(X0 - 10, y + 4, "shell (number of 1s)", 12, 600, QUIET, "end")
for v in range(n):
    w = bin(v).count("1")
    shade = 245 - 26 * w
    body += f"<rect x='{X0 + v * cw:.2f}' y='{y - 8}' width='{cw:.2f}' height='12' fill='rgb({shade},{shade},{shade})'/>"
    if v in (0, 1, 3, 7, 15, 31, 63, 127):
        body += text(X0 + v * cw + cw / 2, y - 12, str(w), 10, 600, QUIET, "middle")

for i, (name, prof) in enumerate(codes):
    top = 150 + i * PANEL
    data_before = [0]
    for kind, _ in prof:
        data_before.append(data_before[-1] + (kind == "D"))
    waits = [data_before[v] - data_before[deps[0]] for v, (kind, deps) in enumerate(prof) if kind == "Y"]
    stat = sum(k == "S" for k, _ in prof)
    sub = f"{stat} static, {len(waits)} dynamic"
    if waits:
        sub += f"; waits up to {max(waits)} data corners"
    body += text(X0 - 10, top + 14, name, 15, 700, INK, "end")
    body += text(X0 - 10, top + 32, sub, 12, 400, QUIET, "end")
    if name in NOTES:
        body += text(X0 - 10, top + 48, NOTES[name], 12, 600, QUIET, "end")
    # Arcs first, so the strip sits on top.
    for v, (kind, deps) in enumerate(prof):
        if kind != "Y":
            continue
        x2 = X0 + v * cw + cw / 2
        x1 = X0 + deps[0] * cw + cw / 2
        depth = 6 + (ARC - 8) * min(1.0, (v - deps[0]) / (n * 0.6))
        yb = top + STRIP
        body += f"<path d='M{x2:.1f},{yb} Q{(x1 + x2) / 2:.1f},{yb + 2 * depth:.1f} {x1:.1f},{yb}' fill='none' stroke='{DYN}' stroke-opacity='0.55' stroke-width='1.2'/>"
    for v, (kind, _) in enumerate(prof):
        color = {"D": DATA, "S": STATIC, "Y": DYN}[kind]
        body += f"<rect x='{X0 + v * cw:.2f}' y='{top}' width='{cw - 0.8:.2f}' height='{STRIP}' fill='{color}'/>"

svg = (f"<svg xmlns='http://www.w3.org/2000/svg' width='{W}' height='{H}' viewBox='0 0 {W} {H}' "
       f"font-family=\"Calibri, 'Segoe UI', Arial, sans-serif\"><rect width='{W}' height='{H}' fill='white'/>{body}</svg>")
open(OUT, "w").write(svg)
print(f"{W}x{H}")
