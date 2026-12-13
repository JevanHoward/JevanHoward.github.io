"""Draw the brain in the home page map (bottom right) and what flows out of it.

The brain is seen from above and split down the middle. The western half is
circuitry: an angular outline, traces inside, and circuit lines running out
west toward the name. The eastern half is creative: a soft scalloped outline,
flowing folds inside, and leafy branches growing out east, up and down.
Original drawing, made with plain geometry. Writes _includes/brain.svg.
Run: python3 scripts/brain.py
"""
import math
import random

random.seed(1123)
CX, CY = 448, 222          # centre of the brain in the 560 x 320 box
RX, RY = 54, 56            # half-width and half-height of each half's outline
GAP = 4                    # the space down the middle


def pt(cx, theta, rx=RX, ry=RY):
    """Point on an ellipse; theta in degrees, 0 = east, 90 = north (screen y flips)."""
    t = math.radians(theta)
    return cx + rx * math.cos(t), CY - ry * math.sin(t)


f = lambda v: f"{v:.1f}".rstrip("0").rstrip(".")
P = lambda p: f"{f(p[0])} {f(p[1])}"

# ---- western, tech half: a chamfered outline --------------------------------
lx = CX - GAP
west = [pt(lx, a) for a in range(90, 271, 20)] + [pt(lx, 270)]
west[0] = (lx, CY - RY)
west[-1] = (lx, CY + RY)
# the same bumps as the creative half, but cut square like a circuit board's edge
tw = [west[0]]
for (x0, y0), (x1, y1) in zip(west, west[1:]):
    dx, dy = (x0 + x1) / 2 - lx, (y0 + y1) / 2 - CY
    k = 0.14
    a = (x0 + (x1 - x0) * 0.25 + dx * k, y0 + (y1 - y0) * 0.25 + dy * k)
    b = (x0 + (x1 - x0) * 0.75 + dx * k, y0 + (y1 - y0) * 0.75 + dy * k)
    tw += [a, b, (x1, y1)]
tech_outline = "M" + " L".join(P(p) for p in tw) + "Z"

# traces inside the tech half (orthogonal, with 45 degree jogs)
tech_inner = [
    f"M{lx-8} {CY-38}H{lx-30}L{lx-38} {CY-30}H{lx-46}",
    f"M{lx-8} {CY-18}H{lx-22}L{lx-30} {CY-10}H{lx-52}",
    f"M{lx-8} {CY+2}H{lx-40}",
    f"M{lx-8} {CY+20}H{lx-18}L{lx-26} {CY+28}H{lx-48}",
    f"M{lx-8} {CY+40}H{lx-26}L{lx-32} {CY+46}",
    f"M{lx-30} {CY-30}V{CY-46}",
]
tech_pads = [(lx-46, CY-30), (lx-52, CY-10), (lx-40, CY+2), (lx-48, CY+28), (lx-32, CY+46), (lx-30, CY-46)]
chip = (lx - 30, CY + 2, 14)  # a small chip in the middle of the half

# circuit lines running out west, north and south from the tech outline
def outer(theta):
    x, y = pt(lx, theta, RX * 1.08, RY * 1.08)
    return round(x), round(y)
a1, a2, a3, a4, a5 = outer(165), outer(185), outer(145), outer(215), outer(115)
tech_out = [
    f"M{a1[0]} {a1[1]}H{a1[0]-56}L{a1[0]-84} {a1[1]-28}H{a1[0]-156}",
    f"M{a2[0]} {a2[1]}H{a2[0]-44}L{a2[0]-72} {a2[1]+28}H{a2[0]-196}",
    f"M{a3[0]} {a3[1]}L{a3[0]-24} {a3[1]-24}H{a3[0]-100}L{a3[0]-118} {a3[1]-42}H{a3[0]-176}",
    f"M{a4[0]} {a4[1]}L{a4[0]-28} {a4[1]+28}H{a4[0]-124}",
    f"M{a5[0]} {a5[1]}V{a5[1]-44}L{a5[0]-20} {a5[1]-64}V{a5[1]-120}",
    f"M{lx-8} {CY+RY}V320",
]
tech_ends = [(a1[0]-156, a1[1]-28), (a2[0]-196, a2[1]+28), (a3[0]-176, a3[1]-42),
             (a4[0]-124, a4[1]+28), (a5[0]-20, a5[1]-120)]

# ---- eastern, creative half: a scalloped outline -----------------------------
rx_ = CX + GAP
angles = list(range(90, -91, -20)) + [-90]
east = [pt(rx_, a) for a in angles]
east[0] = (rx_, CY - RY)
east[-1] = (rx_, CY + RY)
segs = []
for (x0, y0), (x1, y1) in zip(east, east[1:]):
    mx, my = (x0 + x1) / 2, (y0 + y1) / 2
    dx, dy = mx - rx_, my - CY
    k = 0.16  # how far each bump swells out
    segs.append(f"Q{f(mx + dx*k)} {f(my + dy*k)} {P((x1, y1))}")
creative_outline = f"M{P(east[0])}" + "".join(segs) + "Z"

# flowing folds inside the creative half
folds = [
    f"M{rx_+8} {CY-40}C{rx_+26} {CY-50} {rx_+30} {CY-26} {rx_+46} {CY-30}",
    f"M{rx_+10} {CY-16}C{rx_+24} {CY-30} {rx_+36} {CY-4} {rx_+52} {CY-12}",
    f"M{rx_+8} {CY+6}C{rx_+22} {CY-6} {rx_+30} {CY+20} {rx_+44} {CY+12}C{rx_+50} {CY+8} {rx_+54} {CY+14} {rx_+54} {CY+20}",
    f"M{rx_+10} {CY+30}C{rx_+24} {CY+20} {rx_+32} {CY+44} {rx_+46} {CY+34}",
    f"M{rx_+26} {CY-44}C{rx_+20} {CY-34} {rx_+34} {CY-20} {rx_+26} {CY-12}",
]

