"""Generates the static, hand-designed SVGs in assets/ (hero, section headers,
project cards, training log). Run:  python scripts/build_static.py
Edit the data blocks below to update content."""
import os, random
from svgkit import Svg
from fontkit import PALETTE as P, width, wrap, esc

OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "assets")
GRAD = [P["cyan"], P["violet"], P["pink"]]

def save(name, svg):
    with open(os.path.join(OUT, name), "w") as f:
        f.write(svg.render())
    print("wrote", name)

def grad_def(gid, colors=GRAD, animate=False, x2="100%", user=None):
    stops = "".join(f'<stop offset="{i/(len(colors)-1):.2f}" stop-color="{c}"/>' for i, c in enumerate(colors))
    anim = ('<animateTransform attributeName="gradientTransform" type="translate" '
            'values="-0.3 0;0.3 0;-0.3 0" dur="8s" repeatCount="indefinite"/>') if animate else ""
    if user:
        return (f'<linearGradient id="{gid}" gradientUnits="userSpaceOnUse" x1="{user[0]}" y1="0" x2="{user[1]}" y2="0">{stops}</linearGradient>')
    return (f'<linearGradient id="{gid}" x1="0%" y1="0%" x2="{x2}" y2="0%" '
            f'spreadMethod="reflect">{stops}{anim}</linearGradient>')

