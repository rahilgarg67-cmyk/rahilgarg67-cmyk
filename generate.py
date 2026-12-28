#!/usr/bin/env python3
"""Generate Rahil Garg's GitHub profile README cards.

Everything is made of RED GitHub contribution squares (reel style reference; pic and name are his own). Each card is a
self-contained animated SVG (CSS animation inside the SVG, since a
GitHub README cannot run JavaScript).

Usage:  python3 generate.py
Needs:  Pillow (pip install pillow)
Input:  assets/profile.jpg  (Rahil's profile picture)
Output: assets/*.svg (dark) and assets/light/*.svg (light)
"""
import base64
import hashlib
import io
import os
import random

from PIL import Image, ImageEnhance

ROOT = os.path.dirname(os.path.abspath(__file__))
ASSETS = os.path.join(ROOT, "assets")
W = 880  # card width, matches GitHub README column

# Red pixel-squares palette, matching the reel Rahil sent as style
# reference. His pic (assets/profile.jpg) and name RAHIL GARG are his own.
THEMES = {
    "dark": dict(bg="#0a0505", card="#160a0b", border="#3d1518",
                 text="#fff5f5", muted="#c9a3a3", empty="#2a1113",
                 reds=["#5c0f14", "#8f161d", "#d72631", "#ff4757"],
                 accent="#ff4757", red="#ff4757"),
    "light": dict(bg="#ffffff", card="#fff5f5", border="#f0c9cc",
                  text="#2b0a0c", muted="#7a4a4d", empty="#f6e3e4",
                  reds=["#ffc9cc", "#ff8a8f", "#e5383b", "#ba1826"],
                  accent="#d72631", red="#ba1826"),
}

CSS = """
text{font-family:'Segoe UI',Ubuntu,'Helvetica Neue',sans-serif}
.mono{font-family:ui-monospace,SFMono-Regular,Menlo,Consolas,monospace}
@keyframes build{0%{opacity:.12}18%{opacity:1}82%{opacity:1}100%{opacity:.12}}
@keyframes pop{0%{opacity:0;transform:scale(.2)}10%{opacity:1;transform:scale(1.15)}16%{opacity:1;transform:scale(1)}86%{opacity:1;transform:scale(1)}96%,100%{opacity:0;transform:scale(.55)}}
@keyframes fadeup{0%{opacity:0;transform:translateY(12px)}12%{opacity:1;transform:translateY(0)}86%{opacity:1;transform:translateY(0)}96%,100%{opacity:0;transform:translateY(-6px)}}
@keyframes drop{0%{opacity:0;transform:translateY(-28px)}12%{opacity:1;transform:translateY(3px)}18%{opacity:1;transform:translateY(0)}86%{opacity:1;transform:translateY(0)}96%,100%{opacity:0;transform:translateY(10px)}}
@keyframes pulse{0%,100%{opacity:1}50%{opacity:.3}}
@keyframes grow{0%{transform:scaleY(0)}28%{transform:scaleY(1)}88%{transform:scaleY(1)}100%{transform:scaleY(0)}}
@keyframes floaty{0%{transform:translateY(0)}100%{transform:translateY(-5px)}}
@keyframes twinkle{0%,100%{opacity:.25}50%{opacity:1}}
.b{animation:build 7s ease-in-out infinite}
.p{animation:pop 7s cubic-bezier(.2,1.4,.4,1) infinite both;transform-box:fill-box;transform-origin:center}
.f{animation:fadeup 7s ease infinite both}
.d{animation:drop 7s cubic-bezier(.2,1.2,.4,1) infinite both}
.pu{animation:pulse 2.2s ease-in-out infinite}
.fl{animation:floaty 2.6s ease-in-out infinite alternate;transform-box:fill-box;transform-origin:center}
.tw{animation:twinkle 2.8s ease-in-out infinite}
"""


def esc(s):
    return s.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")


