"""Generates the static SVGs in assets/ in a dark and a light variant.
Run:  python scripts/build_static.py      Edit the content blocks below to update text."""
import os, math
from svgkit import Svg
from fontkit import THEMES, width, wrap

OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "assets")

def save(name, theme, svg):
    with open(os.path.join(OUT, f"{name}-{theme}.svg"), "w") as f:
        f.write(svg.render())

def para(s, x, y, text, font, size, fill, max_w, lh):
    lines = wrap(text, font, size, max_w)
    for i, ln in enumerate(lines):
        s.text(x, y + i * lh, ln, font, size, fill)
    return y + len(lines) * lh

def card_bg(s, W, H, T, r=18):
    s.raw(f'<rect x="1" y="1" width="{W-2}" height="{H-2}" rx="{r}" fill="{T["card"]}" stroke="{T["border"]}" stroke-width="1.5"/>')

def pill(s, x, y, label, T, fg=None, bg=None, size=17, font="IN5", anchor="start"):
    w = width(label, font, size) + 28
    if anchor == "end": x -= w
    s.raw(f'<rect x="{x}" y="{y}" width="{w}" height="{size+17}" rx="{(size+17)/2}" fill="{bg or T["soft"]}"/>')
    s.text(x + w / 2, y + size + 3, label, font, size, fg or T["accent"], "middle")
    return w

# ------------------------------------------------------------------ hero
def hero(t):
    T = THEMES[t]; W, H = 1200, 400
    s = Svg(W, H, "Sumit Kumar Ta — AI/ML Engineer. Natural Language Processing, Deep Learning and Full-Stack AI.")
    s.defs.append(f'<linearGradient id="ln" x1="0" x2="1"><stop offset="0" stop-color="{T["accent"]}" stop-opacity="0"/>'
                  f'<stop offset=".5" stop-color="{T["accent"]}" stop-opacity=".55"/><stop offset="1" stop-color="{T["accent2"]}" stop-opacity="0"/></linearGradient>')
    s.css.append(".w1{animation:drift 14s ease-in-out infinite alternate}.w2{animation:drift 18s ease-in-out infinite alternate-reverse}"
                 "@keyframes drift{from{transform:translateX(-60px)}to{transform:translateX(60px)}}"
                 ".dot{animation:pulse 2.4s ease-in-out infinite}@keyframes pulse{50%{opacity:.35}}")
    # soft waves
    for cls, amp, yb, op in (("w1", 22, 330, .9), ("w2", 16, 350, .6)):
        d = f"M-80 {yb} " + " ".join(f"Q {x+75} {yb-amp if (x//150)%2==0 else yb+amp} {x+150} {yb}" for x in range(-80, 1360, 150))
        s.raw(f'<path class="{cls}" d="{d}" fill="none" stroke="url(#ln)" stroke-width="2" opacity="{op}"/>')
    s.text(600, 120, "HELLO, I'M", "IN6", 18, T["muted"], "middle", extra='letter-spacing="5"')
    s.text(600, 196, "Sumit Kumar Ta", "PS6", 76, T["text"], "middle")
    s.text(600, 246, "AI/ML Engineer · NLP · Deep Learning · Full-Stack AI", "IN5", 27, T["muted"], "middle")
    lab = "Open to AI/ML roles & collaborations"
    w = width(lab, "IN5", 17) + 48
    s.raw(f'<rect x="{600-w/2}" y="276" width="{w}" height="38" rx="19" fill="{T["soft"]}"/>')
    s.raw(f'<circle class="dot" cx="{600-w/2+20}" cy="295" r="5" fill="{T["accent2"]}"/>')
    s.text(600 + 10, 301, lab, "IN5", 17, T["accent"], "middle")
    save("hero", t, s)

# ------------------------------------------------------------------ section headers
SECTIONS = [
    ("about", "About Me"), ("focus", "What I Work On"), ("building", "Currently Building"),
    ("learning", "Currently Learning"), ("stack", "Tech Stack"), ("stats", "GitHub Stats"), ("connect", "Let's Connect"),
]

