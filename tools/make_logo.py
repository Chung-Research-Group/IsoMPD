"""Draw the IsoMPD logo as SVG files (text converted to outlines).

usage: python tools/make_logo.py [--font-bold FILE]

The mark shows a macrostate probability distribution (bars over the number of adsorbed molecules N)
and the isotherm that follows from it (curve). Needs matplotlib for the glyph outlines; the default
font is Inter Display Bold (SIL Open Font License).
"""
from __future__ import annotations

import argparse
from pathlib import Path

import numpy as np
from matplotlib.font_manager import FontProperties
from matplotlib.path import Path as MPath
from matplotlib.textpath import TextPath

ASSETS = Path(__file__).resolve().parents[1] / "docs" / "assets"
NAVY, BLUE, ORANGE, SLATE = "#12355B", "#2C69A5", "#F08A24", "#3E4C5E"
LIGHT_BLUE, PALE, WHITE = "#8FBFEA", "#DCEBFA", "#FFFFFF"
WORD_ISO, WORD_MPD = "#3B7DC4", "#E07B1F"   # contrast above 3:1 on a white and on a dark (#0d1117) page


def text_path(s, size, font, x=0.0, y=0.0):
    """SVG path data of a text string, baseline at (x, y) in SVG coordinates (y downward)."""
    tp = TextPath((0, 0), s, size=size, prop=FontProperties(fname=font))
    d, i, v, c = [], 0, tp.vertices, tp.codes
    while i < len(v):
        code = c[i]
        if code == MPath.MOVETO:
            d.append(f"M{x + v[i, 0]:.2f} {y - v[i, 1]:.2f}"); i += 1
        elif code == MPath.LINETO:
            d.append(f"L{x + v[i, 0]:.2f} {y - v[i, 1]:.2f}"); i += 1
        elif code == MPath.CURVE3:
            d.append(f"Q{x + v[i, 0]:.2f} {y - v[i, 1]:.2f} {x + v[i + 1, 0]:.2f} {y - v[i + 1, 1]:.2f}"); i += 2
        elif code == MPath.CURVE4:
            d.append(f"C{x + v[i, 0]:.2f} {y - v[i, 1]:.2f} {x + v[i + 1, 0]:.2f} {y - v[i + 1, 1]:.2f} {x + v[i + 2, 0]:.2f} {y - v[i + 2, 1]:.2f}"); i += 3
        elif code == MPath.CLOSEPOLY:
            d.append("Z"); i += 1
        else:
            i += 1
    return " ".join(d), float(tp.get_extents().x1)


def mark(x0, y0, size, outline=False):
    """The mark in a rounded square of the given size; returns SVG elements. outline=True adds a faint edge for dark pages."""
    s = size / 120.0
    P = lambda x, y: (x0 + x * s, y0 + y * s)
    out = []
    fill = NAVY
    stroke = "" if not outline else f' stroke="{LIGHT_BLUE}" stroke-opacity="0.35" stroke-width="{1.2 * s:.2f}"'
    out.append(f'<rect x="{x0:.2f}" y="{y0:.2f}" width="{size:.2f}" height="{size:.2f}" rx="{26 * s:.2f}" fill="{fill}"{stroke}/>')
    # bars: Pi(N) of a skewed distribution over the number of adsorbed molecules N, the most probable macrostate lightest
    h = np.array([0.24, 0.58, 0.92, 1.0, 0.70, 0.34])
    w, gap, base, top, left = 8.6, 3.6, 98.0, 50.0, 36.0
    for i, hi in enumerate(h):
        x, y = P(left + i * (w + gap), base - hi * (base - top))
        shade = PALE if i == int(np.argmax(h)) else LIGHT_BLUE
        out.append(f'<rect x="{x:.2f}" y="{y:.2f}" width="{w * s:.2f}" height="{hi * (base - top) * s:.2f}" rx="{2.8 * s:.2f}" fill="{shade}"/>')
    # isotherm: a saturating curve from the lower left to the upper right, above the bars
    t = np.linspace(0.0, 1.0, 80)
    q = 6.0 * t / (1.0 + 5.0 * t)                       # reaches 1 at t = 1
    pts = [P(20.0 + 78.0 * ti, 98.0 - 72.0 * qi) for ti, qi in zip(t, q)]
    d = "M" + " L".join(f"{x:.2f} {y:.2f}" for x, y in pts)
    out.append(f'<path d="{d}" fill="none" stroke="{ORANGE}" stroke-width="{6.2 * s:.2f}" stroke-linecap="round" stroke-linejoin="round"/>')
    cx, cy = pts[-1]
    out.append(f'<circle cx="{cx:.2f}" cy="{cy:.2f}" r="{6.6 * s:.2f}" fill="{ORANGE}" stroke="{fill}" stroke-width="{2.6 * s:.2f}"/>')
    return out


def lockup(bold):
    """The mark and the word IsoMPD; one version for light and dark pages."""
    size = 120.0
    iso, w_iso = text_path("Iso", 86, bold)
    mpd, w_mpd = text_path("MPD", 86, bold)
    x_text = size + 28.0
    width = x_text + w_iso + w_mpd + 14.0
    body = mark(0.0, 0.0, size, outline=True)
    body.append(f'<g transform="translate({x_text:.2f} 90)"><path d="{iso}" fill="{WORD_ISO}"/><path d="{mpd}" transform="translate({w_iso + 3.0:.2f} 0)" fill="{WORD_MPD}"/></g>')
    return svg(width, size, body, "IsoMPD")


def svg(width, height, body, title):
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {width:.1f} {height:.1f}" width="{width:.1f}" height="{height:.1f}" role="img" aria-label="{title}">\n'
            f'<title>{title}</title>\n' + "\n".join(body) + "\n</svg>\n")


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--font-bold", default="/usr/share/fonts/opentype/inter/InterDisplay-Bold.otf")
    a = ap.parse_args()
    (ASSETS / "isompd-logo.svg").write_text(lockup(a.font_bold))
    (ASSETS / "isompd-icon.svg").write_text(svg(120, 120, mark(0.0, 0.0, 120.0), "IsoMPD"))


if __name__ == "__main__":
    main()