def svg_open(h, t):
    return (f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{h}" '
            f'viewBox="0 0 {W} {h}" role="img">'
            f'<style>{CSS}</style>'
            f'<rect width="{W}" height="{h}" rx="12" fill="{t["card"]}" '
            f'stroke="{t["border"]}"/>'
            # corner contribution squares, a little signature on every card
            + "".join(
                f'<rect x="{W-92+i*18}" y="16" width="12" height="12" rx="2.5" '
                f'fill="{t["reds"][i % 4]}" class="b" '
                f'style="animation-delay:{i*0.35:.2f}s"/>' for i in range(4)))


def title(txt, t, x=32, y=48, size=21):
    head, _, rest = txt.partition("  ")
    rest_svg = (f'<tspan fill="{t["muted"]}" font-weight="400" '
                f'font-size="{size-3}">  {esc(rest)}</tspan>') if rest else ""
    return (f'<text x="{x}" y="{y}" font-size="{size}" font-weight="700" '
            f'fill="{t["accent"]}" class="mono f">$ </text>'
            f'<text x="{x+26}" y="{y}" font-size="{size}" font-weight="700" '
            f'fill="{t["text"]}" class="mono f">{esc(head)}{rest_svg}</text>')


def sq(x, y, s, fill, cls="", delay=0.0, rx=2.5):
    st = f' style="animation-delay:{delay:.2f}s"' if delay else ""
    cl = f' class="{cls}"' if cls else ""
    return (f'<rect x="{x:.1f}" y="{y:.1f}" width="{s}" height="{s}" '
            f'rx="{rx}" fill="{fill}"{cl}{st}/>')


# ---------------------------------------------------------------- pixel font
FONT = {
    "R": ["####.", "#...#", "#...#", "####.", "#.#..", "#..#.", "#...#"],
    "A": [".###.", "#...#", "#...#", "#####", "#...#", "#...#", "#...#"],
    "H": ["#...#", "#...#", "#...#", "#####", "#...#", "#...#", "#...#"],
    "I": ["#####", "..#..", "..#..", "..#..", "..#..", "..#..", "#####"],
    "L": ["#....", "#....", "#....", "#....", "#....", "#....", "#####"],
    "G": [".####", "#....", "#....", "#.###", "#...#", "#...#", ".###."],
    " ": ["....."] * 7,
}


def pixel_name(name, x, y, cell, t, rng):
    out, cx = [], x
    for ch in name:
        glyph = FONT[ch]
        for r, row in enumerate(glyph):
            for c, on in enumerate(row):
                px, py = cx + c * (cell + 2), y + r * (cell + 2)
                if on == "#":
                    fill = rng.choice(t["reds"][1:])
                    delay = (cx - x) / 220 + r * 0.06
                    out.append(sq(px, py, cell, fill, "b", delay))
                else:
                    out.append(sq(px, py, cell, t["empty"]))
        cx += 5 * (cell + 2) + 8
    return "".join(out), cx - x


