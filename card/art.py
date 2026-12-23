"""Turn a photo into character art.   (needs: pip install pillow)

    python3 art.py photo.jpg > art.txt
    python3 art.py photo.jpg LEFT TOP RIGHT BOTTOM > art.txt     crop first, in pixels

Works best on one clear subject against a plain background. Each cell is compared with the
background colour of its own row, so the background stays empty. The subject is then shaded by its own light and dark areas.
"""
import sys
from PIL import Image

COLS = 78          # more columns = more detail, smaller characters
RATIO = 1.12 / 0.602  # height of a character cell divided by its width
RAMP = " .:-=+*#%@"
FLOOR, CEIL = 29, 60  # differences below FLOOR are background, above CEIL are solid

img = Image.open(sys.argv[1]).convert("RGB")
if len(sys.argv) == 6:
    img = img.crop(tuple(map(int, sys.argv[2:6])))
rows = round(COLS * img.height / img.width / RATIO)
S = 3  # samples per cell side
img = img.resize((COLS * S, rows * S), Image.LANCZOS)
px = img.load()
W = COLS * S


def background(r):
    """Straight blend from the left edge colour to the right edge colour of this row."""
    def mid(xs):
        ps = [px[x, r * S + y] for y in range(S) for x in xs]
        return [sorted(p[k] for p in ps)[len(ps) // 2] for k in range(3)]
    return mid(range(5)), mid(range(W - 5, W))


grid = []
for r in range(rows):
    a, b = background(r)
    line = []
    for c in range(COLS):
        t = c / (COLS - 1)
        diff = light = 0
        for y in range(S):
            for x in range(S):
                p = px[c * S + x, r * S + y]
                diff += sum(abs(p[k] - a[k] * (1 - t) - b[k] * t) for k in range(3)) / 3
                light += p[0] * 0.3 + p[1] * 0.59 + p[2] * 0.11
        ink = (diff / S / S - FLOOR) / (CEIL - FLOOR)
        line.append((max(0, min(1, ink)), light / S / S))
    grid.append(line)

# stretch the subject's own tones over the whole ramp
tones = sorted(l for line in grid for ink, l in line if ink > 0.5)
lo, hi = tones[len(tones) // 20], tones[-len(tones) // 20]
for r, line in enumerate(grid):
    out = ""
    for c, (ink, l) in enumerate(line):
        near = [grid[y][x][0] for y in range(max(0, r - 1), min(rows, r + 2))
                for x in range(max(0, c - 2), min(COLS, c + 3))]
        if sum(near) / len(near) < 0.13:  # drop stray specks
            ink = 0
        tone = max(0, min(1, (l - lo) / (hi - lo)))
        out += RAMP[round(ink * (0.55 + 0.45 * tone) * (len(RAMP) - 1))]
    print(out.rstrip())
