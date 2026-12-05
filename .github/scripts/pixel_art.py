"""Draw pixel-art images (a bonsai and a flask, one SVG each) as contribution-graph-style SVGs, dark and light. Usage: pixel_art.py [outdir]"""
import math, sys

OUT = sys.argv[1] if len(sys.argv) > 1 else "assets"
# intensity 0-4, drawn on 7 rows and doubled to 14, so the figure fills the image height
BONSAI = ["000234320000000",
          "002344432023200",
          "023433343234320",
          "000000032220000",
          "000000030000000",
          "000033333330000",
          "000002222200000"]
FLASK = ["000333000",
         "000303000",
         "000303000",
         "003222300",
         "032424230",
         "324242423",
         "333333333"]
COLS, ROWS = 70, 14  # half the banner width each: the two images sit side by side
MARGIN = 6            # empty columns around the figure so it stands out from the background


def double(art):
    return ["".join(c * 2 for c in row) for row in art for _ in range(2)]


def scene(art):
    """Faint hills + ground + stars, with the (doubled) figure centred and a clear margin around it."""
    art = double(art)
    assert len(art) == ROWS and len({len(r) for r in art}) == 1, "each drawing needs 7 equal-width rows"
    w = len(art[0])
    x0 = (COLS - w) // 2
    grid = [[0] * COLS for _ in range(ROWS)]
    for x in range(COLS):
        hgt = max(0, min(5, round(2.5 + 1.8 * math.sin(x / 5.0) + 1.2 * math.sin(x / 2.3 + 1))))
        for y in range(ROWS - 1 - hgt, ROWS - 1):
            grid[y][x] = 1
        grid[ROWS - 1][x] = 1
    for x, y in ((3, 1), (9, 3), (14, 0), (56, 1), (62, 3), (67, 0)):
        grid[y][x] = 1
    for y in range(ROWS):  # clear everything around the figure, ground line included
        for x in range(x0 - MARGIN, x0 + w + MARGIN):
            grid[y][x] = 0
    for x in range(x0 - MARGIN, x0 + w + MARGIN):  # ...and put the ground back under it, a bit stronger
        grid[ROWS - 1][x] = 2
    for y, row in enumerate(art):
        for x, lv in enumerate(row):
            if lv != "0":
                grid[y][x0 + x] = int(lv)
    return grid


# level -> fill:opacity, per mode; level 1 is the quiet background, 2-4 the figure
MODES = {
    "dark":  ["#1c4a7a:.22", "#b8c92b:.14", "#b8c92b:.60", "#d4e23a:.85", "#ffff00:1"],
    "light": ["#1c4a7a:.07", "#8fa012:.20", "#8fa012:.60", "#6f7d0c:.85", "#4d5a00:1"],
}
CELL, STEP = 5, 6  # 1px gap
ALT = {"bonsai": "Pixel art: um bonsai", "flask": "Pixel art: um frasco de laboratório"}

for name, art in (("bonsai", BONSAI), ("flask", FLASK)):
    grid = scene(art)
    for mode, ramp in MODES.items():
        cells = []
        for y, row in enumerate(grid):
            for x, lv in enumerate(row):
                fill, op = ramp[lv].split(":")
                cells.append(f'<rect x="{x * STEP}" y="{y * STEP}" width="{CELL}" height="{CELL}" rx="1" fill="{fill}" fill-opacity="{op}"/>')
        w, h = COLS * STEP - 1, ROWS * STEP - 1
        svg = f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" role="img" aria-label="{ALT[name]}">' + "".join(cells) + "</svg>"
        open(f"{OUT}/pixel-{name}-{mode}.svg", "w").write(svg)