# ------------------------------------------------------------------ hero
def hero():
    W, H = 1200, 440
    s = Svg(W, H, "Sumit Kumar Ta - AI & ML student building intelligent software")
    s.defs.append(grad_def("g", animate=True))
    s.defs.append(grad_def("edge", [P["cyan"], P["violet"], P["pink"]], user=(60, 1140)))
    s.defs.append(f'<radialGradient id="glow" cx="50%" cy="48%" r="55%"><stop offset="0" stop-color="#1A1240"/>'
                  f'<stop offset="0.55" stop-color="{P["bg1"]}"/><stop offset="1" stop-color="{P["bg0"]}"/></radialGradient>')
    s.defs.append('<pattern id="dots" width="24" height="24" patternUnits="userSpaceOnUse">'
                  '<circle cx="1" cy="1" r="1" fill="#1B2440"/></pattern>')
    s.defs.append('<filter id="blur" x="-50%" y="-50%" width="200%" height="200%"><feGaussianBlur stdDeviation="3"/></filter>')
    s.defs.append('<clipPath id="r"><rect width="1200" height="440" rx="22"/></clipPath>')
    s.css.append("""
.node{animation:pulse 3.2s ease-in-out infinite}
@keyframes pulse{0%,100%{opacity:.55}50%{opacity:1}}
.sig{stroke-dasharray:10 600;animation:flow 3.6s linear infinite}
@keyframes flow{from{stroke-dashoffset:610}to{stroke-dashoffset:0}}
.blink{animation:blink 1.1s steps(1) infinite}
@keyframes blink{50%{opacity:0}}
""")
    s.raw('<g clip-path="url(#r)">')
    s.raw(f'<rect width="{W}" height="{H}" fill="url(#glow)"/><rect width="{W}" height="{H}" fill="url(#dots)" opacity=".7"/>')

    # network: input layers on the left, output layers on the right, "hidden layer" = the name
    def col(x, n, y0=120, y1=320):
        return [(x, y0 + (y1 - y0) * i / (n - 1)) for i in range(n)]
    L1, L2, L3 = col(64, 5), col(152, 4, 145, 295), col(240, 3, 170, 270)
    R1, R2, R3 = col(960, 3, 170, 270), col(1048, 4, 145, 295), col(1136, 5)
    random.seed(7)
    edges = []
    for a, b in ((L1, L2), (L2, L3), (R1, R2), (R2, R3)):
        for p in a:
            for q in b:
                edges.append((p, q))
    s.raw('<g fill="none" stroke-linecap="round">')
    for i, (p, q) in enumerate(edges):
        d = f"M{p[0]},{p[1]} L{q[0]},{q[1]}"
        s.raw(f'<path d="{d}" stroke="url(#edge)" stroke-opacity=".16" stroke-width="1.2"/>')
        if random.random() < .45:
            s.raw(f'<path class="sig" d="{d}" stroke="{random.choice(GRAD)}" stroke-width="2.2" '
                  f'style="animation-delay:{random.uniform(0,3.6):.2f}s"/>')
    s.raw('</g>')
    for layer, c in ((L1, P["cyan"]), (L2, P["cyan"]), (L3, P["violet"]), (R1, P["violet"]), (R2, P["pink"]), (R3, P["pink"])):
        for i, (x, y) in enumerate(layer):
            dl = random.uniform(0, 3)
            s.raw(f'<circle cx="{x}" cy="{y}" r="11" fill="{c}" opacity=".25" filter="url(#blur)" class="node" style="animation-delay:{dl:.2f}s"/>')
            s.raw(f'<circle cx="{x}" cy="{y}" r="6.5" fill="{P["bg0"]}" stroke="{c}" stroke-width="2"/>'
                  f'<circle cx="{x}" cy="{y}" r="2.6" fill="{c}" class="node" style="animation-delay:{dl:.2f}s"/>')
    s.text(64, 352, "x · input", "JB4", 11, P["dim"], "middle")
    s.text(1136, 352, "ŷ · output", "JB4", 11, P["dim"], "middle")

    # corner chrome
    s.text(34, 44, "SK090347", "JB7", 12, P["dim"], extra='letter-spacing="3"')
    s.text(W - 34, 44, "[ model: sumit-kumar-ta · v2026 ]", "JB4", 12, P["dim"], "end")

    # text block
    pill = "B.TECH CSE · AI & ML · ADAMAS UNIVERSITY"
    pw = width(pill, "JB7", 12) + 3 * len(pill) + 36
    s.raw(f'<g class="rise" style="animation-delay:.1s"><rect x="{600-pw/2}" y="106" width="{pw}" height="30" rx="15" '
          f'fill="#111a33" stroke="{P["border"]}"/>')
    s.text(600, 126, pill, "JB7", 12, P["cyan"], "middle", extra='letter-spacing="3"')
    s.raw('</g>')
    name = "SUMIT KUMAR TA"
    size = 60
    while width(name, "UB8", size) > 560: size -= 1
    s.raw('<g class="rise" style="animation-delay:.3s">')
    s.text(600, 212, name, "UB8", size, "url(#g)", "middle")
    s.raw('</g><g class="rise" style="animation-delay:.55s">')
    s.text(600, 262, "I build AI-powered things — and the systems beneath them.", "SG5", 22, P["text"], "middle")
    s.raw('</g><g class="rise" style="animation-delay:.8s">')
    line = "neural networks · NLP · transformers · full-stack · deep tech"
    s.text(600, 302, line, "JB4", 15, P["muted"], "middle")
    lw = width(line, "JB4", 15)
    s.raw(f'<rect class="blink" x="{600+lw/2+6}" y="290" width="9" height="16" fill="{P["cyan"]}"/>')
    s.raw('</g>')
    # status bar
    s.raw(f'<line x1="34" y1="392" x2="{W-34}" y2="392" stroke="{P["border"]}"/>')
    s.raw(f'<circle class="blink" cx="44" cy="413" r="4" fill="{P["green"]}"/>')
    s.text(56, 417, "status: training", "JB4", 12, P["muted"])
    s.text(600, 417, "kolkata, IN  ·  epochs: ∞  ·  loss: ↓  ·  curiosity: unbounded", "JB4", 12, P["muted"], "middle")
    s.text(W - 34, 417, "loss.backward()", "JB4", 12, P["violet"], "end")
    s.raw(f'<rect x=".5" y=".5" width="{W-1}" height="{H-1}" rx="22" fill="none" stroke="{P["border"]}"/>')
    s.raw('</g>')
    save("hero.svg", s)

