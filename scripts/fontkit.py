"""Tiny helper: embed subsetted web fonts inside SVGs so GitHub renders our typography.

GitHub serves README images in a sandbox that blocks external font requests, so every
SVG here carries its own base64 @font-face (subset to just the glyphs it uses).
Fonts: Unbounded, JetBrains Mono, Space Grotesk - all SIL Open Font License 1.1.
"""
import base64, io, os
from functools import lru_cache
from fontTools.ttLib import TTFont
from fontTools import subset

HERE = os.path.dirname(os.path.abspath(__file__))
FONT_DIR = os.path.join(HERE, "..", "assets", "fonts")

FAMILIES = {
    # css family name      file
    "UB8": "unbounded-800.woff2",
    "UB5": "unbounded-500.woff2",
    "JB4": "jbmono-400.woff2",
    "JB7": "jbmono-700.woff2",
    "SG5": "grotesk-500.woff2",
    "SG7": "grotesk-700.woff2",
}

PALETTE = dict(
    bg0="#05070F", bg1="#0A0F1E", panel="#0D1326", border="#1C2747",
    cyan="#22D3EE", violet="#A78BFA", pink="#F472B6", green="#34D399",
    amber="#FBBF24", text="#E6EDF3", muted="#8B98B8", dim="#4B5878",
)


@lru_cache(maxsize=None)
def _font(key):
    return TTFont(os.path.join(FONT_DIR, FAMILIES[key]))


def width(text, key, size):
    """Approximate rendered width of text in px."""
    f = _font(key)
    cmap = f.getBestCmap(); hmtx = f["hmtx"]; upm = f["head"].unitsPerEm
    w = 0
    for ch in text:
        g = cmap.get(ord(ch))
        w += hmtx[g][0] if g else upm * 0.6
    return w * size / upm


def wrap(text, key, size, max_w):
    words, lines, cur = text.split(), [], ""
    for wd in words:
        t = (cur + " " + wd).strip()
        if width(t, key, size) <= max_w or not cur:
            cur = t
        else:
            lines.append(cur); cur = wd
    if cur:
        lines.append(cur)
    return lines


def font_face(usage):
    """usage: dict key -> string of all text rendered in that font. Returns <style> css."""
    css = []
    for key, text in usage.items():
        f = TTFont(os.path.join(FONT_DIR, FAMILIES[key]))
        opts = subset.Options(); opts.flavor = "woff2"; opts.layout_features = ["kern"]
        s = subset.Subsetter(opts); s.populate(text="".join(sorted(set(text) | {" "}))); s.subset(f)
        buf = io.BytesIO(); f.flavor = "woff2"; f.save(buf)
        b64 = base64.b64encode(buf.getvalue()).decode()
        css.append(f"@font-face{{font-family:'{key}';src:url(data:font/woff2;base64,{b64}) format('woff2');}}")
    return "\n".join(css)


def esc(s):
    return (s.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;"))
