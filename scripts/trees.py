"""Draw the two faint trees behind the name on the home page.

An original line drawing: two trees growing side by side, one silver and
one gold, made of branching ink strokes. Writes _includes/trees.svg.
Run: python3 scripts/trees.py
"""
import math
import random

random.seed(1797)
SEGS = {"silver": [], "gold": []}
TIPS = {"silver": [], "gold": []}
MAXD = 7


def branch(kind, x, y, ang, length, depth):
    """ang is degrees from straight up; positive leans right."""
    a = math.radians(ang)
    x2, y2 = x + math.sin(a) * length, y - math.cos(a) * length
    bend = random.uniform(-0.14, 0.14) * length
    cx = (x + x2) / 2 + math.cos(a) * bend
    cy = (y + y2) / 2 + math.sin(a) * bend
    SEGS[kind].append((depth, f"M{x:.1f} {y:.1f}Q{cx:.1f} {cy:.1f} {x2:.1f} {y2:.1f}"))
    if depth == MAXD:
        TIPS[kind].append((x2, y2))
        return
    n = 3 if depth in (1, 2) and random.random() < 0.35 else 2
    spread = random.uniform(30, 52)
    for i in range(n):
        off = -spread / 2 + spread * i / (n - 1)
        child = ang * 0.8 + off + random.uniform(-6, 6)
        if depth >= 5:  # outer twigs droop outward a little
            child += 10 if child > 0 else -10
        branch(kind, x2, y2, child, length * random.uniform(0.7, 0.8), depth + 1)


# trunks rise from behind the name and cross once, then part
SEGS["silver"].append((0, "M268 640C262 590 214 560 206 500"))
SEGS["gold"].append((0, "M232 640C240 590 300 556 314 498"))
branch("silver", 206, 500, -10, 92, 1)
branch("gold", 314, 498, 12, 92, 1)

xs = [float(v) for k in SEGS for _, d in SEGS[k] for v in d.replace("M", " ").replace("Q", " ").replace("C", " ").split()[0::2]]
ys = [float(v) for k in SEGS for _, d in SEGS[k] for v in d.replace("M", " ").replace("Q", " ").replace("C", " ").split()[1::2]]
pad = 24
minx, maxx, miny = min(xs) - pad, max(xs) + pad, min(ys) - pad
w, h = maxx - minx, 640 - miny


def width(depth):
    return max(0.6, 5.2 * 0.68 ** depth)


out = [f'<svg class="trees" viewBox="{minx:.0f} {miny:.0f} {w:.0f} {h:.0f}" preserveAspectRatio="xMidYMax meet" aria-hidden="true" focusable="false">',
       "<defs>",
       '<radialGradient id="glow-silver"><stop offset="0" stop-color="#eef1f3" stop-opacity=".9"/><stop offset="1" stop-color="#eef1f3" stop-opacity="0"/></radialGradient>',
       '<radialGradient id="glow-gold"><stop offset="0" stop-color="#f3d68c" stop-opacity=".75"/><stop offset="1" stop-color="#f3d68c" stop-opacity="0"/></radialGradient>',
       "</defs>"]
for kind in ("silver", "gold"):
    tx = sum(x for x, _ in TIPS[kind]) / len(TIPS[kind])
    ty = sum(y for _, y in TIPS[kind]) / len(TIPS[kind])
    out.append(f'<g class="tree tree-{kind}">')
    out.append(f'<ellipse class="tree-glow" cx="{tx:.0f}" cy="{ty:.0f}" rx="{w*0.34:.0f}" ry="{h*0.3:.0f}" fill="url(#glow-{kind})"/>')
    for d in range(0, MAXD + 1):
        ds = "".join(p for dd, p in SEGS[kind] if dd == d)
        if ds:
            out.append(f'<path class="tree-limb" stroke-width="{width(d):.2f}" d="{ds}"/>')
    if kind == "gold":  # small hanging lamps of blossom
        hang = [(x, y, random.uniform(4, 9)) for x, y in TIPS[kind][::2]]
        out.append('<path class="tree-limb" stroke-width="0.5" d="' + "".join(f"M{x:.1f} {y:.1f}v{l:.1f}" for x, y, l in hang) + '"/>')
        out.append("".join(f'<circle class="tree-light" cx="{x:.1f}" cy="{y + l + 1.4:.1f}" r="1.6"/>' for x, y, l in hang))
    else:
        out.append("".join(f'<circle class="tree-light" cx="{x:.1f}" cy="{y:.1f}" r="1.5"/>' for x, y in TIPS[kind][::2]))
    out.append("</g>")
out.append("</svg>")
open("_includes/trees.svg", "w").write("\n".join(out) + "\n")
print(f"viewBox {minx:.0f} {miny:.0f} {w:.0f} {h:.0f}; tips {len(TIPS['silver'])}+{len(TIPS['gold'])}; {sum(map(len, out))} bytes")
