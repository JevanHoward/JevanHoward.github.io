"""Draw the art for the Photos albums, the Builds page and the Projects map.

All original drawings, made from seeded random numbers so they come out the
same every time. Run from the repository folder:
    python3 scripts/art.py

Writes:
  _includes/stars.svg       Astronomy banner: a star field, a few made-up
                            constellations and a crescent moon
  _includes/fern.svg        Nature banner: fern fronds
  _includes/tracks.svg      Fauna banner: bird and small-mammal tracks
  _includes/skyline.svg     Builds banner: a city skyline with lit windows
  assets/img/projects-map.svg  Projects page: the full-page map behind everything
"""
import math
import random
import subprocess
import sys


def f(v):
    return f"{v:.1f}".rstrip("0").rstrip(".")


# ---------------------------------------------------------------- stars
def stars():
    random.seed(4471)
    W, H = 1200, 320
    out = [f'<svg class="stars" viewBox="0 0 {W} {H}" preserveAspectRatio="xMidYMid slice" aria-hidden="true" focusable="false">']
    out.append('<defs><radialGradient id="star-glow"><stop offset="0" stop-color="#fff" stop-opacity=".9"/>'
               '<stop offset="1" stop-color="#9fb8ff" stop-opacity="0"/></radialGradient></defs>')
    # a faint band like the Milky Way
    band = []
    for _ in range(420):
        t = random.random()
        x = t * W
        y = 250 - t * 210 + random.gauss(0, 34)
        band.append(f'<circle cx="{f(x)}" cy="{f(y)}" r="{f(random.uniform(.3, .9))}"/>')
    out.append('<g class="st-band">' + "".join(band) + "</g>")
    field = []
    for _ in range(260):
        x, y = random.uniform(0, W), random.uniform(0, H)
        r = random.choice([.5, .6, .7, .8, 1, 1.2, 1.5])
        tw = ' class="tw"' if random.random() < .12 else ""
        field.append(f'<circle{tw} cx="{f(x)}" cy="{f(y)}" r="{r}"/>')
    out.append('<g class="st-field">' + "".join(field) + "</g>")
    # three made-up constellations
    cons = []
    nodes = []
    for (cx, cy) in [(640, 90), (860, 210), (1040, 80)]:
        pts = [(cx, cy)]
        for _ in range(random.randint(4, 6)):
            px, py = pts[-1]
            a = random.uniform(-math.pi, math.pi)
            d = random.uniform(32, 64)
            pts.append((px + math.cos(a) * d, min(H - 20, max(20, py + math.sin(a) * d))))
        cons.append("M" + " L".join(f"{f(x)} {f(y)}" for x, y in pts))
        for x, y in pts:
            nodes.append(f'<circle cx="{f(x)}" cy="{f(y)}" r="2"/>'
                         f'<circle class="st-halo" cx="{f(x)}" cy="{f(y)}" r="7"/>')
    out.append('<path class="st-lines" d="' + " ".join(cons) + '"/>')
    out.append('<g class="st-nodes">' + "".join(nodes) + "</g>")
    # a crescent moon
    # the lit part is the outer circle minus an offset circle, drawn as one
    # shape so it sits on any sky colour
    (x1, y1, r1), (x2, y2, r2) = (1110, 230, 46), (1128, 216, 42)
    d = math.hypot(x2 - x1, y2 - y1)
    a = (r1 * r1 - r2 * r2 + d * d) / (2 * d)
    h = math.sqrt(r1 * r1 - a * a)
    mx, my = x1 + a * (x2 - x1) / d, y1 + a * (y2 - y1) / d
    p1 = (mx + h * (y2 - y1) / d, my - h * (x2 - x1) / d)
    p2 = (mx - h * (y2 - y1) / d, my + h * (x2 - x1) / d)
    out.append(f'<path class="st-moon" d="M{f(p1[0])} {f(p1[1])}A{r1} {r1} 0 1 0 {f(p2[0])} {f(p2[1])}'
               f'A{r2} {r2} 0 1 1 {f(p1[0])} {f(p1[1])}Z"/>')
    out.append("</svg>")
    return "\n".join(out)


