"""Turn a photo into ASCII art: python3 art.py photo.jpg > art.txt   (needs: pip install pillow)

Works best on one clear subject against a plain background. Each cell is compared with
the background colour of its own row, so only the subject gets inked.
Optional crop: python3 art.py photo.jpg LEFT TOP RIGHT BOTTOM
"""
import sys
from PIL import Image

COLS, ROWS = 44, 27
RAMP = " .:-=+*#%@"

img = Image.open(sys.argv[1]).convert("RGB")
if len(sys.argv) == 6:
    img = img.crop(tuple(map(int, sys.argv[2:6])))
S = 4  # samples per cell side
img = img.resize((COLS * S, ROWS * S), Image.LANCZOS)
px = img.load()

for r in range(ROWS):
    edge = [px[x, r * S + y] for y in range(S) for x in (0, 1, 2, COLS * S - 3, COLS * S - 2, COLS * S - 1)]
    bg = [sorted(p[c] for p in edge)[len(edge) // 2] for c in range(3)]
    line = ""
    for c in range(COLS):
        d = sum(
            sum(abs(px[c * S + x, r * S + y][k] - bg[k]) for k in range(3))
            for x in range(S) for y in range(S)
        ) / (S * S * 3)
        ink = max(0, min(1, (d - 22) / 75))
        line += RAMP[round(ink * (len(RAMP) - 1))]
    print(line.rstrip())
