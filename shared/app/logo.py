# /// script
# requires-python = ">=3.11"
# dependencies = ["fonttools", "brotli"]
# ///
"""Draws the logo of Grounded (design: Fred Levy, 17 Dec 2026) as SVG: uv run shared/app/logo.py shared/app/mask_inbox/web/inter.woff2 shared/app/mask_inbox/web. The word is Inter SemiBold as outlines, so no font is needed to show it."""
import pathlib, sys
from fontTools.pens.boundsPen import BoundsPen
from fontTools.pens.svgPathPen import SVGPathPen
from fontTools.pens.transformPen import TransformPen
from fontTools.ttLib import TTFont
from fontTools.varLib.instancer import instantiateVariableFont

font = TTFont(sys.argv[1]); out = pathlib.Path(sys.argv[2]); out.mkdir(parents=True, exist_ok=True)
axes = {a.axisTag: a for a in font["fvar"].axes}
font = instantiateVariableFont(font, {t: 600 if t == "wght" else a.maxValue if t == "opsz" else a.defaultValue for t, a in axes.items()})
glyphs, cmap, upm = font.getGlyphSet(), font.getBestCmap(), font["head"].unitsPerEm
def bounds(c): p = BoundsPen(glyphs); glyphs[cmap[ord(c)]].draw(p); return p.bounds
BASE, TALL, LEFT, RIGHT = 36, 32.5, 61.5, 249.5  # where Fred's word stands, on a grid where the mark is 48 x 48
k = TALL / bounds("d")[3]; word = "grounded"
wide = sum(glyphs[cmap[ord(c)]].width for c in word[:-1]) + bounds("d")[2] - bounds("g")[0]
track = (RIGHT - LEFT - wide * k) / (len(word) - 1)
pen, x = SVGPathPen(glyphs, ntos=lambda v: f"{v:.2f}".rstrip("0").rstrip(".")), LEFT - bounds("g")[0] * k
for c in word:
    glyphs[cmap[ord(c)]].draw(TransformPen(pen, (k, 0, 0, -k, x, BASE))); x += glyphs[cmap[ord(c)]].width * k + track
print(f"size {k * upm:.1f}, spacing {track / k / upm:.3f} em")
LIGHT = ["#3b5029", "#5d7c38", "#bf882c", "#8a5c30", "#402a19"]
DARK = [*LIGHT[:4], "#5e3f27"]  # the lowest layer a little lighter, or it is lost on a dark page
bars = lambda colours: "".join(f'<path fill="{c}" d="M0 {10 * i}h48v8H0z"/>' for i, c in enumerate(colours))
logo = lambda colours, ink: f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {RIGHT} 48" role="img" aria-label="Grounded">{bars(colours)}<path fill="{ink}" d="{pen.getCommands()}"/></svg>\n'
(out / "logo.svg").write_text(logo(LIGHT, "#1a1a18")); (out / "logo-dark.svg").write_text(logo(DARK, "#f7f5ef"))
(out / "mark.svg").write_text(f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 48 48">{bars(LIGHT)}</svg>\n')
tab = "".join(f'<path fill="{c}" d="M1 {1 + 3 * i}h14v2H1z"/>' for i, c in enumerate(DARK))  # for the tab of a browser: whole pixels at 16 px, or the gaps blur. Tabs can be dark too
(out / "icon.svg").write_text(f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 16 16">{tab}</svg>\n')
