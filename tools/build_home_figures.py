"""Build the hero mosaic, the homepage publication grids and the larger portrait.

All inputs are released paper panels already in assets/img (plus images/Profile.JPG).
Run from anywhere:  python tools/build_home_figures.py
"""
import glob
import random
from pathlib import Path

from PIL import Image, ImageDraw, ImageEnhance

SITE = Path(__file__).resolve().parent.parent
IMG = SITE / "assets/img"
V = IMG / "mambarefine/viewer"
P = IMG / "ssm-benchmark/potsdam"


def mosaic():
    """DSIFN/WHU bi-temporal tiles and Potsdam crops, pixelated into a washed-out cell grid."""
    tiles = sorted(glob.glob(str(V / "*-t[12].webp"))) + sorted(glob.glob(str(P / "*/image.webp")))
    random.seed(7)
    random.shuffle(tiles)
    T, COLS, ROWS, CELL, GAP = 240, 8, 3, 30, 3
    src = Image.new("RGB", (T * COLS, T * ROWS), "white")
    for i in range(COLS * ROWS):
        im = Image.open(tiles[i % len(tiles)]).convert("RGB").resize((T, T), Image.LANCZOS)
        src.paste(im, ((i % COLS) * T, (i // COLS) * T))
    small = ImageEnhance.Color(src).enhance(1.9).resize((src.width // CELL, src.height // CELL), Image.BOX)
    out = Image.new("RGB", src.size, "white")
    d = ImageDraw.Draw(out)
    for y in range(small.height):
        for x in range(small.width):
            c = tuple(int(v * .7 + 255 * .3) for v in small.getpixel((x, y)))
            d.rectangle([x * CELL + GAP, y * CELL + GAP, x * CELL + CELL - 1, y * CELL + CELL - 1], fill=c)
    out.save(IMG / "mosaic.webp", quality=82, method=6)
    assert out.size == (1920, 720)


def grid(rows, out, cell=300, gap=6):
    cols = len(rows[0])
    canvas = Image.new("RGB", (cols * cell + (cols - 1) * gap, len(rows) * cell + (len(rows) - 1) * gap), "white")
    for r, row in enumerate(rows):
        for c, path in enumerate(row):
            # label maps stay crisp; photographs are resampled smoothly
            resample = Image.LANCZOS if path.name.startswith(("image", "whu", "dsifn")) and "boundary" not in path.name else Image.NEAREST
            canvas.paste(Image.open(path).convert("RGB").resize((cell, cell), resample), (c * (cell + gap), r * (cell + gap)))
    canvas.save(IMG / "thumbs" / out, quality=86, method=6)


if __name__ == "__main__":
    mosaic()
    grid([[V / "whu-3-t1.webp", V / "whu-3-t2.webp", V / "whu-3-boundary.webp"],
          [V / "dsifn-2-t1.webp", V / "dsifn-2-t2.webp", V / "dsifn-2-boundary.webp"]], "mambarefine-cd-grid.webp")
    grid([[P / "sample_03_3_12/image.webp", P / "sample_03_3_12/gt.webp", P / "sample_03_3_12/vmamba-small.webp"],
          [P / "sample_05_6_15/image.webp", P / "sample_05_6_15/gt.webp", P / "sample_05_6_15/vmamba-small.webp"]], "ssm-benchmark-grid.webp")
    im = Image.open(SITE / "images/Profile.JPG").convert("RGB")
    im.resize((520, round(520 * im.height / im.width)), Image.LANCZOS).save(IMG / "profile-520.webp", quality=84, method=6)
    print("ok")