# ---------------------------------------------------------------- fern
def fern():
    random.seed(311)
    W, H = 1200, 320
    paths = {"a": [], "b": []}
    stems = []

    def frond(x, y, ang, length, kind, depth=0):
        """a curving rachis with paired leaflets that shrink toward the tip"""
        n = 22
        pts = []
        a = math.radians(ang)
        curl = random.uniform(.010, .018) * (1 if random.random() < .5 else -1)
        px, py = x, y
        step = length / n
        for i in range(n + 1):
            pts.append((px, py))
            a += curl * (1 + i / n * 2)
            px += math.sin(a) * step
            py -= math.cos(a) * step
        stems.append("M" + " L".join(f"{f(p[0])} {f(p[1])}" for p in pts))
        for i in range(2, n):
            (x0, y0), (x1, y1) = pts[i], pts[i + 1]
            da = math.atan2(x1 - x0, -(y1 - y0))
            size = length * .2 * (1 - i / n) ** .8 * (1 if depth == 0 else .5)
            for side in (-1, 1):
                la = da + side * math.radians(62 - i * 1.2)
                tx, ty = x0 + math.sin(la) * size, y0 - math.cos(la) * size
                w = size * .28
                nx, ny = math.cos(la) * w, math.sin(la) * w
                mx, my = (x0 + tx) / 2, (y0 + ty) / 2
                paths[kind].append(f"M{f(x0)} {f(y0)}Q{f(mx + nx)} {f(my + ny)} {f(tx)} {f(ty)}"
                                   f"Q{f(mx - nx)} {f(my - ny)} {f(x0)} {f(y0)}Z")

    for i in range(9):
        x = 560 + i * 78 + random.uniform(-20, 20)
        frond(x, H + 10, random.uniform(-38, 38), random.uniform(190, 300), "a" if i % 2 else "b")
    out = [f'<svg class="fern" viewBox="0 0 {W} {H}" preserveAspectRatio="xMaxYMax slice" aria-hidden="true" focusable="false">']
    out.append('<path class="fern-a" d="' + "".join(paths["a"]) + '"/>')
    out.append('<path class="fern-b" d="' + "".join(paths["b"]) + '"/>')
    out.append('<path class="fern-stem" d="' + "".join(stems) + '"/>')
    out.append("</svg>")
    return "\n".join(out)


# ---------------------------------------------------------------- tracks
def tracks():
    random.seed(77)
    W, H = 1200, 320
    bird, paw = [], []

    def bird_print(x, y, ang):
        a = math.radians(ang)
        def rot(dx, dy):
            return (x + dx * math.cos(a) - dy * math.sin(a), y + dx * math.sin(a) + dy * math.cos(a))
        toes = [(0, -16), (-10, -11), (10, -11), (0, 7)]
        for dx, dy in toes:
            ex, ey = rot(dx, dy)
            bird.append(f"M{f(x)} {f(y)}L{f(ex)} {f(ey)}")

    def paw_print(x, y, ang, s=1):
        a = math.radians(ang)
        def rot(dx, dy):
            return (x + (dx * math.cos(a) - dy * math.sin(a)) * s, y + (dx * math.sin(a) + dy * math.cos(a)) * s)
        px, py = rot(0, 3)
        paw.append(f'<ellipse cx="{f(px)}" cy="{f(py)}" rx="{f(8 * s)}" ry="{f(6.5 * s)}"/>')
        for dx, dy in [(-10, -9), (-4, -15), (4, -15), (10, -9)]:
            tx, ty = rot(dx, dy)
            paw.append(f'<ellipse cx="{f(tx)}" cy="{f(ty)}" rx="{f(2.6 * s)}" ry="{f(3.4 * s)}"/>')

    # a bird walks in from the left and wanders up
    x, y = 470, 300
    for i in range(16):
        ang = 70 + random.uniform(-8, 8)
        side = 1 if i % 2 else -1
        bird_print(x + side * 6, y + side * 4, ang)
        x += 44; y -= 10 + random.uniform(-6, 6)
    # a small mammal trots across in pairs
    x, y = 520, 120
    for i in range(12):
        ang = 100 + random.uniform(-6, 6)
        paw_print(x, y, ang, .95)
        paw_print(x + 10, y + 22, ang, .85)
        x += 58; y += 14 + random.uniform(-8, 8)
    out = [f'<svg class="tracks" viewBox="0 0 {W} {H}" preserveAspectRatio="xMaxYMid slice" aria-hidden="true" focusable="false">']
    out.append('<path class="tr-bird" d="' + "".join(bird) + '"/>')
    out.append('<g class="tr-paw">' + "".join(paw) + "</g>")
    out.append("</svg>")
    return "\n".join(out)