# ------------------------------------------------------------------ section headers
SECTIONS = [
    ("01", "whoami", "about.svg", "# the human behind the commits"),
    ("02", "training log", "training.svg", "# what I'm learning right now"),
    ("03", "in the pipeline", "projects.svg", "# what I'm building next"),
    ("04", "tech stack", "stack.svg", "# tools of the trade"),
    ("05", "telemetry", "telemetry.svg", "# auto-refreshed daily by GitHub Actions"),
    ("06", "connect", "connect.svg", "# let's build something"),
]

def header(idx, title, fname, comment):
    W, H = 1200, 72
    s = Svg(W, H, f"{idx} {title}")
    s.defs.append(grad_def("g"))
    s.css.append(".sig{stroke-dasharray:40 2000;animation:flow 4s linear infinite}"
                 "@keyframes flow{from{stroke-dashoffset:2040}to{stroke-dashoffset:0}}")
    s.text(4, 46, idx, "UB8", 34, "url(#g)")
    x = 4 + width(idx, "UB8", 34) + 18
    s.text(x, 44, title.upper(), "UB5", 22, P["text"], extra='letter-spacing="1"')
    x2 = x + width(title.upper(), "UB5", 22) + len(title) + 20
    s.text(x2, 43, comment, "JB4", 13, P["dim"])
    x3 = x2 + width(comment, "JB4", 13) + 20
    s.defs.append(f'<linearGradient id="ln" gradientUnits="userSpaceOnUse" x1="{x3}" x2="{W}"><stop offset="0" stop-color="{P["violet"]}" stop-opacity=".9"/>'
                  f'<stop offset="1" stop-color="{P["violet"]}" stop-opacity="0"/></linearGradient>')
    s.raw(f'<line x1="{x3}" y1="38" x2="{W-4}" y2="38" stroke="url(#ln)" stroke-width="1.5"/>')
    s.raw(f'<line class="sig" x1="{x3}" y1="38" x2="{W-4}" y2="38" stroke="{P["cyan"]}" stroke-width="2"/>')
    s.raw(f'<circle cx="{x3}" cy="38" r="3.5" fill="{P["cyan"]}"/>')
    save("h-" + fname, s)

# ------------------------------------------------------------------ project cards
PIPELINE = [  # forward-looking ideas, not shipped repos: (slug, title, kind, accent, desc, tags, status)
    ("medner", "MedNER", "BIOMEDICAL NLP", P["green"], "Fine-tune BioBERT to tag diseases, drugs and genes in clinical text — served as an interactive Gradio demo.", ["BioBERT", "Transformers", "Gradio"], "researching"),
    ("transformer-from-scratch", "transformer.from_scratch", "DEEP LEARNING", P["violet"], "Re-implement “Attention Is All You Need” in pure PyTorch — tokenizer to multi-head attention — with notes on every tensor shape.", ["PyTorch", "NumPy", "attention"], "prototyping"),
    ("rustgrad", "rustgrad", "SYSTEMS × ML", P["amber"], "A tiny tensor + autograd engine in Rust: reverse-mode backprop, an MLP trainer, and benchmarks against NumPy.", ["Rust", "autodiff", "MLP"], "planned"),
    ("studymate", "StudyMate RAG", "FULL-STACK AI", P["cyan"], "Ask questions over lecture notes and papers — retrieval-augmented generation with a React UI and a MongoDB store.", ["React", "Hugging Face", "MongoDB"], "planned"),
    ("sentiscope", "SentiScope", "NLP", P["pink"], "Multilingual sentiment and emotion analysis for Indian-language text, containerised and deployable in one command.", ["Transformers", "Docker", "scikit-learn"], "researching"),
    ("neuroscope", "NeuroScope", "VISUALISATION", P["violet"], "Watch a neural network learn: live weights, activations and loss landscapes in the browser while a model trains.", ["React", "Python", "PyTorch"], "planned"),
]


