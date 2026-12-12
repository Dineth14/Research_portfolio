"""Rebuild the web images in assets/ from the research source folders.

Not part of the deployed site (see .github/workflows/pages.yml).
Usage:  python tools/build_assets.py "E:/Portfolio/MY Publications"
Needs Pillow and numpy. Only reads figures that are already public
(arXiv papers and the public MambaRefine-CD / Mamba-Segmentation repos).
"""
import sys
from pathlib import Path
from PIL import Image

SRC = Path(sys.argv[1])
SITE = Path(__file__).resolve().parent.parent
OUT = SITE / "assets" / "img"
MR = SRC / "MERCON_2026/MambaRefine-CD/figures"
MS = SRC / "Mamba-Segmentation/Mamba-Segmentation"
POTSDAM = MS / "Qualitative Analysis/ISPR-Postdam"


def save(im, path, width=None, lossless=False, q=82):
    path = OUT / path
    path.parent.mkdir(parents=True, exist_ok=True)
    im = im.convert("RGB")
    if width and im.width > width:
        im = im.resize((width, round(im.height * width / im.width)), Image.LANCZOS)
    im.save(path, "WEBP", lossless=lossless, quality=q, method=6)
    return im.size


sizes = {}

# Profile photo: keep the original aspect ratio (no square crop).
sizes["profile"] = save(Image.open(SITE / "images/Profile.JPG"), "profile.webp", 360)

# MambaRefine-CD: paper figures (arXiv 2607.04403, Fig. 1 and Fig. 2).
for w in (1600, 800):
    sizes[f"mr-arch-{w}"] = save(Image.open(MR / "Architecture.png"), f"mambarefine/architecture-{w}.webp", w)
sizes["mr-dsifn"] = save(Image.open(MR / "qualitative_dsifn_final.png"), "mambarefine/qualitative-dsifn.webp", 1600)
sizes["mr-whu"] = save(Image.open(MR / "qualitative_whu_refined.png"), "mambarefine/qualitative-whu.webp", 1600)

# Slice the 4x7 qualitative grids into panels for the interactive viewer.
# Grid boxes measured from the source PNGs (white gutters between panels).
GRIDS = {
    "dsifn": (MR / "qualitative_dsifn_final.png",
              [(196, 753), (778, 1335), (1360, 1917), (1943, 2499)],
              [(19, 576), (599, 1156), (1179, 1736), (1759, 2316), (2339, 2896), (2919, 3476), (3498, 4055)]),
    "whu": (MR / "qualitative_whu_refined.png",
            [(102, 380), (393, 671), (684, 962), (975, 1253)],
            [(14, 293), (304, 583), (594, 873), (884, 1163), (1174, 1453), (1464, 1743), (1754, 2033)]),
}
COLS = ["t1", "t2", "gt", "baseline", "ours", "error", "boundary"]
for name, (path, rows, cols) in GRIDS.items():
    fig = Image.open(path).convert("RGB")
    for r, (y0, y1) in enumerate(rows, 1):
        for key, (x0, x1) in zip(COLS, cols):
            panel = fig.crop((x0, y0, x1, y1))
            mask = key in ("gt", "baseline", "ours", "error")
            save(panel, f"mambarefine/viewer/{name}-{r}-{key}.webp", 560, lossless=mask)

# Visual SSM benchmark (IGARSS 2026): pipeline figure and Potsdam predictions.
arch = Image.open(MS / "IGARSS 2026/Architecture.png")
for w in (2400, 1200):
    sizes[f"ssm-arch-{w}"] = save(arch, f"ssm-benchmark/pipeline-{w}.webp", w)
sizes["ssm-loveda"] = save(Image.open(MS / "IGARSS 2026/loveda_qualitative_detailed_enhanced.png"),
                           "ssm-benchmark/qualitative-loveda.webp", 1400)
sizes["ssm-potsdam"] = save(Image.open(MS / "IGARSS 2026/potsdam_qualitative_detailed_enhanced.png"),
                            "ssm-benchmark/qualitative-potsdam.webp", 1400)