# ---------------------------------------------------------------- skyline
def skyline():
    random.seed(2049)
    W, H = 1200, 320
    far, near, lit, signs = [], [], [], []
    x = -10
    while x < W:  # far row
        w = random.randint(40, 90); h = random.randint(90, 200)
        far.append(f"M{x} {H}V{H - h}H{x + w}V{H}Z")
        x += w + random.randint(0, 6)
    x = -20
    while x < W:  # near row, with windows
        w = random.randint(50, 110); h = random.randint(50, 150)
        top = H - h
        d = f"M{x} {H}V{top}"
        if random.random() < .35:  # antenna
            ax = x + w // 2
            d += f"H{ax - 2}V{top - 28}H{ax + 2}V{top}"
            signs.append(f'<circle cx="{ax}" cy="{top - 30}" r="2.5"/>')
        d += f"H{x + w}V{H}Z"
        near.append(d)
        for wy in range(top + 10, H - 8, 12):
            for wx in range(x + 8, x + w - 8, 11):
                if random.random() < .16:
                    lit.append(f'<rect x="{wx}" y="{wy}" width="5" height="6"/>')
        x += w + random.randint(2, 10)
    out = [f'<svg class="skyline" viewBox="0 0 {W} {H}" preserveAspectRatio="xMidYMax slice" aria-hidden="true" focusable="false">']
    out.append('<path class="sk-far" d="' + "".join(far) + '"/>')
    out.append('<path class="sk-near" d="' + "".join(near) + '"/>')
    out.append('<g class="sk-lit">' + "".join(lit) + "</g>")
    out.append('<g class="sk-sign">' + "".join(signs) + "</g>")
    out.append("</svg>")
    return "\n".join(out)


# ---------------------------------------------------------------- projects map
def projects_map():
    """the contour script's lines, styled inside the file because a page's
    stylesheet can't reach into a background image"""
    raw = subprocess.run([sys.executable, "scripts/contours.py", "61", "1600", "1000", "map", "34"],
                         capture_output=True, text=True, check=True).stdout
    style = ("<style>.map-line{fill:none;stroke:#4fb3a6;stroke-width:1;opacity:.16}"
             ".map-index{fill:none;stroke:#4fb3a6;stroke-width:1.6;opacity:.3}"
             ".topo-line{fill:none;stroke:#4fb3a6;stroke-width:1;opacity:.16}"
             ".topo-index{fill:none;stroke:#4fb3a6;stroke-width:1.6;opacity:.3}</style>")
    raw = raw.replace("<svg ", '<svg xmlns="http://www.w3.org/2000/svg" ', 1) if "xmlns=" not in raw else raw
    i = raw.index(">", raw.index("<svg")) + 1
    return raw[:i] + style + raw[i:]


if __name__ == "__main__":
    files = {
        "_includes/stars.svg": stars(),
        "_includes/fern.svg": fern(),
        "_includes/tracks.svg": tracks(),
        "_includes/skyline.svg": skyline(),
        "assets/img/projects-map.svg": projects_map(),
    }
    import os
    os.makedirs("assets/img", exist_ok=True)
    for path, svg in files.items():
        open(path, "w").write(svg + "\n")
        print(f"wrote {path} ({len(svg) // 1024} KB)")