def header(t, key, title):
    T = THEMES[t]; W, H = 1200, 84
    s = Svg(W, H, title)
    s.css.append(".bar{animation:grow 3s ease-in-out infinite alternate}@keyframes grow{from{opacity:.55}to{opacity:1}}")
    s.raw(f'<rect class="bar" x="0" y="20" width="6" height="40" rx="3" fill="{T["accent"]}"/>')
    s.text(26, 54, title, "PS6", 38, T["text"])
    x = 26 + width(title, "PS6", 38) + 26
    s.raw(f'<line x1="{x}" y1="41" x2="{W}" y2="41" stroke="{T["border"]}" stroke-width="1.5"/>')
    save(f"h-{key}", t, s)

# ------------------------------------------------------------------ about
ABOUT = ("I'm an AI/ML Engineer focused on natural language processing and deep learning. "
         "I work across the full model lifecycle — from the mathematics of neural networks and "
         "fine-tuning transformer models such as BioBERT, to shipping them as clean, usable products "
         "with Python, React and modern tooling.")
ABOUT2 = ("I'm driven by deep-tech innovation and love building AI-powered projects, "
          "with a growing interest in applying AI to the aerospace sector. "
          "I care about understanding systems from first principles, writing code that is "
          "reproducible and well-tested, and building AI that is genuinely useful.")
GLANCE = [
    ("ROLE", "AI/ML Engineer"),
    ("CORE FOCUS", "NLP · Deep Learning"),
    ("MODELS", "Transformers · BioBERT"),
    ("ALSO", "Full-Stack AI Products"),
    ("EXPLORING", "AI for Aerospace"),
    ("BASED IN", "Kolkata, India"),
]

def about(t):
    T = THEMES[t]; W, H = 1200, 600
    s = Svg(W, H, "About: " + ABOUT + " " + ABOUT2)
    card_bg(s, W, H, T)
    y = para(s, 48, 82, ABOUT, "IN4", 25, T["text"], 640, 40)
    y2 = para(s, 48, y + 20, ABOUT2, "IN4", 25, T["muted"], 640, 40)
    s.raw(f'<line x1="760" y1="44" x2="760" y2="{H-44}" stroke="{T["border"]}" stroke-width="1.5"/>')
    y = 82
    for k, v in GLANCE:
        s.text(800, y, k, "IN6", 14, T["faint"], extra='letter-spacing="2.5"')
        s.text(800, y + 30, v, "IN5", 23, T["text"])
        y += 76
    save("about-v2", t, s)

# ------------------------------------------------------------------ focus areas
FOCUS = [
    ("nn", "Deep Learning & Neural Networks", "Designing, training and evaluating neural networks — with a focus on understanding how and why they learn.", "PyTorch · NumPy · scikit-learn"),
    ("nlp", "Natural Language Processing", "Transformer-based language models, fine-tuning and biomedical text mining with domain models like BioBERT.", "Hugging Face Transformers · BioBERT"),
    ("web", "Full-Stack AI Products", "Turning models into real applications — interactive demos, APIs and polished web interfaces.", "React · JavaScript · Gradio · MongoDB"),
    ("sys", "Systems & Performance", "Performance-minded engineering in compiled languages, containerised and ready to deploy.", "C · C++ · Rust · Java · Docker"),
]

