"""Draws the static SVG figures for part 1. Run from the post folder: python3 source/figures.py"""
W, G, H = 34, 6, 130  # bit box size, gap, figure height
PINK, RED, INK, GREY = "#d63384", "#d9363e", "#222", "#555"


def bits(x0, s, ref=None):
    out = []
    for i, b in enumerate(s):
        x = x0 + i * (W + G)
        bad = ref is not None and b != ref[i]
        c = RED if bad else PINK
        out.append(f'<rect x="{x}" y="40" width="{W}" height="{W}" rx="5" fill="{"#fde2e3" if bad else "#fff"}" '
                   f'stroke="{c}" stroke-width="{3 if bad else 2}"/>')
        out.append(f'<text x="{x + W / 2}" y="57" dy="0.35em" text-anchor="middle" font-family="ui-monospace, Menlo, monospace" '
                   f'font-size="20" font-weight="700" fill="{c if bad else INK}">{b}</text>')
        if bad:
            out.append(f'<text x="{x + W / 2}" y="104" dy="0.35em" text-anchor="middle" font-size="14" fill="{RED}">flipped</text>')
    return out


def box(x, label, w=150):
    return [f'<rect x="{x}" y="32" width="{w}" height="50" rx="8" fill="#f4f3ee" stroke="#999" stroke-width="1.5" stroke-dasharray="5 4"/>',
            f'<text x="{x + w / 2}" y="57" dy="0.35em" text-anchor="middle" font-size="16" fill="{INK}">{label}</text>']


def figure(path, items):
    """items: ("bits", string, label, ref) or ("box", label, width); arrows go between items."""
    out, x = [], 20
    for k, it in enumerate(items):
        if k:
            out.append(f'<line x1="{x + 8}" y1="57" x2="{x + 42}" y2="57" stroke="{GREY}" stroke-width="2" marker-end="url(#a)"/>')
            x += 50
        if it[0] == "bits":
            _, s, label, ref = it
            w = len(s) * (W + G) - G
            if label:
                out.append(f'<text x="{x + w / 2}" y="24" text-anchor="middle" font-size="15" fill="{GREY}">{label}</text>')
            out += bits(x, s, ref)
        else:
            _, label, w = it
            out += box(x, label, w)
        x += w
    total = x + 20
    svg = (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {total} {H}" width="{total}" height="{H}" font-family="system-ui, sans-serif">\n'
           f'<defs><marker id="a" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" markerHeight="7" orient="auto">'
           f'<path d="M0,0 L10,5 L0,10 z" fill="{GREY}"/></marker></defs>\n<rect width="100%" height="100%" fill="#fff"/>\n'
           + "\n".join(out) + "\n</svg>\n")
    open(path, "w").write(svg)


figure("figures/channel.svg", [("bits", "101010", "sent", None), ("box", "noisy channel", 150),
                               ("bits", "111010", "received", "101010")])
figure("figures/repetition.svg", [("bits", "1", "data", None), ("box", "repeat ×3", 110),
                                  ("bits", "111", "sent", None), ("box", "noisy channel", 150),
                                  ("bits", "101", "received", "111"), ("box", "majority vote", 140),
                                  ("bits", "111", "corrected", None)])
