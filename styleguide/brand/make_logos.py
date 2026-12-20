#!/usr/bin/env python3
"""ロゴのダウンロード用ファイルを作る（シンボル単体・シンボル＋Neutuft）。文字はアウトライン化する。"""
import re
from pathlib import Path
from fontTools.ttLib import TTFont
from fontTools.pens.svgPathPen import SVGPathPen
from fontTools.pens.transformPen import TransformPen

ROOT = Path(__file__).resolve().parents[2]
OUT = Path(__file__).parent / "logos"
OUT.mkdir(exist_ok=True)
sym = (ROOT / "design-system/logos/neutuft-symbol-ink.svg").read_text()
D = re.search(r'd="([^"]+)"', sym).group(1)
TR = re.search(r'transform="([^"]+)"', sym).group(1)
font = TTFont(ROOT / "www/public/ds/fonts/EBGaramond-Medium.woff2") if (ROOT / "www/public/ds/fonts/EBGaramond-Medium.woff2").exists() else TTFont("/home/user/wwwb/www/public/ds/fonts/EBGaramond-Medium.woff2")
upm = font["head"].unitsPerEm
hhea = font["hhea"]
cmap = font.getBestCmap(); gs = font.getGlyphSet(); hmtx = font["hmtx"]

def text_path(txt, size, x0, baseline, tracking=0.04):
    s = size / upm; pen = SVGPathPen(gs); x = x0
    for ch in txt:
        g = cmap[ord(ch)]
        tp = TransformPen(pen, (s, 0, 0, -s, x, baseline))
        gs[g].draw(tp)
        x += hmtx[g][0] * s + tracking * size
    return pen.getCommands(), x - tracking * size

COLORS = {"ink": "#42443F", "white": "#FFFFFF"}
# サイトのロゴと同じ比率：シンボル 24、すき間 12、文字 16（EB Garamond 500, 字間 .04em）
U = 10  # 倍率
for name, col in COLORS.items():
    # シンボル単体
    (OUT / f"neutuft-symbol-{name}.svg").write_text(
        f'<svg xmlns="http://www.w3.org/2000/svg" width="612" height="612" viewBox="0 0 612 612"><path fill="{col}" fill-rule="evenodd" d="{D}" transform="{TR}"/></svg>\n')
    # シンボル＋Neutuft（横組み）
    size = 16 * U; h = 24 * U
    asc, desc = hhea.ascent, -hhea.descent
    line = (asc + desc) / upm * size
    baseline = (h - line) / 2 + asc / upm * size
    d, xend = text_path("Neutuft", size, 24 * U + 12 * U, baseline)
    w = round(xend + 0.04 * h)
    sc = h / 612
    (OUT / f"neutuft-logo-{name}.svg").write_text(
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}">'
        f'<g transform="scale({sc:.6f})"><path fill="{col}" fill-rule="evenodd" d="{D}" transform="{TR}"/></g>'
        f'<path fill="{col}" d="{d}"/></svg>\n')
print(sorted(p.name for p in OUT.iterdir()))
