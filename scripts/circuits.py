"""Draw the circuit-board linework for the Projects page banner.

Traces run on a 12px grid with 45-degree jogs, in parallel buses, and end in
vias. A couple of chips sit among them. Writes _includes/circuits.svg.
Run: python3 scripts/circuits.py
"""
import random

random.seed(2077)
W, H, G = 1200, 300, 12
used = set()
paths, vias, pads = [], [], []


def free(pts):
    return all((round(x), round(y)) not in used for x, y in pts)


def mark(pts):
    for x, y in pts:
        used.add((round(x), round(y)))


def trace(x, y, dx, steps):
    """Walk mostly horizontally from (x, y), jogging up or down at 45 degrees."""
    pts, cells = [(x, y)], [(x, y)]
    for _ in range(steps):
        run = random.randint(2, 7)
        for _ in range(run):
            x += dx * G
            cells.append((x, y))
        pts.append((x, y))
        if random.random() < 0.6:
            dy = random.choice((-1, 1))
            for _ in range(random.randint(1, 3)):
                x += dx * G
                y += dy * G
                cells.append((x, y))
            pts.append((x, y))
        if not (G <= x <= W - G and G <= y <= H - G):
            return None
    if not free(cells[1:]):
        return None
    mark(cells)
    return pts


def chip(x, y, w, h):
    pins = []
    for i in range(1, w // G):
        px = x + i * G
        pins.append(f"M{px} {y}v-8M{px} {y + h}v8")
        mark([(px, y - G), (px, y + h + G)])
    for gx in range(x, x + w + 1, G):
        for gy in range(y - G, y + h + G + 1, G):
            used.add((gx, gy))
    return f'<rect class="cb-chip" x="{x}" y="{y}" width="{w}" height="{h}" rx="2"/><path class="cb-pin" d="{"".join(pins)}"/>'


chips = [chip(828, 96, 96, 60), chip(1056, 192, 72, 48), chip(600, 204, 60, 36)]

tries = 0
while len(paths) < 46 and tries < 4000:
    tries += 1
    # more traces toward the right, where there's no heading text
    x = G * round(random.triangular(200, W, W * 0.85) / G)
    y = G * round(random.uniform(G * 2, H - G * 2) / G)
    dx = random.choice((-1, 1))
    lanes = random.choice((1, 1, 2, 3, 4))
    group = []
    for k in range(lanes):
        state = random.getstate()
        p = trace(x, y + k * G, dx, random.randint(2, 5))
        random.setstate(state)  # lanes in a bus follow the same turns
        if p is None:
            break
        group.append(p)
    random.random()
    for p in group:
        paths.append("M" + "L".join(f"{a:.0f} {b:.0f}" for a, b in p))
        vias.append(p[-1])
        pads.append(p[0])

hot = set(random.sample(range(len(vias)), k=min(6, len(vias))))
out = [f'<svg class="circuits" viewBox="0 0 {W} {H}" preserveAspectRatio="xMaxYMid slice" aria-hidden="true" focusable="false">',
       f'<path class="cb-trace" d="{"".join(paths)}"/>',
       *chips,
       "".join(f'<rect class="cb-pad" x="{x - 3:.0f}" y="{y - 3:.0f}" width="6" height="6"/>' for x, y in pads),
       "".join(f'<circle class="{"cb-via cb-hot" if i in hot else "cb-via"}" cx="{x:.0f}" cy="{y:.0f}" r="3.5"/>' for i, (x, y) in enumerate(vias)),
       "</svg>"]
open("_includes/circuits.svg", "w").write("\n".join(out) + "\n")
print(len(paths), "traces")
