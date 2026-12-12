"""Generate the abstract background motifs used by the project pages (assets/img/motifs/*.svg).

The motifs are decorative only: they do not depict any model, dataset, place or result.
Run from anywhere:  python tools/build_motifs.py
"""
import math
from pathlib import Path

import numpy as np

OUT = Path(__file__).resolve().parent.parent / "assets/img/motifs"


def svg(w, h, body):
    return f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" fill="none">{body}</svg>\n'


def orbits():
    """Tilted concentric ellipses with two marks, for ORBIT-Mamba's dark hero."""
    els = []
    for i, (rx, ry) in enumerate([(150, 52), (240, 86), (335, 122), (430, 158), (530, 196)]):
        op = .5 - i * .07
        els.append(f'<ellipse cx="0" cy="0" rx="{rx}" ry="{ry}" stroke="#8fa8c2" stroke-opacity="{op:.2f}" stroke-width="1"/>')
    marks = []
    for rx, ry, t in [(240, 86, 2.25), (430, 158, 5.4)]:
        x, y = rx * math.cos(t), ry * math.sin(t)
        marks.append(f'<circle cx="{x:.1f}" cy="{y:.1f}" r="4" fill="#c29b71"/><circle cx="{x:.1f}" cy="{y:.1f}" r="10" stroke="#c29b71" stroke-opacity=".45"/>')
    return svg(1200, 600, f'<g transform="translate(760 300) rotate(-16)">{"".join(els)}{"".join(marks)}<circle r="3" fill="#8fa8c2" fill-opacity=".6"/></g>')


def graticule():
    """An abstract globe graticule (not a map) for the JSTARS page."""
    R, parts = 260, []
    parts.append(f'<circle r="{R}" stroke="#356e80" stroke-opacity=".55"/>')
    for lon in range(15, 90, 15):
        rx = R * math.sin(math.radians(lon))
        parts.append(f'<ellipse rx="{rx:.1f}" ry="{R}" stroke="#356e80" stroke-opacity=".28"/>')
    parts.append(f'<line x1="0" y1="{-R}" x2="0" y2="{R}" stroke="#356e80" stroke-opacity=".28"/>')
    for lat in range(-60, 90, 30):
        y, r = R * math.sin(math.radians(lat)), R * math.cos(math.radians(lat))
        parts.append(f'<ellipse cy="{y:.1f}" rx="{r:.1f}" ry="{r * .22:.1f}" stroke="#356e80" stroke-opacity=".28"/>')
    return svg(640, 640, f'<g transform="translate(320 320) rotate(-18)">{"".join(parts)}</g>')


def contours():
    """Smooth synthetic terrain contours for the multi-hazard page (no real place)."""
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    y, x = np.mgrid[0:1:220j, 0:1.6:350j]
    z = (1.1 * np.exp(-((x - .55) ** 2 + (y - .45) ** 2) / .06) + .8 * np.exp(-((x - 1.15) ** 2 + (y - .62) ** 2) / .045)
         + .35 * np.exp(-((x - .95) ** 2 + (y - .15) ** 2) / .03) + .06 * np.sin(7 * x + 3 * y) + .05 * np.cos(9 * y - 4 * x))
    cs = plt.contour(x, y, z, levels=np.linspace(.12, 1.05, 13))
    paths = []
    for i, segs in enumerate(cs.allsegs):
        for seg in segs:
            if len(seg) < 8:
                continue
            d = "M" + " L".join(f"{px * 1000:.1f} {py * 1000:.1f}" for px, py in seg[::2])
            w = 1.3 if i % 4 == 0 else .8
            paths.append(f'<path d="{d}" stroke="#8a7a5c" stroke-opacity="{.55 if i % 4 == 0 else .32}" stroke-width="{w}"/>')
    plt.close("all")
    return svg(1600, 1000, "".join(paths))


def lattice():
    """A regular sampling lattice with a few ringed points, for the active-auditing page."""
    parts, rng = [], np.random.default_rng(3)
    cols, rows, s = 80, 7, 22
    picked = set(map(tuple, rng.choice(cols * rows, 22, replace=False).reshape(-1, 1)))
    for r in range(rows):
        for c in range(cols):
            x, y = 11 + c * s, 11 + r * s
            parts.append(f'<circle cx="{x}" cy="{y}" r="1.6" fill="#716a84" fill-opacity=".45"/>')
            if (r * cols + c,) in picked:
                parts.append(f'<circle cx="{x}" cy="{y}" r="6" stroke="#5b5470" stroke-width="1.2"/>')
    return svg(cols * s, rows * s, "".join(parts))


if __name__ == "__main__":
    OUT.mkdir(parents=True, exist_ok=True)
    for name, fn in [("orbits", orbits), ("graticule", graticule), ("contours", contours), ("lattice", lattice)]:
        text = fn()
        assert text.startswith("<svg") and len(text) < 200_000, name
        (OUT / f"{name}.svg").write_text(text, encoding="utf-8")
        print(name, len(text))