MODELS = ["vmamba/tiny", "vmamba/small", "vmamba/base",
          "mambavision/tiny", "mambavision/tiny2", "mambavision/small", "mambavision/base",
          "mambavision/large", "mambavision/large2",
          "spatialmamba/tiny", "spatialmamba/small", "spatialmamba/base"]
SAMPLES = sorted(p.stem for p in (POTSDAM / "Image").glob("*.png"))
for s in SAMPLES:
    save(Image.open(POTSDAM / "Image" / f"{s}.png"), f"ssm-benchmark/potsdam/{s}/image.webp", q=85)
    save(Image.open(POTSDAM / "Mask" / f"{s}_mask.png"), f"ssm-benchmark/potsdam/{s}/gt.webp", lossless=True)
    for m in MODELS:
        save(Image.open(POTSDAM / "colorize_predictions" / m / f"{s}.png"),
             f"ssm-benchmark/potsdam/{s}/{m.replace('/', '-')}.webp", lossless=True)

# Publication thumbnails: 2x2 mosaics of real panels from the papers.
def mosaic(paths, out, cell=240, gap=4):
    im = Image.new("RGB", (cell * 2 + gap, cell * 2 + gap), "white")
    for i, p in enumerate(paths):
        im.paste(Image.open(p).convert("RGB").resize((cell, cell), Image.LANCZOS),
                 ((i % 2) * (cell + gap), (i // 2) * (cell + gap)))
    return save(im, out, q=85)

V = OUT / "mambarefine/viewer"
sizes["thumb-mr"] = mosaic([V / "dsifn-2-t1.webp", V / "dsifn-2-t2.webp", V / "dsifn-2-gt.webp", V / "dsifn-2-ours.webp"],
                           "thumbs/mambarefine-cd.webp")
P = OUT / "ssm-benchmark/potsdam/sample_03_3_12"
sizes["thumb-ssm"] = mosaic([P / "image.webp", P / "gt.webp", P / "vmamba-small.webp", P / "spatialmamba-base.webp"],
                            "thumbs/ssm-benchmark.webp")

print("samples:", SAMPLES)
for k, v in sizes.items():
    print(k, v)

# Open Graph cards (1200x630) built from the figures above.
from PIL import ImageDraw, ImageFont
FONTS = Path("C:/Windows/Fonts")
def font(name, size):
    try:
        return ImageFont.truetype(str(FONTS / name), size)
    except OSError:
        return ImageFont.load_default()

def og_card(title_lines, sub, picture, out, accent="#1d5c96"):
    W, H = 1200, 630
    card = Image.new("RGB", (W, H), "#fafaf7")
    d = ImageDraw.Draw(card)
    d.rectangle((0, 0, 14, H), fill=accent)
    pic = Image.open(picture).convert("RGB")
    y = 80
    for line in title_lines:
        d.text((70, y), line, font=font("georgiab.ttf", 50), fill="#1f2328"); y += 64
    y += 16
    for line in sub:
        d.text((70, y), line, font=font("segoeui.ttf", 27), fill="#474d55"); y += 38
    pic.thumbnail((430, 430), Image.LANCZOS)
    card.paste(pic, (W - pic.width - 70, (H - pic.height) // 2))
    d.rectangle((W - pic.width - 71, (H - pic.height) // 2 - 1, W - 70, (H + pic.height) // 2), outline="#dcdbd4")
    path = SITE / "assets" / "og" / out
    path.parent.mkdir(parents=True, exist_ok=True)
    card.save(path, optimize=True)

og_card(["Dineth Tharuka Perera"],
        ["Undergraduate Researcher", "Electrical and Electronic Engineering", "University of Peradeniya, Sri Lanka"],
        OUT / "thumbs/ssm-benchmark.webp", "home.png")
og_card(["MambaRefine-CD"],
        ["MambaVision with Region-Boundary", "Temporal Refinement", "", "MERCon 2026"],
        OUT / "thumbs/mambarefine-cd.webp", "mambarefine-cd.png")
og_card(["Visual state-space", "backbones, controlled"],
        ["Domain-shift and boundary analysis for", "remote-sensing segmentation", "", "IGARSS 2026"],
        OUT / "thumbs/ssm-benchmark.webp", "ssm-benchmark.png")