def card(slug, name, kind, accent, desc, tags, status):
    W, H = 590, 200
    s = Svg(W, H, f"{name} ({status}): {desc}")
    s.defs.append(f'<linearGradient id="b" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="{accent}" stop-opacity=".9"/>'
                  f'<stop offset=".45" stop-color="{P["border"]}"/><stop offset="1" stop-color="{P["border"]}"/></linearGradient>')
    s.defs.append(f'<radialGradient id="gl" cx="0" cy="0" r="1"><stop offset="0" stop-color="{accent}" stop-opacity=".18"/>'
                  f'<stop offset="1" stop-color="{accent}" stop-opacity="0"/></radialGradient>')
    s.css.append(".pulse{animation:p 2.4s ease-in-out infinite}@keyframes p{50%{opacity:.25}}")
    s.raw(f'<rect x="1" y="1" width="{W-2}" height="{H-2}" rx="16" fill="{P["panel"]}" stroke="url(#b)" stroke-width="1.5" stroke-dasharray="{"6 5" if status == "planned" else "none"}"/>')
    s.raw(f'<rect x="1" y="1" width="{W/1.4}" height="{H/1.2}" rx="16" fill="url(#gl)"/>')
    s.raw(f'<circle class="pulse" cx="30" cy="34" r="4.5" fill="{accent}"/>')
    s.text(44, 38, kind, "JB7", 11, accent, extra='letter-spacing="2.5"')
    lab = {"researching": "◌ researching", "prototyping": "▸ prototyping", "planned": "○ planned"}[status]
    lw = width(lab, "JB4", 11) + 22
    s.raw(f'<rect x="{W-24-lw}" y="22" width="{lw}" height="22" rx="11" fill="#141c36" stroke="{accent}" stroke-opacity=".5"/>')
    s.text(W - 24 - lw / 2, 37, lab, "JB4", 11, P["text"], "middle")
    s.text(26, 76, name, "UB5", 21, P["text"])
    for i, ln in enumerate(wrap(desc, "SG5", 15, W - 52)[:3]):
        s.text(26, 106 + i * 21, ln, "SG5", 15, P["muted"])
    x = 26
    for t in tags:
        tw = width(t, "JB4", 11) + 20
        s.raw(f'<rect x="{x}" y="{H-38}" width="{tw}" height="22" rx="11" fill="#141c36" stroke="{P["border"]}"/>')
        s.text(x + tw / 2, H - 23, t, "JB4", 11, P["text"], "middle")
        x += tw + 8
    save(f"idea-{slug}.svg", s)

# ------------------------------------------------------------------ training log
TRAIN = [  # (topic, progress 0..1 (visual only), status)
    ("python · numpy · scikit-learn", 1.0, "✓ converged"),
    ("neural nets from scratch · backprop", 1.0, "✓ converged"),
    ("pytorch · deep learning", .7, "▸ training"),
    ("transformers · hugging face · NLP", .55, "▸ training"),
    ("BioBERT · biomedical NER", .35, "▸ training"),
    ("gradio demos · docker · shipping ML", .3, "▸ training"),
    ("rust · systems for ML", .15, "◦ warming up"),
]

