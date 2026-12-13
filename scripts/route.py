"""Draw the dotted voyage from Barbados to Jamaica on the home page map.

Each dot is its own tiny round mark, so the line can be laid down dot by dot
from Barbados to Jamaica with plain CSS (no masks or dash tricks, which some
browsers garble). Writes _includes/route.svg.
Run: python3 scripts/route.py

The map is stretched to fit (preserveAspectRatio="none"), so dot spacing is
worked out for the chart's usual size on a wide screen and on a phone.
"""
import math

START, DRAW = 2.3, 1.5   # seconds: when the line starts, how long it takes
GAP = 9                  # pixels between dots

ROUTES = {
    # class: (bezier from Barbados to Jamaica in 0-100 map units, px per unit x, y)
    "route-wide": (((89, 44), (84, 14), (70, 8), (60, 20)), 11.0, 6.4),
    "route-narrow": (((66, 34), (56, 12), (30, 6), (16, 14)), 3.4, 5.6),
}


def bez(p, t):
    u = 1 - t
    return tuple(u**3 * p[0][k] + 3 * u * u * t * p[1][k] + 3 * u * t * t * p[2][k] + t**3 * p[3][k] for k in (0, 1))


out = ['<svg class="route" viewBox="0 0 100 100" preserveAspectRatio="none" aria-hidden="true" focusable="false">']
for cls, (pts, sx, sy) in ROUTES.items():
    # walk the curve finely, dropping a dot every GAP screen pixels
    dots, acc, prev = [bez(pts, 0)], 0.0, bez(pts, 0)
    for i in range(1, 2001):
        cur = bez(pts, i / 2000)
        acc += math.hypot((cur[0] - prev[0]) * sx, (cur[1] - prev[1]) * sy)
        if acc >= GAP:
            dots.append(cur)
            acc = 0.0
        prev = cur
    n = len(dots)
    marks = "".join(
        f'<path style="animation-delay:{START + DRAW * k / (n - 1):.2f}s" d="M{x:.2f} {y:.2f}h.01"/>'
        for k, (x, y) in enumerate(dots))
    out.append(f'<g class="{cls}">{marks}</g>')
out.append("</svg>")
open("_includes/route.svg", "w").write("\n".join(out) + "\n")
print({c: None for c in ROUTES}, "dots written")