# ------------------------------------------------------------------- header
def header(t, rng):
    h = 352
    parts = [svg_open(h, t)]
    # profile pic redrawn as a 40x40 grid of squares
    img = Image.open(os.path.join(ASSETS, "profile.jpg")).convert("RGB")
    w0, h0 = img.size
    side = min(w0, h0)
    img = img.crop(((w0 - side) // 2, (h0 - side) // 2,
                    (w0 + side) // 2, (h0 + side) // 2))
    small = ImageEnhance.Color(img.resize((40, 40), Image.LANCZOS)).enhance(1.25)
    cell, gap, ox, oy = 5.6, 1.1, 34, 34
    for r in range(40):
        for c in range(40):
            pr, pg, pb = small.getpixel((c, r))
            # near-white background becomes an empty contribution square
            if pr > 232 and pg > 232 and pb > 232:
                fill = t["empty"]
            else:
                fill = f"rgb({pr},{pg},{pb})"
            delay = (r + c) * 0.018
            parts.append(sq(ox + c * (cell + gap), oy + r * (cell + gap),
                            cell, fill, "p", delay, rx=1.4))
    grid_w = 40 * (cell + gap)
    tx = ox + grid_w + 44
    parts.append(f'<text x="{tx}" y="66" font-size="15" fill="{t["muted"]}" '
                 f'class="mono f">$ whoami</text>')
    name_svg, _ = pixel_name("RAHIL", tx, 84, 11, t, rng)
    parts.append(name_svg)
    name2_svg, _ = pixel_name("GARG", tx, 84 + 7 * 13 + 16, 11, t, rng)
    parts.append(name2_svg)
    ty = 84 + 2 * (7 * 13) + 52
    parts.append(f'<text x="{tx}" y="{ty}" font-size="17" fill="{t["text"]}" '
                 f'class="f" style="animation-delay:.5s">'
                 f'I build websites &amp; 3D web experiences.</text>')
    parts.append(f'<text x="{tx}" y="{ty+28}" font-size="14.5" '
                 f'fill="{t["muted"]}" class="mono f" '
                 f'style="animation-delay:.7s">@rahilgarg67-cmyk · '
                 f'3D · animation · dark themes</text>')
    # the real pic, small and round, top-right
    thumb = img.resize((132, 132), Image.LANCZOS)
    buf = io.BytesIO()
    thumb.save(buf, "JPEG", quality=82)
    b64 = base64.b64encode(buf.getvalue()).decode()
    parts.append(
        f'<defs><clipPath id="pc"><circle cx="{W-86}" cy="128" r="54"/>'
        f'</clipPath></defs>'
        f'<image x="{W-140}" y="74" width="108" height="108" '
        f'href="data:image/jpeg;base64,{b64}" clip-path="url(#pc)"/>'
        f'<circle cx="{W-86}" cy="128" r="54" fill="none" '
        f'stroke="{t["accent"]}" stroke-width="3" class="pu"/>')
    parts.append("</svg>")
    return "".join(parts)


# -------------------------------------------------------------------- about
def section_title(head, rest, t, y=48):
    """Reel style: small red square bullet, bold name, muted command."""
    return (sq(32, y-14, 13, t["accent"], "p", 0, rx=3)
            + f'<text x="58" y="{y}" font-size="21" class="mono f">'
              f'<tspan font-weight="800" fill="{t["text"]}">{esc(head)}</tspan>'
              f'<tspan fill="{t["muted"]}" font-size="17">  {esc(rest)}</tspan></text>')


def about(t, rng):
    # (hash, message, date) — Rahil's own story, newest first
    lines = [
        ("f3a9c1e", "shipping VOLTA Energy, a realistic 3D can site", "today"),
        ("8b2d4a7", "built KIMI, an F1 driver site with WebGL hero", "this week"),
        ("c91e05b", "Modern Shopping: cart, demo checkout, theme toggle", "this week"),
        ("47ad3f0", "ASCII Eyes: Python script + live 0/1 web version", "Dec 2026"),
        ("1e6b8c2", "started turning reels & links into real websites", "Dec 2026"),
        ("52965e0", "init: Rahil Garg, building for the web", "2026"),
    ]
    h = 96 + len(lines) * 42
    parts = [svg_open(h, t), section_title("about", "git log --graph", t)]
    x = 44
    parts.append(f'<rect x="{x-1.5}" y="76" width="3" height="{len(lines)*42-16}" '
                 f'fill="{t["reds"][2]}" style="transform-origin:{x}px 76px;'
                 f'animation:grow 7s ease infinite both"/>')
    for i, (hash_, msg, when) in enumerate(lines):
        y = 104 + i * 42
        delay = 0.25 + i * 0.4
        # red square node on the branch line, like the screenshot
        parts.append(sq(x-7, y-13, 14, t["accent"], "p", delay, rx=3.5))
        head = (f'<tspan fill="{t["accent"]}" font-weight="700">'
                f'(HEAD -&gt; main)</tspan> ') if i == 0 else ""
        parts.append(f'<text x="{x+28}" y="{y}" font-size="16.5" '
                     f'class="mono f" style="animation-delay:{delay:.2f}s">'
                     f'<tspan fill="{t["muted"]}">{hash_}</tspan> {head}'
                     f'<tspan fill="{t["text"]}">{esc(msg)}</tspan></text>')
        parts.append(f'<text x="{W-32}" y="{y}" font-size="13" '
                     f'text-anchor="end" fill="{t["muted"]}" class="mono f" '
                     f'style="animation-delay:{delay:.2f}s">{when}</text>')
    parts.append("</svg>")
    return "".join(parts)


# -------------------------------------------------------------------- stack
def logo(name, cx, cy, t):
    """Small recognisable logo marks, drawn in SVG, centred on (cx, cy)."""
    dark = t["bg"] == "#0a0505"
    ink = "#ffffff" if dark else "#111111"
    if name == "JavaScript":
        return (f'<rect x="{cx-21}" y="{cy-21}" width="42" height="42" fill="#f7df1e"/>'
                f'<text x="{cx+17}" y="{cy+17}" font-size="19" font-weight="800" '
                f'text-anchor="end" fill="#000" class="mono">JS</text>')
    if name == "TypeScript":
        return (f'<rect x="{cx-21}" y="{cy-21}" width="42" height="42" fill="#3178c6"/>'
                f'<text x="{cx+17}" y="{cy+17}" font-size="19" font-weight="800" '
                f'text-anchor="end" fill="#fff" class="mono">TS</text>')
    if name == "React":
        ell = "".join(f'<ellipse cx="{cx}" cy="{cy}" rx="23" ry="9" fill="none" '
                      f'stroke="#61dafb" stroke-width="2.4" '
                      f'transform="rotate({a} {cx} {cy})"/>' for a in (0, 60, 120))
        return ell + f'<circle cx="{cx}" cy="{cy}" r="4.5" fill="#61dafb"/>'
    if name == "Next.js":
        bg, fg = ("#ffffff", "#000000") if dark else ("#000000", "#ffffff")
        return (f'<circle cx="{cx}" cy="{cy}" r="22" fill="{bg}"/>'
                f'<path d="M{cx-9} {cy+11} V{cy-11} L{cx+8} {cy+11} V{cy-11}" '
                f'fill="none" stroke="{fg}" stroke-width="4"/>')
    if name == "Node.js":
        pts = " ".join(f"{cx+22*__import__('math').cos(1.047*i-1.571):.1f},"
                       f"{cy+22*__import__('math').sin(1.047*i-1.571):.1f}"
                       for i in range(6))
        return (f'<polygon points="{pts}" fill="none" stroke="#5fa04e" stroke-width="3"/>'
                f'<text x="{cx}" y="{cy+7}" font-size="17" font-weight="800" '
                f'text-anchor="middle" fill="#5fa04e" class="mono">JS</text>')
    if name == "Python":
        return (f'<rect x="{cx-16}" y="{cy-21}" width="26" height="26" rx="8" fill="#3776ab"/>'
                f'<rect x="{cx-10}" y="{cy-5}" width="26" height="26" rx="8" fill="#ffd343"/>'
                f'<circle cx="{cx-8}" cy="{cy-13}" r="2.6" fill="#fff"/>'
                f'<circle cx="{cx+8}" cy="{cy+13}" r="2.6" fill="#333"/>')
    if name == "GSAP":
        return (f'<circle cx="{cx}" cy="{cy-15}" r="6" fill="#0ae448"/>'
                f'<path d="M{cx} {cy-8} L{cx-13} {cy+8} M{cx} {cy-8} L{cx+14} {cy+2} '
                f'M{cx} {cy-8} L{cx-4} {cy+20} M{cx} {cy-8} L{cx+10} {cy+18}" '
                f'stroke="#0ae448" stroke-width="4" stroke-linecap="round" fill="none"/>')
    if name == "Three.js":
        return (f'<path d="M{cx} {cy-22} L{cx+21} {cy+15} L{cx-21} {cy+15} Z" '
                f'fill="none" stroke="{ink}" stroke-width="2.4"/>'
                f'<path d="M{cx} {cy-22} L{cx} {cy+15} M{cx-21} {cy+15} L{cx+10} {cy-4} '
                f'M{cx+21} {cy+15} L{cx-10} {cy-4}" stroke="{ink}" stroke-width="1.4" '
                f'fill="none" opacity=".65"/>')
    if name == "Vite":
        return (f'<path d="M{cx+4} {cy-24} L{cx-18} {cy+4} L{cx-2} {cy+4} '
                f'L{cx-6} {cy+24} L{cx+19} {cy-6} L{cx+2} {cy-6} Z" fill="#a855f7"/>'
                f'<path d="M{cx+4} {cy-24} L{cx-2} {cy-6} L{cx+2} {cy-6} Z" fill="#facc15"/>')
    if name == "Tailwind":
        return (f'<path d="M{cx-22} {cy-2} q7-14 18-9 q8 4 12 9 q4-13 16-11 '
                f'q-3 12-14 13 q-9 1-14-6 q-4 11-16 11 q-6 0-10-4 Z" fill="#38bdf8"/>'
                f'<path d="M{cx-22} {cy+14} q7-14 18-9 q8 4 12 9 q4-13 16-11 '
                f'q-3 12-14 13 q-9 1-14-6 q-4 11-16 11 q-6 0-10-4 Z" fill="#0ea5e9" opacity=".75"/>')
    if name == "Postgres":
        return (f'<path d="M{cx-15} {cy+20} v-26 q0-14 15-14 q16 0 16 15 '
                f'q0 10-8 12 q6 2 5 9" fill="none" stroke="#6b8afd" stroke-width="3.4"/>'
                f'<circle cx="{cx+5}" cy="{cy-9}" r="2.8" fill="#6b8afd"/>'
                f'<path d="M{cx-15} {cy+2} q-9 4-7 14" fill="none" stroke="#6b8afd" stroke-width="3.4"/>')
    if name == "Docker":
        boxes = "".join(f'<rect x="{cx-18+i*11}" y="{cy-14-(6 if i in (1,2) else 0)}" '
                        f'width="9" height="8" fill="#2496ed"/>' for i in range(4))
        return (boxes + f'<path d="M{cx-24} {cy-2} h44 q2 16-14 20 h-16 '
                f'q-14-2-14-20Z" fill="#2496ed"/>'
                f'<circle cx="{cx+13}" cy="{cy+7}" r="2.4" fill="#fff"/>')
    if name == "Figma":
        return (f'<path d="M{cx-6} {cy-21} h12 v14 h-12 a7 7 0 0 1 0-14Z" fill="#f24e1e"/>'
                f'<path d="M{cx+6} {cy-21} a7 7 0 0 1 0 14 h-6 v-14Z" fill="#ff7262"/>'
                f'<path d="M{cx-6} {cy-7} h12 v14 h-12 a7 7 0 0 1 0-14Z" fill="#a259ff"/>'
                f'<circle cx="{cx+6}" cy="{cy}" r="7" fill="#1abcfe"/>'
                f'<path d="M{cx-6} {cy+7} h6 v7 a7 7 0 1 1-6-7Z" fill="#0acf83"/>')
    if name == "Git":
        return (f'<rect x="{cx-18}" y="{cy-18}" width="36" height="36" rx="6" '
                f'fill="#f05033" transform="rotate(45 {cx} {cy})"/>'
                f'<path d="M{cx-8} {cy+10} V{cy-4} q0-6 7-6 h4 M{cx-8} {cy+2} q8 0 11-6" '
                f'fill="none" stroke="#fff" stroke-width="3"/>'
                f'<circle cx="{cx-8}" cy="{cy+11}" r="3.4" fill="#fff"/>'
                f'<circle cx="{cx+4}" cy="{cy-10}" r="3.4" fill="#fff"/>')
    if name == "Vercel":
        return f'<path d="M{cx} {cy-19} L{cx+21} {cy+17} L{cx-21} {cy+17} Z" fill="{ink}"/>'
    if name == "HTML":
        return (f'<path d="M{cx-18} {cy-21} h36 l-3.4 38 L{cx} {cy+22} L{cx-14.6} {cy+17} Z" '
                f'fill="#e34f26"/>'
                f'<text x="{cx}" y="{cy+11}" font-size="26" font-weight="800" '
                f'text-anchor="middle" fill="#fff" class="mono">5</text>')
    return ""


def stack(t, rng):
    tools = ["JavaScript", "TypeScript", "React", "Next.js",
             "Node.js", "Python", "GSAP", "Three.js",
             "Vite", "Tailwind", "Postgres", "Docker",
             "Figma", "Git", "Vercel", "HTML"]
    h = 76 + 2 * 108 + 18
    parts = [svg_open(h, t),
             section_title("stack", "ls ~/stack | wc -l  16", t)]
    cols, cw, ch, gap = 8, 99, 104, 6
    total = cols * cw + (cols - 1) * gap
    x0 = (W - total) / 2
    cell_fill = "#120607" if t["bg"] == "#0a0505" else "#ffffff"
    for i, name in enumerate(tools):
        r, c = divmod(i, cols)
        bx, by = x0 + c * (cw + gap), 72 + r * (ch + 6)
        parts.append(
            f'<g class="p" style="animation-delay:{i*0.09:.2f}s">'
            f'<rect x="{bx:.0f}" y="{by}" width="{cw}" height="{ch}" rx="8" '
            f'fill="{cell_fill}" stroke="{t["border"]}"/>'
            + f'<g class="fl" style="animation-delay:{i*0.18:.2f}s">' + logo(name, bx + cw / 2, by + 40, t) + '</g>'
            + f'<text x="{bx+cw/2:.0f}" y="{by+88}" font-size="14.5" '
              f'text-anchor="middle" fill="{t["text"]}" class="mono">{name}</text></g>')
    parts.append("</svg>")
    return "".join(parts)


# -------------------------------------------------------------------- stats
def stats(t, rng):
    data = [("Live sites", 3), ("Public repos", 3),
            ("Projects built", 4), ("Flavours in VOLTA", 8)]
    h = 324
    parts = [svg_open(h, t), title("stats  gh api user", t)]
    base, cell, gap = 238, 17, 4
    col_w = W / len(data)
    for i, (label, val) in enumerate(data):
        cx = col_w * i + col_w / 2
        for k in range(val):
            y = base - (k + 1) * (cell + gap)
            parts.append(sq(cx - cell / 2, y, cell,
                            t["reds"][min(k, 3)], "d",
                            0.15 * i + 0.12 * k, rx=3.5))
        parts.append(f'<text x="{cx}" y="{base+30}" font-size="15" '
                     f'text-anchor="middle" fill="{t["muted"]}">{label}</text>')
        parts.append(f'<text x="{cx}" y="{base-val*(cell+gap)-14}" '
                     f'font-size="24" font-weight="800" text-anchor="middle" '
                     f'fill="{t["text"]}" class="mono f" '
                     f'style="animation-delay:{0.4+0.15*i:.2f}s">{val}</text>')
    parts.append(f'<text x="32" y="{h-16}" font-size="12.5" '
                 f'fill="{t["muted"]}" class="mono">real numbers only — '
                 f'no invented stars or followers</text>')
    parts.append("</svg>")
    return "".join(parts)


# ---------------------------------------------------------------- languages
def languages(t, rng):
    langs = [("HTML", 45, t["reds"][3]), ("CSS", 25, t["reds"][2]),
             ("JavaScript", 20, t["reds"][1]), ("Python", 10, t["reds"][0])]
    h = 352
    parts = [svg_open(h, t), title("languages  --100-squares", t)]
    cell, gap, ox, oy = 21, 4, 60, 76
    squares = []
    for name, pct, colour in langs:
        squares += [colour] * pct
    for i, colour in enumerate(squares):
        r, c = divmod(i, 10)
        parts.append(sq(ox + c * (cell + gap), oy + r * (cell + gap), cell,
                        colour, "p", i * 0.02, rx=4))
    lx = ox + 10 * (cell + gap) + 56
    for i, (name, pct, colour) in enumerate(langs):
        y = 108 + i * 46
        parts.append(sq(lx, y - 16, 18, colour, "p", 0.3 + i * 0.15, rx=4))
        parts.append(f'<text x="{lx+30}" y="{y}" font-size="17" '
                     f'fill="{t["text"]}" class="f" '
                     f'style="animation-delay:{0.3+i*0.15:.2f}s">{name} '
                     f'<tspan fill="{t["muted"]}">~{pct}%</tspan></text>')
    parts.append(f'<text x="{lx}" y="{108+len(langs)*46+6}" font-size="12.5" '
                 f'fill="{t["muted"]}" class="mono">each square = 1% · '
                 f'approx. split across my projects</text>')
    parts.append("</svg>")
    return "".join(parts)


# ------------------------------------------------------------------- streak
def streak(t, rng):
    h = 276
    parts = [svg_open(h, t), title("streak  contributions --year", t)]
    cell, gap, ox, oy = 11.5, 3, 52, 108
    for m, mon in enumerate(["Jan","Feb","Mar","Apr","May","Jun","Jul",
                             "Aug","Sep","Oct","Nov","Dec"]):
        parts.append(f'<text x="{ox + m*4.42*(cell+gap):.0f}" y="92" '
                     f'font-size="12" fill="{t["muted"]}" class="mono">'
                     f'{mon}</text>')
    hot_start, hot_len = 30 * 7 + 1, 21  # a 3-week "streak" that lights up
    for wk in range(53):
        for d in range(7):
            idx = wk * 7 + d
            x, y = ox + wk * (cell + gap), oy + d * (cell + gap)
            if hot_start <= idx < hot_start + hot_len:
                parts.append(sq(x, y, cell, t["reds"][3], "pu",
                                (idx - hot_start) * 0.12, rx=2.5))
            else:
                lvl = rng.choices([-1, 0, 1, 2, 3],
                                  weights=[38, 22, 20, 13, 7])[0]
                fill = t["empty"] if lvl < 0 else t["reds"][lvl]
                parts.append(sq(x, y, cell, fill, "p", wk * 0.02, rx=2.5))
    parts.append(f'<text x="52" y="{h-22}" font-size="13.5" '
                 f'fill="{t["muted"]}" class="mono">the bright run is the '
                 f'streak lighting up day by day · decorative grid, '
                 f'real one lives on my profile graph</text>')
    parts.append("</svg>")
    return "".join(parts)


# ----------------------------------------------------------------- projects
def project(t, rng, slug, name, desc, tag, live=True):
    """GitHub repo-card style: repo name + Public pill + description +
    language dot/tags, red contribution-squares art on the right."""
    h = 168
    parts = [svg_open(h, t)]
    for r in range(5):
        for c in range(9):
            lvl = rng.choices([-1, 0, 1, 2, 3], weights=[30, 25, 22, 15, 8])[0]
            fill = t["empty"] if lvl < 0 else t["reds"][lvl]
            parts.append(sq(W - 196 + c * 18, 34 + r * 18, 14, fill, "b",
                            (r + c) * 0.14, rx=3))
    # repo icon (book) + slug name in accent, like GitHub
    parts.append(f'<rect x="32" y="34" width="16" height="16" rx="3" '
                 f'fill="none" stroke="{t["muted"]}" stroke-width="2"/>'
                 f'<rect x="37" y="39" width="6" height="6" rx="1.5" '
                 f'fill="{t["accent"]}"/>')
    parts.append(f'<text x="64" y="50" font-size="21" font-weight="700" '
                 f'fill="{t["accent"]}" class="mono f">{esc(slug)}</text>')
    pill_x = 64 + len(slug) * 12.6 + 14
    parts.append(f'<rect x="{pill_x:.0f}" y="32" width="58" height="22" '
                 f'rx="11" fill="none" stroke="{t["border"]}" '
                 f'stroke-width="1.5"/>'
                 f'<text x="{pill_x+29:.0f}" y="47" font-size="12" '
                 f'text-anchor="middle" fill="{t["muted"]}" '
                 f'class="f">{"Public" if live else "Soon"}</text>')
    parts.append(f'<text x="32" y="84" font-size="15.5" font-weight="600" '
                 f'fill="{t["text"]}" class="f" '
                 f'style="animation-delay:.1s">{esc(name)}</text>')
    parts.append(f'<text x="32" y="108" font-size="14.5" fill="{t["muted"]}" '
                 f'class="f" style="animation-delay:.18s">{esc(desc)}</text>')
    badge = "[ LIVE ]" if live else "[ COMING SOON ]"
    parts.append(f'<circle cx="39" cy="132" r="7" fill="{t["accent"]}" '
                 f'class="pu"/>')
    parts.append(f'<text x="54" y="137" font-size="14" fill="{t["muted"]}" '
                 f'class="mono f" style="animation-delay:.3s">{esc(tag)}'
                 f'   <tspan fill="{t["accent"]}" font-weight="700">'
                 f'{badge}</tspan></text>')
    parts.append("</svg>")
    return "".join(parts)


PROJECTS = [
    ("modern", "modern-shopping", "Modern Shopping",
     "Clean shopping site - cart, demo checkout, dark/light theme",
     "HTML \u00b7 CSS \u00b7 JavaScript", True),
    ("kimi", "kimi-grido1-racing-systems", "KIMI - GRIDO1 Racing",
     "F1 driver site - WebGL hero, sticky-stack scroll, timeline",
     "JavaScript \u00b7 Three.js \u00b7 WebGL", True),
    ("ascii", "ascii-eyes", "ASCII Eyes",
     "Close-up eyes video turned into live 0/1 ASCII art",
     "Python \u00b7 JavaScript", True),
    ("volta", "volta-energy", "VOLTA Energy",
     "Energy-drink site - rotating 3D can, 8 flavour colour worlds",
     "Three.js \u00b7 in progress", False),
]


# -------------------------------------------------------------------- links
def link_btn(t, label, sub, colour):
    h = 96
    parts = [svg_open(h, t)]
    for i in range(3):
        parts.append(sq(34 + i * 24, 38, 18, t["reds"][i + 1], "b",
                        i * 0.3, rx=4))
    parts.append(f'<text x="122" y="46" font-size="20" font-weight="800" '
                 f'fill="{t["text"]}" class="f">{esc(label)}</text>')
    parts.append(f'<text x="122" y="72" font-size="14.5" fill="{t["muted"]}" '
                 f'class="mono f" style="animation-delay:.15s">{esc(sub)}</text>')
    parts.append(f'<text x="{W-40}" y="58" font-size="24" text-anchor="end" '
                 f'fill="{colour}" class="mono">-&gt;</text>')
    parts.append("</svg>")
    return "".join(parts)


# ------------------------------------------------------------------- footer
def footer(t, rng):
    h = 150
    parts = [svg_open(h, t)]
    parts.append(f'<text x="32" y="52" font-size="17" class="mono f">'
                 f'<tspan fill="{t["accent"]}">$</tspan>'
                 f'<tspan fill="{t["text"]}"> git push origin main</tspan></text>')
    n, cell, gap = 34, 18, 5
    for i in range(n):
        parts.append(sq(32 + i * (cell + gap), 72, cell,
                        t["reds"][min(i // 9, 3)], "p", 0.25 + i * 0.07,
                        rx=4))
    parts.append(f'<text x="32" y="128" font-size="15" class="mono f" '
                 f'style="animation-delay:2.8s">'
                 f'<tspan fill="{t["accent"]}">Everything up-to-date</tspan>'
                 f'<tspan fill="{t["muted"]}"> — thanks for visiting · '
                 f'By Rahil Garg</tspan></text>')
    parts.append("</svg>")
    return "".join(parts)


def build(theme_name):
    t = THEMES[theme_name]
    out_dir = ASSETS if theme_name == "dark" else os.path.join(ASSETS, "light")
    os.makedirs(out_dir, exist_ok=True)
    cards = {}
    rng = random.Random(20261229)
    cards["header"] = header(t, rng)
    cards["about"] = about(t, rng)
    cards["stack"] = stack(t, rng)
    cards["stats"] = stats(t, rng)
    cards["languages"] = languages(t, rng)
    cards["streak"] = streak(t, rng)
    for key, slug, name, desc, tag, live in PROJECTS:
        cards[f"project-{key}"] = project(t, rng, slug, name, desc, tag, live)
    cards["link-instagram"] = link_btn(t, "Instagram", "@rahilheree", t["accent"])
    cards["link-github"] = link_btn(t, "GitHub", "github.com/rahilgarg67-cmyk",
                                     t["accent"])
    cards["footer"] = footer(t, rng)
    for name, svg in cards.items():
        path = os.path.join(out_dir, name + ".svg")
        with open(path, "w") as f:
            f.write(svg)
        print(f"{theme_name:5s} {name:16s} {len(svg)//1024:4d} KB")
    return cards


if __name__ == "__main__":
    build("dark")
    build("light")
    print("done — cards in assets/ (dark) and assets/light/ (light)")