def training():
    W = 1200
    top, lh = 96, 34
    H = top + lh * len(TRAIN) + 70
    s = Svg(W, H, "Training log: what Sumit is currently learning")
    s.defs.append(grad_def("g"))
    s.css.append("""
.shine{animation:shine 2.6s ease-in-out infinite}
@keyframes shine{0%{transform:translateX(-120px)}100%{transform:translateX(360px)}}
.st{animation:st 1.6s ease-in-out infinite}@keyframes st{50%{opacity:.45}}
.blink{animation:blink 1s steps(1) infinite}@keyframes blink{50%{opacity:0}}
""")
    s.raw(f'<rect x="1" y="1" width="{W-2}" height="{H-2}" rx="16" fill="{P["bg1"]}" stroke="{P["border"]}"/>')
    s.raw(f'<path d="M1 17 a16 16 0 0 1 16 -16 H{W-17} a16 16 0 0 1 16 16 V40 H1z" fill="#0F1630"/>')
    for i, c in enumerate(["#FF5F57", "#FEBC2E", "#28C840"]):
        s.raw(f'<circle cx="{26+i*20}" cy="21" r="6" fill="{c}"/>')
    s.text(W / 2, 26, "~/sumit — python train.py", "JB4", 12, P["muted"], "middle")
    s.raw('<g class="ln" style="animation-delay:.2s">')
    s.text(28, 72, "$", "JB7", 14, P["green"])
    s.text(46, 72, "python train.py --model sumit --epochs ∞ --lr curiosity --batch projects", "JB4", 14, P["text"])
    s.raw('</g>')
    for i, (topic, prog, status) in enumerate(TRAIN):
        y = top + 12 + i * lh
        d = .6 + i * .35
        col = P["green"] if prog >= 1 else (P["cyan"] if prog >= .3 else P["amber"])
        s.raw(f'<g class="ln" style="animation-delay:{d:.2f}s">')
        s.text(28, y, f"[epoch {i+1:02d}/∞]", "JB4", 14, P["dim"])
        s.text(180, y, topic, "JB4", 14, P["text"])
        bx, bw = 640, 330
        s.raw(f'<rect x="{bx}" y="{y-11}" width="{bw}" height="12" rx="6" fill="#151d38"/>')
        fw = bw * prog
        s.defs.append(f'<clipPath id="c{i}"><rect x="{bx}" y="{y-11}" width="{fw:.1f}" height="12" rx="6"/></clipPath>')
        s.raw(f'<g clip-path="url(#c{i})"><rect x="{bx}" y="{y-11}" width="{fw:.1f}" height="12" fill="url(#g)"/>')
        if prog < 1:
            s.raw(f'<rect class="shine" style="animation-delay:{i*.3:.1f}s" x="{bx}" y="{y-11}" width="60" height="12" fill="#fff" opacity=".35"/>')
        s.raw('</g>')
        s.text(995, y, status, "JB4", 14, col, cls="" if prog >= 1 else "st")
        s.raw('</g>')
    y = top + 12 + len(TRAIN) * lh + 14
    d = .6 + len(TRAIN) * .35 + .2
    s.raw(f'<g class="ln" style="animation-delay:{d:.2f}s">')
    s.text(28, y, ">", "JB7", 14, P["violet"])
    msg = "val_loss ↓ · overfitting to curiosity · next checkpoint: shipping AI products"
    s.text(46, y, msg, "JB4", 14, P["muted"])
    s.raw(f'<rect class="blink" x="{46+width(msg,"JB4",14)+6}" y="{y-13}" width="9" height="16" fill="{P["cyan"]}"/>')
    s.raw('</g>')
    save("training-log.svg", s)

# ------------------------------------------------------------------ neofetch-style system info
SYSINFO = [
    ("OS", "AI / ML engineer-in-training"),
    ("Host", "Adamas University · B.Tech CSE (AI & ML)"),
    ("Kernel", "Python · PyTorch · Hugging Face Transformers"),
    ("Uptime", "on GitHub since Jan 2026 · learning every day"),
    ("Locale", "Kolkata, India · IST (UTC+5:30)"),
    ("Research", "NLP · biomedical text mining · representation learning"),
    ("Focus", "neural networks · LLMs · full-stack AI systems"),
    ("Languages", "Python · C++ · C · Rust · Java · JavaScript"),
    ("Frameworks", "PyTorch · Transformers · BioBERT · Gradio · React"),
    ("Data / Ops", "NumPy · scikit-learn · MongoDB · Docker · Git"),
    ("IDE", "JetBrains suite"),
    ("Status", "open to AI/ML internships & research collabs"),
]

