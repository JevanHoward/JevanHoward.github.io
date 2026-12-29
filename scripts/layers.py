"""Draw the sheets for a project's stack of data layers (_includes/layer-sheet.html).

    python3 scripts/layers.py > _includes/layer-sheet.html

One made-up piece of land, seen five ways: as radar returns, as terrain, as
water, as a street map, and as a bare survey grid for any other dataset. The
sheets share the same coast and river, so they line up when they are stacked.
It is decoration: none of it is real data. Colours come from style.css.
"""
import math, random

random.seed(1797)
N = 46                      # grid cells a side; a sheet is 100 x 100 units

def f(x):                   # one decimal, no trailing zero
    return f"{x:.1f}".rstrip("0").rstrip(".") or "0"

def river(v):               # where the river runs, west to east, down the sheet
    return 0.44 + 0.13 * math.sin(v * 4.4 + 0.5) + 0.04 * math.sin(v * 11)

def land(u, v):
    z = 0.62
    z += 0.55 * math.exp(-(((u - 0.80) / 0.20) ** 2 + ((v - 0.24) / 0.22) ** 2))
    z += 0.42 * math.exp(-(((u - 0.13) / 0.16) ** 2 + ((v - 0.50) / 0.22) ** 2))
    z += 0.20 * math.exp(-(((u - 0.72) / 0.14) ** 2 + ((v - 0.68) / 0.12) ** 2))
    width = 0.030 + 0.075 * v ** 2
    z -= 0.50 * math.exp(-((u - river(v)) / width) ** 2)
    z -= 1.10 * max(0.0, v - (0.86 + 0.05 * math.sin(u * 7.5)))  * 3.2   # the sea
    return z + 0.025 * math.sin(u * 19 + v * 7) + 0.02 * math.cos(u * 9 - v * 21)

g = [[land(i / N, j / N) for i in range(N + 1)] for j in range(N + 1)]
WATER = 0.36

def above(t, sign=1):
    """Filled region where the land is above t (or below, with sign=-1), as one path."""
    d = []
    s = 100 / N
    for j in range(N):
        run = []
        for i in range(N):
            c = [(i, j), (i + 1, j), (i + 1, j + 1), (i, j + 1)]
            z = [sign * (g[y][x] - t) for x, y in c]
            poly = []
            for k in range(4):
                a, b = k, (k + 1) % 4
                if z[a] >= 0: poly.append(c[a])
                if (z[a] >= 0) != (z[b] >= 0):
                    r = z[a] / (z[a] - z[b])
                    poly.append((c[a][0] + r * (c[b][0] - c[a][0]), c[a][1] + r * (c[b][1] - c[a][1])))
            if len(poly) == 4 and all(v >= 0 for v in z):
                run.append(i); continue
            if run:
                d.append(f"M{f(run[0]*s)} {f(j*s)}H{f((run[-1]+1)*s)}v{s:.2f}H{f(run[0]*s)}z"); run = []
            if len(poly) >= 3:
                d.append("M" + "L".join(f"{f(x*s)} {f(y*s)}" for x, y in poly) + "z")
        if run:
            d.append(f"M{f(run[0]*s)} {f(j*s)}H{f((run[-1]+1)*s)}v{s:.2f}H{f(run[0]*s)}z")
    return "".join(d)

def lines(t):
    """The contour where the land is exactly t, as joined-up lines."""
    segs = []
    for j in range(N):
        for i in range(N):
            c = [(i, j), (i + 1, j), (i + 1, j + 1), (i, j + 1)]
            z = [g[y][x] - t for x, y in c]
            e = []
            for k in range(4):
                a, b = k, (k + 1) % 4
                if (z[a] >= 0) != (z[b] >= 0):
                    r = z[a] / (z[a] - z[b])
                    e.append((round(c[a][0] + r * (c[b][0] - c[a][0]), 3), round(c[a][1] + r * (c[b][1] - c[a][1]), 3)))
            for q in range(0, len(e) - 1, 2): segs.append((e[q], e[q + 1]))
    ends = {}
    for n, (a, b) in enumerate(segs):
        ends.setdefault(a, []).append(n); ends.setdefault(b, []).append(n)
    used, out, s = set(), [], 100 / N
    for n, seg in enumerate(segs):
        if n in used: continue
        used.add(n); line = list(seg)
        for flip in (0, 1):
            if flip: line.reverse()
            while True:
                m = next((m for m in ends[line[-1]] if m not in used), None)
                if m is None: break
                used.add(m); a, b = segs[m]
                line.append(b if a == line[-1] else a)
        if len(line) > 5:
            pts = line[::2] + ([line[-1]] if len(line) % 2 == 0 else [])
            out.append("M" + "L".join(f"{f(x*s)} {f(y*s)}" for x, y in pts))
    return "".join(out)