def icon(s, kind, x, y, T):
    a, b = T["accent"], T["accent2"]
    s.raw(f'<rect x="{x}" y="{y}" width="56" height="56" rx="14" fill="{T["soft"]}"/>')
    cx, cy = x + 28, y + 28
    if kind == "nn":
        L = [(cx-14, cy-10), (cx-14, cy+10)]; M = [(cx, cy-13), (cx, cy), (cx, cy+13)]; R = [(cx+14, cy)]
        for p in L:
            for q in M: s.raw(f'<line x1="{p[0]}" y1="{p[1]}" x2="{q[0]}" y2="{q[1]}" stroke="{a}" stroke-width="1.3" opacity=".6"/>')
        for p in M: s.raw(f'<line x1="{p[0]}" y1="{p[1]}" x2="{R[0][0]}" y2="{R[0][1]}" stroke="{a}" stroke-width="1.3" opacity=".6"/>')
        for p in L + M + R: s.raw(f'<circle cx="{p[0]}" cy="{p[1]}" r="3.6" fill="{a}"/>')
    elif kind == "nlp":
        s.raw(f'<path d="M{cx-15} {cy-12} h30 a4 4 0 0 1 4 4 v14 a4 4 0 0 1 -4 4 h-18 l-8 7 v-7 h-4 a4 4 0 0 1 -4 -4 v-14 a4 4 0 0 1 4 -4z" fill="none" stroke="{a}" stroke-width="2.2" stroke-linejoin="round"/>')
        for i, w in enumerate((20, 13)): s.raw(f'<line x1="{cx-10}" y1="{cy-4+i*8}" x2="{cx-10+w}" y2="{cy-4+i*8}" stroke="{a}" stroke-width="2.2" stroke-linecap="round"/>')
    elif kind == "web":
        s.raw(f'<rect x="{cx-17}" y="{cy-13}" width="34" height="26" rx="4" fill="none" stroke="{a}" stroke-width="2.2"/>')
        s.raw(f'<line x1="{cx-17}" y1="{cy-5}" x2="{cx+17}" y2="{cy-5}" stroke="{a}" stroke-width="2.2"/>')
        s.raw(f'<path d="M{cx-6} {cy+1} l-5 4 l5 4 M{cx+6} {cy+1} l5 4 l-5 4" fill="none" stroke="{a}" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"/>')
    else:
        s.raw(f'<rect x="{cx-11}" y="{cy-11}" width="22" height="22" rx="4" fill="none" stroke="{a}" stroke-width="2.2"/>')
        s.raw(f'<rect x="{cx-4}" y="{cy-4}" width="8" height="8" rx="1.5" fill="{a}"/>')
        for k in (-5, 5):
            for (x1, y1, x2, y2) in ((cx+k, cy-11, cx+k, cy-16), (cx+k, cy+11, cx+k, cy+16), (cx-11, cy+k, cx-16, cy+k), (cx+11, cy+k, cx+16, cy+k)):
                s.raw(f'<line x1="{x1}" y1="{y1}" x2="{x2}" y2="{y2}" stroke="{a}" stroke-width="2" stroke-linecap="round"/>')

def focus_card(t, kind, title, desc, tools):
    T = THEMES[t]; W, H = 590, 330
    s = Svg(W, H, f"{title}: {desc} Tools: {tools}")
    card_bg(s, W, H, T)
    icon(s, kind, 36, 34, T)
    s.text(36, 132, title, "PS6", 27, T["text"])
    para(s, 36, 174, desc, "IN4", 20, T["muted"], W - 72, 31)
    s.raw(f'<line x1="36" y1="{H-62}" x2="{W-36}" y2="{H-62}" stroke="{T["border"]}"/>')
    s.text(36, H - 30, tools, "IN5", 18, T["accent"])
    save(f"focus-{kind}", t, s)

# ------------------------------------------------------------------ currently building
BUILDING = [
    ("medner", "MedNER", "Fine-tuning BioBERT to recognise diseases, drugs and genes in clinical text, served through an interactive Gradio demo.", ["BioBERT", "Transformers", "Gradio"], "In Research"),
    ("transformer", "Transformer From Scratch", "A clean PyTorch re-implementation of “Attention Is All You Need”, documenting every tensor shape along the way.", ["PyTorch", "NumPy", "Attention"], "In Progress"),
    ("rustgrad", "RustGrad", "A minimal tensor and automatic-differentiation engine in Rust, with an MLP trainer benchmarked against NumPy.", ["Rust", "Autodiff", "MLP"], "Planned"),
    ("studymate", "StudyMate RAG", "A retrieval-augmented assistant that answers questions over lecture notes and research papers.", ["React", "Hugging Face", "MongoDB"], "Planned"),
]