def sysinfo():
    W, H = 1200, 470
    s = Svg(W, H, "System info: " + "; ".join(f"{k}: {v}" for k, v in SYSINFO))
    s.defs.append(grad_def("g"))
    s.defs.append(f'<radialGradient id="halo"><stop offset="0" stop-color="#2a1d6b" stop-opacity=".9"/><stop offset="1" stop-color="{P["bg1"]}" stop-opacity="0"/></radialGradient>')
    s.css.append(".spin{transform-origin:240px 245px;animation:spin 18s linear infinite}.spin2{transform-origin:240px 245px;animation:spin 28s linear infinite reverse}"
                 "@keyframes spin{to{transform:rotate(360deg)}}.blink{animation:b 1s steps(1) infinite}@keyframes b{50%{opacity:0}}")
    s.raw(f'<rect x="1" y="1" width="{W-2}" height="{H-2}" rx="16" fill="{P["bg1"]}" stroke="{P["border"]}"/>')
    s.raw(f'<path d="M1 17 a16 16 0 0 1 16 -16 H{W-17} a16 16 0 0 1 16 16 V40 H1z" fill="#0F1630"/>')
    for i, c in enumerate(["#FF5F57", "#FEBC2E", "#28C840"]):
        s.raw(f'<circle cx="{26+i*20}" cy="21" r="6" fill="{c}"/>')
    s.text(W / 2, 26, "sumit@neural-lab: ~ — neofetch", "JB4", 12, P["muted"], "middle")
    # emblem
    cx, cy = 240, 245
    s.raw(f'<circle cx="{cx}" cy="{cy}" r="170" fill="url(#halo)"/>')
    for r, cls, n, col in ((150, "spin", 10, P["cyan"]), (112, "spin2", 7, P["violet"]), (76, "spin", 5, P["pink"])):
        s.raw(f'<g class="{cls}"><circle cx="{cx}" cy="{cy}" r="{r}" fill="none" stroke="{col}" stroke-opacity=".22" stroke-dasharray="3 7"/>')
        import math
        pts = [(cx + r * math.cos(2 * math.pi * k / n), cy + r * math.sin(2 * math.pi * k / n)) for k in range(n)]
        for k, (x, y) in enumerate(pts):
            x2, y2 = pts[(k + 2) % n]
            s.raw(f'<line x1="{x:.1f}" y1="{y:.1f}" x2="{x2:.1f}" y2="{y2:.1f}" stroke="{col}" stroke-opacity=".12"/>')
        for x, y in pts:
            s.raw(f'<circle cx="{x:.1f}" cy="{y:.1f}" r="4.5" fill="{P["bg0"]}" stroke="{col}" stroke-width="1.8"/>')
        s.raw('</g>')
    s.text(cx, cy + 20, "SK", "UB8", 58, "url(#g)", "middle")
    s.text(cx, cy + 50, "sumit-kumar-ta", "JB4", 12, P["muted"], "middle")
    # info
    x0, y = 470, 82
    s.text(x0, y, "sumit", "JB7", 17, P["cyan"]); w1 = width("sumit", "JB7", 17)
    s.text(x0 + w1, y, "@", "JB7", 17, P["text"]); w2 = width("@", "JB7", 17)
    s.text(x0 + w1 + w2, y, "neural-lab", "JB7", 17, P["violet"])
    s.raw(f'<line x1="{x0}" y1="{y+12}" x2="{x0+width("sumit@neural-lab","JB7",17)}" y2="{y+12}" stroke="{P["dim"]}" stroke-dasharray="4 3"/>')
    y += 42
    for k, v in SYSINFO:
        s.text(x0, y, k, "JB7", 14, P["pink"] if k == "Status" else P["cyan"])
        s.text(x0 + 120, y, v, "JB4", 14, P["text"])
        y += 26
    for i, c in enumerate([P["bg0"], P["border"], P["cyan"], P["violet"], P["pink"], P["green"], P["amber"], P["text"]]):
        s.raw(f'<rect x="{x0+i*34}" y="{y-4}" width="30" height="14" rx="3" fill="{c}"/>')
    s.raw(f'<rect class="blink" x="{x0+8*34+6}" y="{y-6}" width="9" height="17" fill="{P["cyan"]}"/>')
    save("sysinfo.svg", s)

