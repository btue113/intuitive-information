"""The fold as an animation: the inner cube 0xyz slides along the wires onto the outer cube 1xyz.
Run from the post folder with a Python that has Pillow: python source/fold_gif.py
Frames are SVG, rendered by headless Chrome (as in the original series' make_gif.py)."""
import math, os, subprocess, sys, tempfile
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from tesseract_figs import (pos, label, write, face_points, weight, name, BLUE, GREEN, ORANGE,
                            GREY, INK, PARITY, DATA)
from PIL import Image

CHROME = "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome"
W, H, CX, CY, R = 800, 640, 400, 335, 17
SQ_IN, SQ_OUT = [4, 5, 7, 6], [12, 13, 15, 14]


def frame(s, title, sub, orange=False, green=False, caption="", caption_colour=INK):
    """s = 0: cut tesseract; s = 1: the inner cube lies on the outer cube."""
    out_p = {c: pos(c, CX, CY) for c in range(8, 16)}
    P = dict(out_p)
    for c in range(8):
        (x0, y0), (x1, y1) = pos(c, CX, CY), out_p[c | 8]
        P[c] = (x0 + s * (x1 - x0) + 9 * s, y0 + s * (y1 - y0) + 9 * s)  # land slightly offset: a stack
    body = [label(30, 38, title, 21, INK, "start", "700"), label(30, 64, sub, 16, GREY, "start")]
    faces = []
    if orange:
        faces += [(SQ_IN, ORANGE, 0.22), (SQ_OUT, ORANGE, 0.12)]
    if green:
        faces += [(SQ_OUT, GREEN, 0.18)]
    for sq, colour, op in faces:
        body.append(f'<polygon points="{face_points(sq, P)}" fill="{colour}" fill-opacity="{op}"/>')
    lines = []
    for a in range(16):
        for j in range(4):
            b = a | (1 << j)
            if b == a:
                continue
            if j == 3:
                if s > 0.97:
                    continue
                colour, width, op = BLUE, 5, 1
            else:
                colour, width, op = GREY, 2.5, 0.6
                if orange and a in SQ_IN + SQ_OUT and b in SQ_IN + SQ_OUT:
                    colour, width, op = ORANGE, 5, 0.95
                if green and a in SQ_OUT and b in SQ_OUT:
                    colour, width, op = GREEN, 6, 1
            dash = ' stroke-dasharray="6 5"' if a == 0 else ""
            lines.append((width, f'<line x1="{P[a][0]:.1f}" y1="{P[a][1]:.1f}" x2="{P[b][0]:.1f}" '
                                 f'y2="{P[b][1]:.1f}" stroke="{colour}" stroke-opacity="{op}" '
                                 f'stroke-width="{width}" stroke-linecap="round"{dash}/>'))
    body += [l for _, l in sorted(lines, key=lambda t: t[0])]
    names = []
    for c in list(range(8)) + list(range(8, 16)):  # inner first: the outer corner sits on top
        x, y = P[c]
        if c == 0:
            body.append(f'<circle cx="{x:.1f}" cy="{y:.1f}" r="{R}" fill="#fff" stroke="{GREY}" '
                        f'stroke-width="2" stroke-dasharray="4 4"/>')
        else:
            fill = PARITY if weight(c) <= 2 else DATA
            body.append(f'<circle cx="{x:.1f}" cy="{y:.1f}" r="{R}" fill="{fill}" stroke="#fff" stroke-width="2"/>')
        dy = -R - 7 if c >= 8 else R + 18  # outer names above, inner names below
        names.append(label(x, y + dy, name(c), 13, INK if c >= 8 else GREY, weight="600").replace(
            "<text ", '<text stroke="#fff" stroke-width="4" paint-order="stroke" '))
    body += names
    if caption:
        body.append(label(CX, H - 22, caption, 18, caption_colour, weight="700"))
    return body


def ease(t):
    return 0.5 - 0.5 * math.cos(math.pi * t)


def build():
    T1 = ("Folding the tesseract", "slide the inner cube 0xyz along the 8 wires onto the outer cube 1xyz")
    T2 = ("Where a crossing group lands", "0100's group: the square 01** inside and 11** outside")
    T3 = ("A group that never crossed", "1100's group 11** was in the outer cube all along")
    frames = []  # (svg body, ms)
    frames.append((frame(0, *T1, caption="inner cube 0xyz, outer cube 1xyz, 8 wires between them"), 2500))
    for i in range(1, 11):
        frames.append((frame(ease(i / 10), *T1), 90))
    frames.append((frame(1, *T1, caption="every corner now holds a pair: outer name above, inner below"), 3500))
    frames.append((frame(0, *T2, orange=True, caption="half the group in each cube, joined by 4 wires",
                         caption_colour=ORANGE), 2500))
    for i in range(1, 11):
        frames.append((frame(ease(i / 10), *T2, orange=True), 90))
    frames.append((frame(1, *T2, orange=True, caption="both halves land on one square → it checks inner ⊕ outer: u",
                         caption_colour=ORANGE), 4000))
    frames.append((frame(1, *T3, green=True, caption="same square, other question → it checks the outer values: c",
                         caption_colour=GREEN), 4000))
    return frames


def render(frames, gif):
    imgs, durations = [], []
    with tempfile.TemporaryDirectory() as tmp:
        for i, (body, ms) in enumerate(frames):
            svg = os.path.join(tmp, f"f{i:02}.svg")
            write(svg, W, H, body)
            html = svg[:-4] + ".html"
            png = svg[:-4] + ".png"
            open(html, "w").write(f"<html><body style='margin:0'>{open(svg).read()}</body></html>")
            subprocess.run([CHROME, "--headless=new", "--disable-gpu", "--hide-scrollbars",
                            f"--window-size={W},{H}", f"--screenshot={png}", "file://" + html],
                           capture_output=True)
            imgs.append(Image.open(png).convert("RGB"))
            durations.append(ms)
    pal = [im.quantize(colors=128, method=Image.Quantize.MEDIANCUT) for im in imgs]
    pal[0].save(gif, save_all=True, append_images=pal[1:], duration=durations, loop=0, optimize=True)
    print(len(pal), "frames ->", os.path.getsize(gif) // 1024, "KB")


if __name__ == "__main__":
    render(build(), "figures/fold.gif")
