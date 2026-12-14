"""Draw the About page's emblem: the two trees with a sword standing
between them, the sword's centre on the point where the two trunks cross.

The sword is drawn to the shape of a plain medieval longsword from a
reference photo Jevan picked (see sword() below).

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
    """A plain medieval longsword, point down, drawn to the shape of the
    reference photo Jevan chose: a flared pommel, a wrapped grip with a ring
    in the middle, a straight crossguard with flared ends turned slightly
    toward the blade, and a straight blade with a short fuller."""
    shapes = []
    # pommel: flares out toward the end, with a rounded cap
    shapes.append(path(("M", (-4.2, -152)), ("C", (-5.5, -158), (-8.5, -163), (-9.5, -166)),
                       ("C", (-9.5, -169), (-5, -170), (0, -170)),
                       ("C", (5, -170), (9.5, -169), (9.5, -166)),
                       ("C", (8.5, -163), (5.5, -158), (4.2, -152))))
    # small ring between pommel and grip
    shapes.append(path(("M", (-5.6, -152.5)), ("L", (5.6, -152.5)), ("L", (5.6, -149)), ("L", (-5.6, -149))))
    # grip: two wrapped sections either side of a ring
    shapes.append(path(("M", (-4.8, -149)), ("L", (4.8, -149)), ("C", (5.8, -140), (5.8, -134), (5.2, -129)),
                       ("L", (-5.2, -129)), ("C", (-5.8, -134), (-5.8, -140), (-4.8, -149))))
    shapes.append(path(("M", (-6.4, -129.5)), ("L", (6.4, -129.5)), ("L", (6.4, -125.5)), ("L", (-6.4, -125.5))))
    shapes.append(path(("M", (-5.2, -126)), ("L", (5.2, -126)), ("C", (5.8, -119), (5.9, -112), (5.6, -105)),
                       ("L", (-5.6, -105)), ("C", (-5.9, -112), (-5.8, -119), (-5.2, -126))))
    # crossguard: a straight bar with a small centre block and flared ends
    shapes.append(path(("M", (-7.5, -106)), ("L", (7.5, -106)), ("L", (8.5, -102.5)),
                       ("L", (33, -102)),                       # top of right arm
                       ("L", (38, -105.5)), ("L", (40.5, -100)),  # flared end, tipped toward the blade
                       ("L", (37, -91.5)), ("L", (34.5, -97.5)),
                       ("L", (8.5, -97.5)), ("L", (7.5, -94)), ("L", (-7.5, -94)), ("L", (-8.5, -97.5)),
                       ("L", (-34.5, -97.5)), ("L", (-37, -91.5)), ("L", (-40.5, -100)), ("L", (-38, -105.5)),
                       ("L", (-33, -102)), ("L", (-8.5, -102.5))))
    # blade: straight, tapering evenly, with a sharp point
    shapes.append(path(("M", (-6.6, -94)), ("L", (6.6, -94)), ("L", (3.2, 148)),
                       ("L", (0, 170)), ("L", (-3.2, 148))))
    detail = []
    # wrap ridges on both grip sections
    for y in [-145, -141, -137, -133] + [-121, -117, -113, -109]:
        detail.append(f"M{P(-5, y)}L{P(5, y + 1.6)}")
    # fuller: runs a little under half way down the blade
    detail.append(f"M{P(0, -91)}L{P(0, 20)}")
    return ('<g class="sword">'
            '<path class="sword-shape" d="' + "".join(shapes) + '"/>'
            '<g class="sword-detail">'
            '<path d="' + "".join(detail) + '"/>'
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
