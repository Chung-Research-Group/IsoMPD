"""Draw the IsoMPD logo as SVG files (text converted to outlines).

usage: python docs/logo/make_logo.py [--font-bold FILE] [--font-regular FILE]

The mark shows a macrostate probability distribution (bars over the number of adsorbed molecules N)
and the isotherm that follows from it (curve). Needs matplotlib for the glyph outlines; the default
fonts are Inter Display Bold and Inter Medium (SIL Open Font License).
"""
from __future__ import annotations

import argparse
from pathlib import Path

import numpy as np
from matplotlib.font_manager import FontProperties
from matplotlib.path import Path as MPath
from matplotlib.textpath import TextPath

HERE = Path(__file__).resolve().parent
NAVY, BLUE, ORANGE, SLATE = "#12355B", "#2C69A5", "#F08A24", "#3E4C5E"
LIGHT_BLUE, PALE, WHITE = "#8FBFEA", "#DCEBFA", "#FFFFFF"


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


def mark(x0, y0, size, dark_background=False):
    """The mark in a rounded square of the given size; returns SVG elements."""
    s = size / 120.0
    P = lambda x, y: (x0 + x * s, y0 + y * s)
    out = []
    fill = NAVY if not dark_background else "#0E2A47"
    stroke = "" if not dark_background else f' stroke="{LIGHT_BLUE}" stroke-opacity="0.35" stroke-width="{1.2 * s:.2f}"'
    out.append(f'<rect x="{x0:.2f}" y="{y0:.2f}" width="{size:.2f}" height="{size:.2f}" rx="{26 * s:.2f}" fill="{fill}"{stroke}/>')
    # bars: Pi(N) of a binomial-like distribution
    h = np.array([0.20, 0.42, 0.70, 0.92, 1.0, 0.84, 0.56, 0.28])
    n, w, gap, base, top = len(h), 7.0, 3.4, 98.0, 47.0
    left = 65.0 - (n * w + (n - 1) * gap) / 2.0
    for i, hi in enumerate(h):
        x, y = P(left + i * (w + gap), base - hi * (base - top))
        shade = PALE if i == int(np.argmax(h)) else LIGHT_BLUE
        out.append(f'<rect x="{x:.2f}" y="{y:.2f}" width="{w * s:.2f}" height="{hi * (base - top) * s:.2f}" rx="{2.2 * s:.2f}" fill="{shade}"/>')
    # isotherm: a saturating curve from the lower left to the upper right, drawn over the bars
    t = np.linspace(0.0, 1.0, 60)
    q = 6.0 * t / (1.0 + 5.0 * t)                       # reaches 1 at t = 1
    pts = [P(15.0 + 89.0 * ti, 98.0 - 77.0 * qi) for ti, qi in zip(t, q)]
    d = "M" + " L".join(f"{x:.2f} {y:.2f}" for x, y in pts)
    out.append(f'<path d="{d}" fill="none" stroke="{fill}" stroke-width="{10.5 * s:.2f}" stroke-linecap="round" stroke-linejoin="round"/>')
    out.append(f'<path d="{d}" fill="none" stroke="{ORANGE}" stroke-width="{5.2 * s:.2f}" stroke-linecap="round" stroke-linejoin="round"/>')
    cx, cy = pts[-1]
    out.append(f'<circle cx="{cx:.2f}" cy="{cy:.2f}" r="{6.3 * s:.2f}" fill="{ORANGE}" stroke="{fill}" stroke-width="{2.6 * s:.2f}"/>')
    return out


def lockup(bold, regular, dark):
    size = 120.0
    iso, w_iso = text_path("Iso", 86, bold)
    mpd, w_mpd = text_path("MPD", 86, bold)
    x_text = size + 30.0
    tag, w_tag = text_path("isotherms from predicted macrostate probability distributions", 15.2, regular)
    width = x_text + max(w_iso + w_mpd + 2.0, w_tag + 3.0) + 10.0
    ink, accent, sub = (NAVY, BLUE, SLATE) if not dark else (WHITE, LIGHT_BLUE, "#C5CED8")
    body = mark(0.0, 0.0, size, dark)
    body.append(f'<g transform="translate({x_text:.2f} 84)"><path d="{iso}" fill="{ink}"/><path d="{mpd}" transform="translate({w_iso + 2.0:.2f} 0)" fill="{accent}"/></g>')
    body.append(f'<path d="{tag}" transform="translate({x_text + 3.0:.2f} 113)" fill="{sub}"/>')
    return svg(width, size, body, "IsoMPD")


def svg(width, height, body, title):
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {width:.1f} {height:.1f}" width="{width:.1f}" height="{height:.1f}" role="img" aria-label="{title}">\n'
            f'<title>{title}</title>\n' + "\n".join(body) + "\n</svg>\n")


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--font-bold", default="/usr/share/fonts/opentype/inter/InterDisplay-Bold.otf")
    ap.add_argument("--font-regular", default="/usr/share/fonts/opentype/inter/Inter-Medium.otf")
    a = ap.parse_args()
    (HERE / "isompd_logo.svg").write_text(lockup(a.font_bold, a.font_regular, dark=False))
    (HERE / "isompd_logo_dark.svg").write_text(lockup(a.font_bold, a.font_regular, dark=True))
    (HERE / "isompd_icon.svg").write_text(svg(120, 120, mark(0.0, 0.0, 120.0), "IsoMPD"))


if __name__ == "__main__":
    main()