# ---- branches with leaves growing out of the creative half -------------------
def bez(p, t):
    u = 1 - t
    return tuple(u**3*p[0][k] + 3*u*u*t*p[1][k] + 3*u*t*t*p[2][k] + t**3*p[3][k] for k in (0, 1))

def tangent(p, t):
    u = 1 - t
    return tuple(3*u*u*(p[1][k]-p[0][k]) + 6*u*t*(p[2][k]-p[1][k]) + 3*t*t*(p[3][k]-p[2][k]) for k in (0, 1))

def start(theta):
    return pt(rx_, theta, RX * 1.06, RY * 1.06)

branches = [  # (control points, width, number of leaves): tips stay inside the map's frame
    ((start(72), (CX+22, 132), (CX+52, 108), (CX+36, 52)), 2.0, 7),
    ((start(40), (CX+62, 150), (CX+70, 118), (CX+92, 96)), 1.8, 5),
    ((start(6), (CX+74, 214), (CX+82, 202), (CX+90, 186)), 1.5, 3),
    ((start(-32), (CX+62, 262), (CX+66, 286), (CX+90, 298)), 1.7, 5),
    ((start(-68), (CX+26, 294), (CX+44, 298), (CX+50, 316)), 1.5, 3),
]
twigs = []    # smaller shoots off the main branches
for i, (b, w, n) in enumerate(branches[:2] + branches[3:4]):
    t = 0.55
    x, y = bez(b, t)
    tx, ty = tangent(b, t)
    ang = math.atan2(ty, tx) + (0.9 if i % 2 else -0.9)
    L = 30
    end = (x + L*math.cos(ang), y + L*math.sin(ang))
    c1 = (x + L*0.5*math.cos(ang - 0.3), y + L*0.5*math.sin(ang - 0.3))
    twigs.append(((x, y), c1, c1, end))

LEAF = "M0 0C3 -4.2 9 -4.2 12 0C9 4.2 3 4.2 0 0Z"   # an almond leaf, pointing +x
leaves = []
def add_leaves(b, n, scale=1.0, t0=0.18):
    for j in range(n):
        t = t0 + (1 - t0) * (j + 0.5) / n
        x, y = bez(b, t)
        tx, ty = tangent(b, t)
        side = 1 if j % 2 else -1
        ang = math.degrees(math.atan2(ty, tx)) + side * random.uniform(38, 58)
        s = scale * random.uniform(0.75, 1.05)
        tone = "lf-a" if random.random() < 0.62 else "lf-b"
        leaves.append(f'<path class="{tone}" transform="translate({f(x)} {f(y)}) rotate({ang:.0f}) scale({s:.2f})" d="{LEAF}"/>')
    # a leaf at the tip
    x, y = b[3]
    tx, ty = tangent(b, 1)
    ang = math.degrees(math.atan2(ty, tx))
    leaves.append(f'<path class="lf-a" transform="translate({f(x)} {f(y)}) rotate({ang:.0f}) scale({scale*1.05:.2f})" d="{LEAF}"/>')

for b, w, n in branches:
    add_leaves(b, n)
for tw in twigs:
    add_leaves(tw, 2, 0.85, 0.3)

def cpath(b):
    return f"M{P(b[0])}C{P(b[1])} {P(b[2])} {P(b[3])}"

# ---- write -------------------------------------------------------------------
o = ['<svg class="brain" viewBox="0 0 560 320" aria-hidden="true" focusable="false">']
o.append('<g class="br-tech">')
o.append('<g class="tr-lines">' + "".join(f'<path pathLength="1" d="{d}"/>' for d in tech_out) + "</g>")
o.append(f'<path class="br-outline" d="{tech_outline}"/>')
o.append('<g class="br-inner">' + "".join(f'<path d="{d}"/>' for d in tech_inner) + "</g>")
cx_, cy_, s = chip
o.append(f'<rect class="br-chip" x="{cx_-s/2}" y="{cy_-s/2}" width="{s}" height="{s}" rx="2"/>')
o.append('<g class="tr-vias">' + "".join(f'<circle cx="{f(x)}" cy="{f(y)}" r="3.5"/>' for x, y in tech_ends)
         + "".join(f'<circle class="pad" cx="{f(x)}" cy="{f(y)}" r="2"/>' for x, y in tech_pads)
         + f'<rect x="{lx-13}" y="312" width="10" height="6"/></g>')
o.append("</g>")
o.append('<g class="br-mind">')
o.append(f'<path class="br-outline" d="{creative_outline}"/>')
o.append('<g class="br-folds">' + "".join(f'<path d="{d}"/>' for d in folds) + "</g>")
o.append('<g class="br-branches">'
         + "".join(f'<path pathLength="1" style="stroke-width:{w}" d="{cpath(b)}"/>' for b, w, n in branches)
         + "".join(f'<path pathLength="1" style="stroke-width:1.1" d="{cpath(t)}"/>' for t in twigs) + "</g>")
o.append('<g class="br-leaves">' + "".join(leaves) + "</g>")
o.append("</g>")
o.append("</svg>")
open("_includes/brain.svg", "w").write("\n".join(o) + "\n")
print("brain.svg written,", len(leaves), "leaves")
