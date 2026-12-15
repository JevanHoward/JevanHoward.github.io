"""Draw the Fitness page's sword: the same longsword that stands between the
trees on the About page (scripts/emblem.py), on its own, point down.

Writes _includes/sword-mark.svg (the whole sword, for the banner) and
_includes/sword-hilt.svg (pommel, grip and guard only: the Events timeline
draws its blade in CSS so it can run as long as the list).
Run: python3 scripts/sword_mark.py
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import emblem  # noqa: E402

PAD = 2
HILT_END = 90   # sword units above the centre where the hilt drawing stops


def main():
    x0 = emblem.CROSS_X - 41 - PAD
    y0 = emblem.CROSS_Y - emblem.HALF - PAD
    w = 2 * (41 + PAD)
    h = 2 * (emblem.HALF + PAD)
    svg = (f'<svg class="sword-mark" viewBox="{x0:.1f} {y0:.1f} {w:.1f} {h:.1f}" '
           'preserveAspectRatio="xMidYMin meet" aria-hidden="true" focusable="false">'
           + emblem.sword() + "</svg>\n")
    open("_includes/sword-mark.svg", "w").write(svg)
    # the hilt: from the pommel to just below the guard
    hilt_h = emblem.HALF - HILT_END + PAD
    svg = (f'<svg class="sword-hilt" viewBox="{x0:.1f} {y0:.1f} {w:.1f} {hilt_h:.1f}" '
           'aria-hidden="true" focusable="false">' + emblem.sword() + "</svg>\n")
    open("_includes/sword-hilt.svg", "w").write(svg)
    print("wrote _includes/sword-mark.svg and _includes/sword-hilt.svg")


if __name__ == "__main__":
    main()
