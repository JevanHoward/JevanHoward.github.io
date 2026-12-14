"""Draw the About page's emblem: the two trees with a sword standing
between them, the sword's centre on the point where the two trunks cross.

The sword is an original drawing in the manner of a long hand-and-a-half
blade from legend: an elongated pommel, a long wrapped grip, a crossguard
whose arms sweep down toward the blade, and a narrow blade with a fuller
and a line of engraved marks. The marks are a made-up pattern, not letters.

Reads _includes/trees.svg (made by scripts/trees.py) and writes
_includes/about-emblem.svg. Run: python3 scripts/emblem.py
"""
import re

# Where the trunks cross, in the trees drawing's own units. Worked out from
# the two trunk curves in trees.svg:
#   silver M268 640 C262 590 214 560 206 500
#   gold   M232 640 C240 590 300 556 314 498
CROSS_X, CROSS_Y = 251.9, 596.4

HALF = 170          # the sword runs from CROSS_Y - HALF (pommel) to CROSS_Y + HALF (point)
SCALE = 1.0


def P(x, y):
    """sword units (0,0 = sword centre, y down toward the point) to tree units"""
    return f"{CROSS_X + x * SCALE:.1f} {CROSS_Y + y * SCALE:.1f}"


def path(*cmds):
    out = []
    for c in cmds:
        op, pts = c[0], c[1:]
        out.append(op + " ".join(P(*p) for p in pts))
    return "".join(out) + "Z"


def sword():
    shapes = []
    # pommel: a long faceted drop, widest a third of the way down
    shapes.append(path(("M", (0, -170)), ("C", (7, -166), (11, -156), (10.5, -150)),
                       ("C", (10, -143), (6, -139), (4.5, -136)), ("L", (-4.5, -136)),
                       ("C", (-6, -139), (-10, -143), (-10.5, -150)),
                       ("C", (-11, -156), (-7, -166), (0, -170))))
    # collar between pommel and grip
    shapes.append(path(("M", (-7, -136)), ("L", (7, -136)), ("L", (6, -131)), ("L", (-6, -131))))
    # grip: long, a little waisted, room for two hands
    shapes.append(path(("M", (-5, -131)), ("L", (5, -131)), ("C", (4, -110), (4, -92), (5.5, -74)),
                       ("L", (-5.5, -74)), ("C", (-4, -92), (-4, -110), (-5, -131))))
    # crossguard: a centre block and two arms that sweep down toward the blade
    shapes.append(path(("M", (-9, -76)), ("L", (9, -76)),
                       ("C", (24, -75), (44, -72), (58, -60)),   # upper edge of right arm
                       ("L", (63, -52)),                          # tip, turned down
                       ("C", (54, -60), (36, -66), (12, -64)),   # lower edge back in
                       ("L", (8, -58)), ("L", (-8, -58)),
                       ("L", (-12, -64)),
                       ("C", (-36, -66), (-54, -60), (-63, -52)),
                       ("L", (-58, -60)),
                       ("C", (-44, -72), (-24, -75), (-9, -76))))
    # blade: narrow and straight, tapering to a point
    shapes.append(path(("M", (-7, -58)), ("L", (7, -58)), ("L", (6.4, 118)),
                       ("C", (6, 138), (3, 156), (0, 170)),
                       ("C", (-3, 156), (-6, 138), (-6.4, 118))))
    detail = []
    # grip wrap
    for y in range(-126, -78, 6):
        detail.append(f"M{P(-4.6, y)}L{P(4.6, y + 3)}")
    # facet on the pommel and its stone
    detail.append(f"M{P(0, -167)}L{P(0, -139)}")
    # fuller down the blade
    detail.append(f"M{P(0, -50)}L{P(0, 126)}")
    # engraved marks either side of the fuller, near the guard: a made-up
    # pattern of ticks and dots
    marks = []
    y = -48.0
    i = 0
    while y < 52:
        side = -1 if i % 2 == 0 else 1
        kind = i % 3
        if kind == 0:
            marks.append(f"M{P(side * 2.4, y)}L{P(side * 4.2, y + 3.4)}")
        elif kind == 1:
            marks.append(f"M{P(side * 2.2, y)}L{P(side * 4.4, y)}M{P(side * 3.3, y)}L{P(side * 3.3, y + 3)}")
        else:
            marks.append(f"M{P(side * 2.4, y + 1)}L{P(side * 4.2, y + 1)}")
        y += 4.6 if side == 1 else 0.0
        i += 1
    dots = "".join(f'<circle cx="{P(0, yy).split()[0]}" cy="{P(0, yy).split()[1]}" r="1.1"/>'
                   for yy in (-54, 56))
    gem = f'<circle cx="{P(0, -151).split()[0]}" cy="{P(0, -151).split()[1]}" r="3.6"/>'
    return ('<g class="sword">'
            '<path class="sword-shape" d="' + "".join(shapes) + '"/>'
            '<g class="sword-detail">'
            '<path d="' + "".join(detail) + '"/>'
            '<path class="sword-runes" d="' + "".join(marks) + '"/>'
            + dots + gem +
            "</g></g>")


def main():
    trees = open("_includes/trees.svg").read()
    m = re.search(r'viewBox="([-\d.]+) ([-\d.]+) ([-\d.]+) ([-\d.]+)"', trees)
    x0, y0, w, h = map(float, m.groups())
    # make room below the trees for the point of the sword, and keep the
    # crossing exactly in the middle left to right
    bottom = CROSS_Y + HALF * SCALE + 8
    half_w = max(CROSS_X - x0, x0 + w - CROSS_X)
    vb = f"{CROSS_X - half_w:.1f} {y0:.1f} {2 * half_w:.1f} {bottom - y0:.1f}"
    svg = trees.replace(m.group(0), f'viewBox="{vb}"', 1)
    svg = svg.replace('class="trees"', 'class="trees emblem"', 1)
    # ids must be unique on the page
    svg = svg.replace('id="glow-silver"', 'id="em-glow-silver"').replace("url(#glow-silver)", "url(#em-glow-silver)")
    svg = svg.replace('id="glow-gold"', 'id="em-glow-gold"').replace("url(#glow-gold)", "url(#em-glow-gold)")
    # the trunks fade out below the crossing, so the blade reads as standing in mist
    fade = ('<linearGradient id="em-fade" gradientUnits="userSpaceOnUse" x1="0" y1="%.1f" x2="0" y2="%.1f">'
            '<stop offset="0" stop-color="#fff"/><stop offset="1" stop-color="#fff" stop-opacity="0"/></linearGradient>'
            '<mask id="em-mask" maskUnits="userSpaceOnUse" x="-2000" y="-2000" width="4000" height="4000">'
            '<rect x="-2000" y="-2000" width="4000" height="4000" fill="url(#em-fade)"/></mask>') % (CROSS_Y + 4, 640)
    svg = svg.replace("</defs>", fade + "</defs>", 1)
    svg = svg.replace('<g class="tree tree-silver">', '<g mask="url(#em-mask)"><g class="tree tree-silver">', 1)
    svg = re.sub(r"</svg>\s*$", "</g>\n" + sword() + "\n</svg>\n", svg)
    open("_includes/about-emblem.svg", "w").write(svg)
    print("wrote _includes/about-emblem.svg, viewBox", vb)


if __name__ == "__main__":
    main()