# ------------------------------------------------------------------ info panels
PANELS = [
    ("research.svg", "RESEARCH INTERESTS", "// where my curiosity points", P["cyan"], [
        ("Natural Language Processing", "transformers, tokenisation, fine-tuning"),
        ("Biomedical NLP", "BioBERT, clinical named-entity recognition"),
        ("Neural nets from first principles", "autodiff, optimisation, backprop"),
        ("Representation learning", "embeddings, attention, interpretability"),
        ("Efficient inference", "quantisation, systems-level ML in C++ / Rust"),
    ]),
    ("principles.svg", "ENGINEERING PRINCIPLES", "// how I build", P["pink"], [
        ("First principles before frameworks", "derive it, then import it"),
        ("Reproducible experiments", "seeded runs, tracked metrics, honest baselines"),
        ("Ship the model, not the notebook", "Gradio, React, Docker"),
        ("Typed, tested, documented", "code others can extend with confidence"),
        ("Learn in public", "every build becomes a write-up"),
    ]),
]

def panel(fname, title, sub, accent, items):
    W, H = 590, 360
    s = Svg(W, H, title + ": " + "; ".join(f"{a} — {b}" for a, b in items))
    s.defs.append(f'<linearGradient id="b" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="{accent}" stop-opacity=".8"/>'
                  f'<stop offset=".5" stop-color="{P["border"]}"/><stop offset="1" stop-color="{P["border"]}"/></linearGradient>')
    s.defs.append(f'<radialGradient id="gl" cx="0" cy="0" r="1"><stop offset="0" stop-color="{accent}" stop-opacity=".14"/>'
                  f'<stop offset="1" stop-color="{accent}" stop-opacity="0"/></radialGradient>')
    s.css.append(".pulse{animation:p 2.4s ease-in-out infinite}@keyframes p{50%{opacity:.25}}")
    s.raw(f'<rect x="1" y="1" width="{W-2}" height="{H-2}" rx="16" fill="{P["panel"]}" stroke="url(#b)" stroke-width="1.5"/>')
    s.raw(f'<rect x="1" y="1" width="{W*.8}" height="{H*.7}" rx="16" fill="url(#gl)"/>')
    s.raw(f'<circle class="pulse" cx="30" cy="38" r="5" fill="{accent}"/>')
    s.text(46, 44, title, "UB5", 17, P["text"], extra='letter-spacing="1"')
    s.text(28, 70, sub, "JB4", 12, P["dim"])
    y = 112
    for i, (a, b) in enumerate(items):
        s.text(28, y, f"{i+1:02d}", "JB7", 13, accent)
        s.text(62, y, a, "SG7", 16, P["text"])
        s.text(62, y + 21, b, "SG5", 14, P["muted"])
        if i < len(items) - 1:
            s.raw(f'<line x1="62" y1="{y+35}" x2="{W-28}" y2="{y+35}" stroke="{P["border"]}" stroke-dasharray="2 4"/>')
        y += 50
    save(fname, s)

if __name__ == "__main__":
    os.makedirs(OUT, exist_ok=True)
    hero()
    for sec in SECTIONS: header(*sec)
    for p in PIPELINE: card(*p)
    training()
    sysinfo()
    for pn in PANELS: panel(*pn)
