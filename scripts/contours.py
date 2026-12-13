"""Generate a decorative topographic contour SVG (marching squares over a seeded field).

Home page map:  python3 scripts/contours.py > _includes/topo.svg
Blog banner:    python3 scripts/contours.py 23 1200 320 topo-banner 16 > _includes/topo-blog.svg
"""
import math, random, sys

args = sys.argv[1:]
SEED = int(args[0]) if len(args) > 0 else 1797
W = int(args[1]) if len(args) > 1 else 1200   # viewBox size
H = int(args[2]) if len(args) > 2 else 640
CLS = args[3] if len(args) > 3 else "topo"
NLEV = int(args[4]) if len(args) > 4 else 26
NX, NY = 150, max(20, round(150 * H / W))    # grid resolution
random.seed(SEED)         # stable output

# Field: a few gaussian "hills" + gentle ridges, loosely like a coastal mountain range.
hills = []
for _ in range(9):
    hills.append((random.uniform(0.05, 0.95), random.uniform(0.1, 0.9),
                  random.uniform(0.08, 0.22), random.uniform(0.5, 1.2)))
# a ridge line running east-west, like an island spine
def field(u, v):
    z = 0.0
    for (cx, cy, r, a) in hills:
        d2 = ((u - cx) * 1.9) ** 2 + (v - cy) ** 2
        z += a * math.exp(-d2 / (2 * r * r))
    ridge = 0.9 * math.exp(-((v - (0.42 + 0.12 * math.sin(u * 5.1))) ** 2) / 0.02)
    z += ridge * (0.6 + 0.4 * math.sin(u * 3.3 + 1.2))
    z += 0.08 * math.sin(u * 17 + v * 9) + 0.05 * math.cos(u * 23 - v * 13)
    return z

grid = [[field(i / (NX - 1), j / (NY - 1)) for i in range(NX)] for j in range(NY)]
zmin = min(min(r) for r in grid); zmax = max(max(r) for r in grid)
levels = [zmin + (zmax - zmin) * k / NLEV for k in range(2, NLEV)]

def interp(p1, p2, z1, z2, t):
    f = 0.5 if z2 == z1 else (t - z1) / (z2 - z1)
    return (p1[0] + f * (p2[0] - p1[0]), p1[1] + f * (p2[1] - p1[1]))

sx, sy = W / (NX - 1), H / (NY - 1)
def segments(t):
    segs = []
    for j in range(NY - 1):
        for i in range(NX - 1):
            pts = [(i, j), (i + 1, j), (i + 1, j + 1), (i, j + 1)]
            zs = [grid[y][x] for x, y in pts]
            idx = sum(1 << k for k in range(4) if zs[k] > t)
            if idx in (0, 15):
                continue
            edges = []
            for k in range(4):
                a, b = k, (k + 1) % 4
                if (zs[a] > t) != (zs[b] > t):
                    edges.append(interp(pts[a], pts[b], zs[a], zs[b], t))
            if len(edges) == 2:
                segs.append((edges[0], edges[1]))
            elif len(edges) == 4:
                segs.append((edges[0], edges[1])); segs.append((edges[2], edges[3]))
    return segs

def key(p):
    return (round(p[0], 4), round(p[1], 4))

def chain(segs):
    adj = {}
    for s in segs:
        for p in s:
            adj.setdefault(key(p), []).append(s)
    used = set(); lines = []
    for s in segs:
        if id(s) in used: continue
        used.add(id(s)); line = [s[0], s[1]]
        for direction in (1, 0):
            while True:
                end = line[-1] if direction else line[0]
                nxt = None
                for c in adj.get(key(end), []):
                    if id(c) not in used: nxt = c; break
                if not nxt: break
                used.add(id(nxt))
                other = nxt[1] if key(nxt[0]) == key(end) else nxt[0]
                if direction: line.append(other)
                else: line.insert(0, other)
        lines.append(line)
    return lines

def fmt(p):
    return f"{p[0]*sx:.0f} {p[1]*sy:.0f}"

out = [f'<svg class="{CLS}" xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" preserveAspectRatio="xMidYMid slice" aria-hidden="true" focusable="false">']
for n, t in enumerate(levels):
    lines = [l for l in chain(segments(t)) if len(l) > 3]
    if not lines: continue
    d = " ".join("M" + fmt(l[0]) + "L" + " ".join(fmt(p) for p in l[1:]) for l in lines)
    cls = "topo-index" if n % 5 == 4 else "topo-line"
    out.append(f'<path class="{cls}" pathLength="1" d="{d}"/>')
out.append("</svg>")
sys.stdout.write("\n".join(out) + "\n")
