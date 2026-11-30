"""Minimal SVG builder that tracks which glyphs each embedded font needs."""
from fontkit import font_face, esc, PALETTE as P

class Svg:
    def __init__(self, w, h, title=""):
        self.w, self.h, self.title = w, h, title
        self.defs, self.body, self.css = [], [], []
        self.usage = {}

    def use(self, font, text):
        self.usage[font] = self.usage.get(font, "") + text

    def text(self, x, y, s, font="JB4", size=14, fill=P["text"], anchor="start", cls="", extra=""):
        self.use(font, s)
        c = f' class="{cls}"' if cls else ""
        self.body.append(
            f'<text x="{x}" y="{y}" font-family="{font}" font-size="{size}" fill="{fill}" '
            f'text-anchor="{anchor}"{c} {extra}>{esc(s)}</text>')

    def raw(self, s):
        self.body.append(s)

    def render(self):
        style = font_face(self.usage) + "\n" + "\n".join(self.css)
        return (f'<svg xmlns="http://www.w3.org/2000/svg" width="{self.w}" height="{self.h}" '
                f'viewBox="0 0 {self.w} {self.h}" role="img" aria-label="{esc(self.title)}">\n'
                f'<title>{esc(self.title)}</title>\n<style>\n{style}\n</style>\n'
                f'<defs>{"".join(self.defs)}</defs>\n' + "\n".join(self.body) + "\n</svg>\n")
