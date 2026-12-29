"""Draw the site's logo: Jevan's warrior poet sigil (quill, harp and sword in a
beaded ring), traced from the artwork by hand and simplified so that it still
reads when small.

Writes
  _includes/sigil.svg   the mark beside the name (takes the page's own colours)
  assets/img/icons/icon.svg   the browser tab icon, simpler still, on its own disc
The other files in assets/img/icons are pictures of the same: favicon.ico (at the top of the site) for older
browsers, and the full artwork for phones' home screens.
Run: python3 scripts/sigil.py
"""
import os

# Points are on the artwork's own grid, 1932 units across.
QUILL = ("M410 1520C430 1410 480 1300 545 1205C520 1130 575 1100 590 1060C560 980 590 900 640 870"
         "C650 780 720 690 795 650C810 570 890 490 990 445C1040 390 1100 350 1155 322L1140 365"
         "C1210 290 1320 240 1425 235C1425 330 1380 430 1305 488L1338 480C1300 560 1240 600 1165 612L1230 610"
         "C1190 700 1130 760 1060 795C1020 870 960 940 900 990C880 1040 840 1070 790 1080L845 1095"
         "C780 1150 700 1170 625 1172C590 1290 540 1360 512 1430C480 1470 440 1495 410 1520Z")
SHAFT = "M430 1480C540 1240 760 900 1390 275"
BARBS = "M740 990L930 930M905 785L1130 690M1060 625L1260 550M690 850L720 985M850 640L890 780M1040 470L1050 610"
BLADE = "M470 640L1215 1510C1290 1600 1400 1680 1505 1750C1480 1650 1400 1540 1270 1385L570 560Z"
GUARD = ("M640 402L705 470C610 510 550 560 525 635C455 645 385 690 345 790L275 710C360 690 420 640 455 575"
         "C530 555 590 500 640 402Z")
GRIP = "M255 370L330 322L505 515L415 590Z"
WRAP = "M310 440L395 390M365 510L450 455"
FRAME = ("M800 1090C780 1260 820 1420 905 1580L935 1615L1015 1530C930 1420 880 1250 895 1010Z")  # the pillar
BOARD = "M935 1615L1040 1640L1165 1610L1470 945L1370 915Z"
BOARD_LINE = "M1040 1640L1425 935"
NECK = ("M1050 815L1140 715C1190 780 1240 800 1310 780C1400 730 1490 750 1495 890L1470 945L1370 915"
        "C1420 850 1390 825 1340 850C1250 915 1140 910 1050 815Z")
FOOT = "M905 1580L1040 1640L1175 1605L1185 1670L1020 1712L850 1665L855 1605Z"
KNOB = "M765 560C780 510 870 510 895 535L800 645C800 610 790 590 765 560Z"
STRINGS = [(1005, 870, 1500), (1105, 870, 1385), (1195, 890, 1235), (1277, 885, 1100)]


def strings(pick):
    return "".join(f"M{x} {a}V{b}" for i, (x, a, b) in enumerate(STRINGS) if i in pick)


def mark():
    """About 40px: outlines, beads and a few feather barbs and strings."""
    p = lambda cls, *d: "".join(f'<path class="{cls}" d="{x}"/>' for x in d)
    return ('<svg class="brand-mark" viewBox="40 40 1852 1852" aria-hidden="true" focusable="false">'
            '<circle class="sg-line" cx="966" cy="966" r="880"/>'
            '<circle class="sg-bead" cx="966" cy="966" r="800"/>'
            '<circle class="sg-line" cx="966" cy="966" r="722"/>'
            + p("sg-body", BLADE) + p("sg-body", KNOB, FRAME) + p("sg-fine", strings((0, 1, 2, 3)))
            + p("sg-body", BOARD, NECK, FOOT) + p("sg-fine", BOARD_LINE)
            + p("sg-body", GRIP) + p("sg-fine", WRAP) + p("sg-body", GUARD)
            + '<circle class="sg-body" cx="238" cy="292" r="76"/><circle class="sg-dot" cx="238" cy="292" r="26"/>'
            + p("sg-body", QUILL) + p("sg-fine", SHAFT, BARBS) + "</svg>\n")


INK, PAPER, RED = "#2b241c", "#f6f0e2", "#94493f"


def icon():
    """16 to 48px: solid shapes on a parchment disc, so it shows on light and dark
    tabs alike. The browser drops the class "d" parts when it draws it tiny."""
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1932 1932">'
            '<style>.t{display:none}@media(max-width:24px){.d{display:none}.t{display:inline}}</style>'
            f'<circle cx="966" cy="966" r="962" fill="{PAPER}"/>'
            f'<g class="d"><circle cx="966" cy="966" r="850" fill="none" stroke="{INK}" stroke-width="104"/>{small()}</g><g class="t">{tiny()}</g></svg>\n')


def small():
    return (f'<g fill="none" stroke="{INK}" stroke-linejoin="round" stroke-linecap="round">'
            f'<path stroke-width="118" d="M330 390L1500 1720"/><path stroke-width="104" d="M690 440L350 740"/>'
            f'<circle cx="300" cy="350" r="62" fill="{PAPER}" stroke-width="84"/>'
            f'<path stroke-width="92" fill="{PAPER}" d="M830 1000C800 1240 850 1440 950 1610L1130 1610L1470 930C1510 760 1360 740 1260 800C1180 840 1120 790 1080 740Z"/>'
            f'<path stroke-width="50" d="M1010 900V1500M1130 850V1420M1250 840V1180"/></g>'
            f'<path fill="{INK}" stroke="{PAPER}" stroke-width="80" stroke-linejoin="round" paint-order="stroke" d="{QUILL}"/>'
            f'<path fill="none" stroke="{PAPER}" stroke-width="40" stroke-linecap="round" d="M640 1120C800 880 1000 660 1330 330"/>')


def tiny():
    return (f'<circle cx="966" cy="966" r="900" fill="none" stroke="{INK}" stroke-width="124"/>'
            f'<g fill="none" stroke="{INK}" stroke-linecap="round" stroke-linejoin="round" '
            'transform="translate(966 966) scale(1.12) translate(-966 -966)">'
            f'<path stroke-width="140" d="M430 430L1440 1560"/><path stroke-width="130" d="M700 420L400 720"/>'
            f'<path stroke-width="124" fill="{PAPER}" d="M960 900V1500H1100L1450 880C1420 700 1180 860 960 780"/></g>'
            f'<path fill="{INK}" stroke="{PAPER}" stroke-width="130" stroke-linejoin="round" paint-order="stroke" '
            'transform="translate(966 966) scale(1.12) translate(-966 -966)" d="M430 1530C500 1300 560 1080 640 930C780 660 1080 400 1430 330C1420 660 1180 940 840 1090C720 1140 560 1340 430 1530Z"/>')


if __name__ == "__main__":
    os.makedirs("assets/img/icons", exist_ok=True)
    open("_includes/sigil.svg", "w").write(mark())
    open("assets/img/icons/icon.svg", "w").write(icon())
    print("wrote _includes/sigil.svg and assets/img/icons/icon.svg")
