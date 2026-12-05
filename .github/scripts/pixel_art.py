"""Draw pixel-art images (a bonsai and a flask, one SVG each) as contribution-graph-style SVGs, dark and light. Usage: pixel_art.py [outdir]"""
import math, sys

OUT = sys.argv[1] if len(sys.argv) > 1 else "assets"
COLS, ROWS = 40, 35  # the figure fills almost the whole grid: detail lives in the object, not the margin


def blank():
    return [[0] * COLS for _ in range(ROWS)]


def put(g, x, y, lv):
    if 0 <= x < COLS and 0 <= y < ROWS:
        g[y][x] = lv


def blob(g, cx, cy, rx, ry, leafy=True):
    """Shaded ellipse lit from the top-left; leafy edges are dithered."""
    for y in range(int(cy - ry) - 1, int(cy + ry) + 2):
        for x in range(int(cx - rx) - 1, int(cx + rx) + 2):
            dx, dy = (x - cx) / rx, (y - cy) / ry
            t = dx * dx + dy * dy
            if t > 1 or (leafy and t > .7 and (x * 3 + y * 5) % 4 == 0):
                continue
            v = dy * .6 + dx * .4
            put(g, x, y, 4 if v < -.45 else 3 if v < .15 else 2)


def line(g, pts, widths, lv=2, hi=3):
    """Thick polyline (trunk/branches), highlight on the left edge."""
    for (x0, y0), (x1, y1), w in zip(pts, pts[1:], widths):
        n = max(abs(x1 - x0), abs(y1 - y0)) * 2 or 1
        for i in range(n + 1):
            x, y = round(x0 + (x1 - x0) * i / n), round(y0 + (y1 - y0) * i / n)
            for k in range(w):
                put(g, x + k - w // 2, y, hi if k == 0 and w > 1 else lv)


def bonsai():
    g = blank()
    line(g, [(20, 28), (19, 25), (17, 22), (18, 19), (21, 17), (24, 15)], [4, 3, 3, 2, 2])  # trunk
    line(g, [(18, 20), (14, 17), (11, 15)], [2, 1])                                          # left branch
    line(g, [(23, 16), (27, 13), (29, 11)], [2, 1])                                          # right branch
    line(g, [(19, 22), (20, 14), (19, 9)], [2, 1])                                           # crown
    blob(g, 11, 12, 9, 4.5)
    blob(g, 29, 9, 8, 4)
    blob(g, 19, 5, 8, 4)
    blob(g, 31, 14, 5, 2.5)
    blob(g, 20, 11, 5, 3)                                            # fills the gap between the pads
    for y in range(28, 30):                                          # moss
        for x in range(13 - (y - 28), 27 + (y - 28)):
            put(g, x, y, 3 if (x + y) % 5 else 4)
    for y, (l, r) in zip(range(30, 34), ((8, 31), (8, 31), (10, 29), (11, 28))):  # pot: rim then tapering body
        for x in range(l, r + 1):
            put(g, x, y, 4 if x < l + 3 else 3 if y < 32 or x < 14 else 2)
    for x in list(range(11, 14)) + list(range(26, 29)): put(g, x, 34, 3)         # feet
    return g


def flask():
    g = blank()
    cx = 20
    for y in (0, 2): put(g, cx + 1 - y, y, 2)                         # vapour
    put(g, cx - 2, 1, 2); put(g, cx + 3, 0, 2)
    for x in range(cx - 4, cx + 5): put(g, x, 4, 4)                   # lip
    for y in range(5, 13):                                            # neck
        put(g, cx - 3, y, 4); put(g, cx + 3, y, 3)
        for x in range(cx - 2, cx + 3): put(g, x, y, 1 if x > cx - 2 else 4 if y % 3 == 0 else 1)
    for y in range(13, 34):                                           # body widens
        hw = 3 + round((y - 13) * 13.5 / 20)
        l, r = cx - hw, cx + hw
        put(g, l, y, 4); put(g, r, y, 3)
        for x in range(l + 1, r):
            liquid = y >= 22
            lv = 1
            if liquid:
                lv = 3 if x < cx - 4 else 2
                if y == 22: lv = 4                                    # liquid surface
            elif x == l + 1:
                lv = 4                                                # glass shine
            put(g, x, y, lv)
    for x in range(cx - 17, cx + 17): put(g, x, 33, 3)                # base
    for x, y in ((14, 28), (24, 26), (19, 30), (27, 30), (16, 25), (21, 24)): put(g, x, y, 4)  # bubbles
    return g


def with_ground(g):
    """Faint hills behind and a ground line under the figure, only where the figure leaves room."""
    for x in range(COLS):
        hgt = max(0, round(1.5 + 1.2 * math.sin(x / 4.0) + .8 * math.sin(x / 1.7 + 1)))
        for y in range(ROWS - 1 - hgt, ROWS - 1):
            if g[y][x] == 0: g[y][x] = 1
        if g[ROWS - 1][x] == 0: g[ROWS - 1][x] = 2
    return g


# level -> fill:opacity, per mode; level 1 is the quiet background, 2-4 the figure
MODES = {
    "dark":  ["#1c4a7a:.22", "#b8c92b:.14", "#b8c92b:.60", "#d4e23a:.85", "#ffff00:1"],
    "light": ["#1c4a7a:.07", "#8fa012:.20", "#8fa012:.60", "#6f7d0c:.85", "#4d5a00:1"],
}
CELL, STEP = 5, 6  # 1px gap
ALT = {"bonsai": "Pixel art: um bonsai", "flask": "Pixel art: um frasco de laboratório"}

for name, fig in (("bonsai", bonsai), ("flask", flask)):
    grid = with_ground(fig())
    for mode, ramp in MODES.items():
        cells = []
        for y, row in enumerate(grid):
            for x, lv in enumerate(row):
                fill, op = ramp[lv].split(":")
                cells.append(f'<rect x="{x * STEP}" y="{y * STEP}" width="{CELL}" height="{CELL}" rx="1" fill="{fill}" fill-opacity="{op}"/>')
        w, h = COLS * STEP - 1, ROWS * STEP - 1
        svg = f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" role="img" aria-label="{ALT[name]}">' + "".join(cells) + "</svg>"
        open(f"{OUT}/pixel-{name}-{mode}.svg", "w").write(svg)