def build_card(t, slug, name, desc, tags, status):
    T = THEMES[t]; W, H = 590, 330
    s = Svg(W, H, f"{name} ({status}): {desc}")
    s.css.append(".dot{animation:pulse 2.4s ease-in-out infinite}@keyframes pulse{50%{opacity:.3}}")
    card_bg(s, W, H, T)
    col = {"In Progress": T["accent"], "In Research": T["accent2"], "Planned": T["faint"]}[status]
    w = width(status, "IN5", 16) + 46
    s.raw(f'<rect x="36" y="34" width="{w}" height="34" rx="17" fill="none" stroke="{col}" stroke-width="1.5"/>')
    s.raw(f'<circle class="dot" cx="54" cy="51" r="4.5" fill="{col}"/>')
    s.text(66, 57, status, "IN5", 16, col)
    s.text(36, 116, name, "PS6", 29, T["text"])
    para(s, 36, 160, desc, "IN4", 20, T["muted"], W - 72, 31)
    x = 36
    for tg in tags:
        x += pill(s, x, H - 70, tg, T, fg=T["text"], bg=T["card2"], size=16) + 10
    save(f"build-{slug}", t, s)

# ------------------------------------------------------------------ currently learning
LEARNING = [
    ("Python, NumPy & scikit-learn", 1.0, "Completed"),
    ("Neural Networks From First Principles", 1.0, "Completed"),
    ("Deep Learning With PyTorch", .7, "In Progress"),
    ("Transformers & Hugging Face", .55, "In Progress"),
    ("BioBERT & Biomedical NLP", .4, "In Progress"),
    ("Model Deployment With Gradio & Docker", .3, "In Progress"),
    ("Rust for Machine Learning Systems", .12, "Up Next"),
]

def learning(t):
    T = THEMES[t]; W = 1200; rh = 64; H = 50 + rh * len(LEARNING) + 20
    s = Svg(W, H, "Currently learning: " + "; ".join(f"{a} ({c})" for a, _, c in LEARNING))
    s.css.append(".sh{opacity:0;animation:sh 3.2s ease-in-out infinite}@keyframes sh{from{transform:translateX(-80px);opacity:0}30%{opacity:.5}to{transform:translateX(420px);opacity:0}}")
    card_bg(s, W, H, T)
    y = 50
    for i, (topic, p, st) in enumerate(LEARNING):
        cy = y + i * rh
        s.text(48, cy + 30, topic, "IN5", 22, T["text"])
        bx, bw = 620, 380
        s.raw(f'<rect x="{bx}" y="{cy+20}" width="{bw}" height="8" rx="4" fill="{T["track"]}"/>')
        s.defs.append(f'<clipPath id="c{i}"><rect x="{bx}" y="{cy+20}" width="{bw*p:.0f}" height="8" rx="4"/></clipPath>')
        col = T["accent2"] if p >= 1 else (T["accent"] if p >= .2 else T["faint"])
        s.raw(f'<g clip-path="url(#c{i})"><rect x="{bx}" y="{cy+20}" width="{bw*p:.0f}" height="8" fill="{col}"/>')
        if 0 < p < 1:
            s.raw(f'<rect class="sh" style="animation-delay:{i*.4:.1f}s" x="{bx}" y="{cy+20}" width="60" height="8" fill="#fff"/>')
        s.raw('</g>')
        s.text(W - 48, cy + 30, st, "IN5", 19, col, "end")
        if i < len(LEARNING) - 1:
            s.raw(f'<line x1="48" y1="{cy+rh-4}" x2="{W-48}" y2="{cy+rh-4}" stroke="{T["border"]}" stroke-opacity=".6"/>')
    save("learning", t, s)

# ------------------------------------------------------------------ quote (text kept exactly)
def quote(t):
    T = THEMES[t]; W, H = 1200, 170
    q = "“What I cannot create, I do not understand.”"
    s = Svg(W, H, q + " — Richard Feynman")
    s.text(600, 62, "“", "PS6", 60, T["accent"], "middle")
    s.text(600, 100, q, "IN5", 30, T["text"], "middle", extra='font-style="italic"')
    s.text(600, 144, "— Richard Feynman", "IN4", 20, T["muted"], "middle")
    save("quote", t, s)

if __name__ == "__main__":
    for f in os.listdir(OUT):
        if f.endswith(".svg"): os.remove(os.path.join(OUT, f))
    for t in THEMES:
        hero(t); about(t); learning(t); quote(t)
        for k, ti in SECTIONS: header(t, k, ti)
        for f in FOCUS: focus_card(t, *f)
        for b in BUILDING: build_card(t, *b)
    print(sorted(os.listdir(OUT)))