# ---- radar: a coarse image of grey pixels, water dark, slopes bright
P = 27
tones = {k: [] for k in range(5)}
for j in range(P):
    row = []
    for i in range(P):
        u, v = (i + .5) / P, (j + .5) / P
        z = land(u, v); slope = land(u + .02, v) - land(u - .02, v)
        b = 0.12 if z < WATER else 0.55 + max(-.3, min(.3, slope * 1.1))
        b = b + random.gauss(0, 0.05 if z < WATER else 0.15)
        row.append(max(0, min(4, int(b * 5))))
    i = 0
    while i < P:
        k = i
        while k < P and row[k] == row[i]: k += 1
        q = 100 / P
        tones[row[i]].append(f"M{i*q:.1f} {j*q:.1f}h{(k-i)*q:.1f}v{q:.2f}h-{(k-i)*q:.1f}z")
        i = k
sar = "".join(f'<path class="sar-{k}" d="{"".join(d)}"/>' for k, d in tones.items() if d)

# ---- terrain: tinted by height, with contours
dem = f'<path class="dem-sea" d="M0 0H100V100H0z"/>'
for k, t in enumerate((WATER, 0.56, 0.68, 0.80, 0.94)):
    dem += f'<path class="dem-{k}" d="{above(t)}"/>'
dem += f'<path class="dem-line" d="{"".join(lines(t) for t in (0.50, 0.62, 0.74, 0.87, 1.0, 1.1))}"/>'

# ---- water: the river and the sea, shaded along the shore like an engraved chart
water = f'<path class="wat-fill" d="{above(WATER, -1)}"/><path class="wat-shore" d="{lines(WATER)}"/>'
water += f'<path class="wat-lap" d="{lines(WATER - .07)}{lines(WATER - .15)}{lines(WATER - .26)}"/>'

# ---- streets: a few roads that keep off the water, and the blocks beside them
def dry(x, y): return land(x / 100, y / 100) > WATER + 0.05
roads = ["M64 0C60 18 70 34 66 50S60 70 64 82", "M66 50C78 48 88 54 100 50", "M67 38C52 34 40 36 28 33S10 22 0 24",
         "M28 33C24 48 30 62 24 80", "M62 69C76 72 88 68 100 72", "M26 64C18 66 8 62 0 66"]
small = ["M74 49V71", "M84 51V70", "M66 60H92", "M10 23V63", "M18 28V65", "M4 44H27", "M78 0V34", "M65 22H100"]
blocks = []
for _ in range(900):
    x, y = random.uniform(2, 95), random.uniform(3, 80)
    near = min(abs(x - 70), abs(x - 79), abs(x - 88), abs(x - 14), abs(x - 22), abs(x - 6))
    if near > 3 or not dry(x, y) or not dry(x + 3, y + 3): continue
    w, h = random.choice(((2.4, 1.8), (1.8, 2.6), (3.2, 2)))
    if any(abs(x - a) < 3.6 and abs(y - b) < 3.2 for a, b, *_ in blocks): continue
    blocks.append((x, y, w, h))
osm = f'<path class="osm-water" d="{above(WATER, -1)}"/>'
osm += f'<path class="osm-block" d="{"".join(f"M{x:.1f} {y:.1f}h{w}v{h}h-{w}z" for x, y, w, h in blocks)}"/>'
osm += f'<path class="osm-minor" d="{"".join(small)}"/><path class="osm-case" d="{"".join(roads)}"/><path class="osm-road" d="{"".join(roads)}"/>'

# ---- anything else: a survey grid with its stations
grid = f'<path class="grd-line" d="{"".join(f"M{k} 0V100M0 {k}H100" for k in range(10, 100, 10))}"/>'
grid += f'<path class="grd-line grd-main" d="M50 0V100M0 50H100"/><path class="grd-point" d="'
grid += "".join(f"M{10*random.randint(1,9)} {10*random.randint(1,9)}h.01" for _ in range(14)) + '"/>'

HEAD = '''{%- comment -%} Made by scripts/layers.py. One sheet of a project's layer stack: kind = sar | dem | water | osm | grid. A drawing, not real data. {%- endcomment -%}
<svg class="sheet-art" viewBox="0 0 200 106" aria-hidden="true" focusable="false"><path class="sheet-edge" d="M0 50L100 100L200 50V53L100 103L0 53z"/><g transform="matrix(1 .5 -1 .5 100 0)"><path class="sheet-paper" d="M0 0H100V100H0z"/>{%- case include.kind -%}'''
print(HEAD, end="")
for k, art in (("sar", sar), ("dem", dem), ("water", water), ("osm", osm)):
    print(f'{{%- when "{k}" -%}}{art}', end="")
print(f'{{%- else -%}}{grid}{{%- endcase -%}}<path class="sheet-rim" d="M0 0H100V100H0z"/></g></svg>')
