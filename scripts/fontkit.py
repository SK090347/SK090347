"""Tiny helper: embed subsetted web fonts inside SVGs so GitHub renders our typography.

GitHub serves README images in a sandbox that blocks external font requests, so every
SVG here carries its own base64 @font-face (subset to just the glyphs it uses).
Fonts: Poppins and Inter - SIL Open Font License 1.1.
"""
import base64, io, os
from functools import lru_cache
from fontTools.ttLib import TTFont
from fontTools import subset

HERE = os.path.dirname(os.path.abspath(__file__))
FONT_DIR = os.path.join(HERE, "..", "assets", "fonts")

FAMILIES = {
    "PS6": "poppins-600.woff2",   # headings
    "PS5": "poppins-500.woff2",
    "IN4": "inter-400.woff2",     # body
    "IN5": "inter-500.woff2",
    "IN6": "inter-600.woff2",
}

THEMES = {
    "dark": dict(bg="#0D1117", card="#161B22", card2="#1C2230", border="#30363D", text="#E6EDF3",
                 muted="#9198A1", faint="#6E7681", accent="#818CF8", accent2="#5EEAD4", soft="#1E2140",
                 track="#21262D", heat=["#161B22", "#2E3266", "#4C51A8", "#6E73E0", "#A5B4FC"]),
    "light": dict(bg="#FFFFFF", card="#F6F8FA", card2="#EEF1F5", border="#D0D7DE", text="#1F2328",
                  muted="#59636E", faint="#818B98", accent="#4F46E5", accent2="#0D9488", soft="#EEF0FF",
                  track="#E4E8EE", heat=["#EFF2F5", "#C7D2FE", "#A5B4FC", "#6366F1", "#4338CA"]),
}
PALETTE = THEMES["dark"]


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
