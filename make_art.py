"""Draw the animated SVG art of the profile README.

GitHub shows an SVG as a plain image: no scripts and no web fonts, but CSS
animation runs. So all lettering is converted to outlines here.
Run:  python make_art.py      (needs fontTools)
"""
import math
import random
from pathlib import Path

from fontTools.pens.svgPathPen import SVGPathPen
from fontTools.pens.transformPen import TransformPen
from fontTools.ttLib import TTFont

OUT = Path(__file__).parent / "assets"
VOID, ACID, PINK, BONE, SKIN, SHADE = "#07090A", "#C6FF1A", "#FF2E88", "#F2F0E4", "#8FE388", "#3F8F5B"
FONTS = {k: TTFont(f"C:/Windows/Fonts/{f}") for k, f in
         {"loud": "impact.ttf", "mono": "consolab.ttf"}.items()}
CALM = "@media (prefers-reduced-motion:reduce){*{animation:none!important}}"


def text(s, size, font="loud", track=0.0):
    """Outline of a line of text with its baseline at y=0: (path data, width)."""
    f = FONTS[font]
    glyphs, cmap, k = f.getGlyphSet(), f.getBestCmap(), size / f["head"].unitsPerEm
    pen, x = SVGPathPen(glyphs, ntos=lambda v: f"{v:.1f}".rstrip("0").rstrip(".")), 0.0
    for ch in s:
        g = glyphs[cmap[ord(ch)]]
        g.draw(TransformPen(pen, (k, 0, 0, -k, x, 0)))
        x += g.width * k + track
    return pen.getCommands(), x - track


def put(s, x, y, size, fill, font="loud", track=0.0, anchor="start"):
    d, w = text(s, size, font, track)
    x -= {"start": 0, "middle": w / 2, "end": w}[anchor]
    return f'<path transform="translate({x:.1f} {y})" fill="{fill}" d="{d}"/>'


def svg(name, w, h, label, css, body, defs=""):
    OUT.mkdir(exist_ok=True)
    (OUT / name).write_text(
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" role="img" aria-label="{label}">'
        f"<title>{label}</title><style>{css}{CALM}</style><defs>{defs}</defs>{body}</svg>", encoding="utf-8")
    print(name, (OUT / name).stat().st_size // 1024, "KB")


def stars(rng, n, w, h):
    return "".join(
        f'<circle class="tw" style="animation-delay:-{rng.uniform(0, 4):.1f}s" cx="{rng.uniform(0, w):.0f}" '
        f'cy="{rng.uniform(0, h):.0f}" r="{rng.choice([1, 1.4, 2.2])}" fill="{BONE}"/>' for _ in range(n))


TWINKLE = ".tw{animation:tw 4s ease-in-out infinite}@keyframes tw{50%{opacity:.15}}"

EYE = "M22 48C26-18 84-62 138-52C140 12 92 64 22 48Z"


def alien():
    """Alien with liberty spikes; the origin is the middle of the face."""
    spikes = []
    for i, a in enumerate(range(-60, 61, 15)):
        length = 168 - abs(a) * 0.9
        r = math.radians(a)
        bx, by = 118 * math.sin(r), -48 - 118 * math.cos(r)
        nx, ny = math.cos(r) * 25, math.sin(r) * 25
        tx, ty = bx + length * math.sin(r), by - length * math.cos(r)
        spikes.append(
            f'<g class="spike" style="animation-delay:-{i * .23:.2f}s">'
            f'<path d="M{bx - nx:.0f} {by - ny + 24:.0f}L{tx:.0f} {ty:.0f}L{bx + nx:.0f} {by + ny + 24:.0f}Z" '
            f'fill="{PINK if i % 2 == 0 else "#C4125F"}" stroke="{VOID}" stroke-width="6" stroke-linejoin="round"/></g>')
    order = [0, 8, 1, 7, 2, 6, 3, 5, 4]
    eye = (f'<g class="blink"><path d="{EYE}" fill="{VOID}"/>'
           f'<path d="M96-30C112-36 122-36 126-34C126-22 122-12 116-4C112-16 106-24 96-30Z" fill="{BONE}"/>'
           f'<path d="M40 40C62 44 84 38 100 24" fill="none" stroke="{ACID}" stroke-width="5" stroke-linecap="round"/></g>')
    studs = "".join(f'<path d="M{x - 13} 238L{x} {206 - (4 if x == 0 else 0)}L{x + 13} 238Z" fill="{BONE}" '
                    f'stroke="{VOID}" stroke-width="4"/>' for x in range(-60, 61, 30))
    jacket = (
        f'<path d="M-62 232C-150 246-226 276-262 400L262 400C226 276 150 246 62 232L0 320Z" fill="#161B1A" stroke="{ACID}" stroke-width="5"/>'
        f'<path d="M-62 232L-120 330L-46 330L0 400L46 330L120 330L62 232L0 330Z" fill="#232B28" stroke="{ACID}" stroke-width="5" stroke-linejoin="round"/>'
        + "".join(f'<path d="M{s * x} {y}l9-13 9 13-9 7z" fill="{BONE}"/>' for s in (1, -1)
                  for x, y in ((150, 300), (176, 318), (200, 340), (170, 350)))
        + f'<circle cx="-150" cy="360" r="17" fill="{PINK}"/><path d="M-158 352l16 16m0-16l-16 16" stroke="{VOID}" stroke-width="5"/>')
    return f"""
<g class="bob">
 {jacket}
 <path d="M-46 130L-52 262L52 262L46 130Z" fill="{SHADE}"/>
 {studs}<rect x="-76" y="234" width="152" height="24" rx="6" fill="#050606" stroke="{BONE}" stroke-width="3"/>
 {''.join(spikes[i] for i in order)}
 <path d="M0-176C112-176 168-98 157-14C148 62 70 150 0 190C-70 150-148 62-157-14C-168-98-112-176 0-176Z" fill="{SKIN}" stroke="{VOID}" stroke-width="7"/>
 <path d="M0-176C112-176 168-98 157-14C148 62 70 150 0 190C60 120 118 50 118-30C118-110 70-160 0-176Z" fill="{SHADE}" opacity=".55"/>
 {eye}<g transform="scale(-1 1)">{eye}</g>
 <path d="M-9 84l4 9M9 84l-4 9" stroke="{VOID}" stroke-width="6" stroke-linecap="round"/>
 <path d="M6 92a10 11 0 1 1-13 2" fill="none" stroke="{BONE}" stroke-width="5" stroke-linecap="round"/>
 <path d="M-32 134C-10 146 18 142 40 122" fill="none" stroke="{VOID}" stroke-width="7" stroke-linecap="round"/>
 <path d="M-18 130l-4 18M2 134l0 18M22 126l6 16" stroke="{VOID}" stroke-width="5" stroke-linecap="round"/>
 <g transform="translate(58 -92) rotate(24)" fill="none" stroke="{BONE}" stroke-width="6" stroke-linecap="round">
  <path d="M-34 0L30 0M-34 0C-46 0-46 18-34 18L22 18"/><path d="M22 10h16v16h-16z" fill="{BONE}"/></g>
</g>"""


def hero():
    rng = random.Random(82)
    word, w = text("MUSADDIQ", 214, track=14)
    k = 640 / w
    name = f'<path transform="translate(56 300) scale({k:.4f} 1)" d="{word}"/>'
    bands = [(90, 73), (162, 41), (202, 53), (254, 86)]
    clips = "".join(f'<clipPath id="b{i}"><rect x="0" y="{y}" width="800" height="{h}"/></clipPath>'
                    for i, (y, h) in enumerate(bands))
    dots = (f'<pattern id="dots" width="16" height="16" patternUnits="userSpaceOnUse" patternTransform="rotate(28)">'
            f'<circle cx="8" cy="8" r="4.6" fill="{VOID}"/></pattern>')
    burst = " ".join(f"{(238 if i % 2 else 196 + rng.uniform(-14, 14)) * math.cos(i * math.pi / 22):.0f},"
                     f"{(238 if i % 2 else 196 + rng.uniform(-14, 14)) * math.sin(i * math.pi / 22):.0f}" for i in range(44))
    slices = "".join(f'<g clip-path="url(#b{i})"><g class="slice s{i}" fill="{BONE}">{name}</g></g>' for i in range(4))
    css = TWINKLE + f"""
.bob{{animation:bob 5s ease-in-out infinite}}@keyframes bob{{50%{{transform:translateY(-9px)}}}}
.spike{{transform-box:fill-box;transform-origin:50% 100%;animation:sp 2.1s ease-in-out infinite}}@keyframes sp{{50%{{transform:rotate(2.5deg) scaleY(1.05)}}}}
.blink{{transform-origin:0 0;animation:bl 5.5s infinite}}@keyframes bl{{0%,93%,100%{{transform:scaleY(1)}}96%{{transform:scaleY(.06)}}}}
.burst{{animation:spin 60s linear infinite}}@keyframes spin{{to{{transform:rotate(360deg)}}}}
.gp{{animation:gp 4.2s steps(1) infinite}}.ga{{animation:ga 4.2s steps(1) infinite}}
@keyframes gp{{0%,100%{{transform:translate(-7px,5px)}}84%{{transform:translate(-24px,3px)}}88%{{transform:translate(12px,-4px)}}92%{{transform:translate(-7px,5px)}}}}
@keyframes ga{{0%,100%{{transform:translate(7px,-5px)}}84%{{transform:translate(26px,-2px)}}88%{{transform:translate(-14px,6px)}}92%{{transform:translate(7px,-5px)}}}}
.slice{{animation:sl 4.2s steps(1) infinite}}.s1{{animation-name:sr}}.s3{{animation-name:sr;animation-delay:.08s}}
@keyframes sl{{0%,100%{{transform:none}}84%{{transform:translateX(-20px)}}87%{{transform:translateX(9px)}}91%{{transform:none}}}}
@keyframes sr{{0%,100%{{transform:none}}84%{{transform:translateX(28px)}}87%{{transform:translateX(-12px)}}91%{{transform:none}}}}
"""
    body = f"""<rect width="1200" height="480" fill="{VOID}"/>{stars(rng, 70, 1200, 480)}
<g transform="translate(950 262)"><g class="burst"><polygon points="{burst}" fill="{ACID}"/><polygon points="{burst}" fill="url(#dots)" opacity=".28"/></g></g>
<g transform="translate(950 240) scale(.76)">{alien()}</g>
<g class="gp" fill="{PINK}">{name}</g><g class="ga" fill="{ACID}">{name}</g>{slices}
<g transform="translate(58 336) rotate(-2)"><rect width="{text("NOT FROM AROUND HERE", 43, track=1.6)[1] + 34:.0f}" height="58" fill="{PINK}"/>{put("NOT FROM AROUND HERE", 17, 45, 43, VOID, track=1.6)}</g>
{put("BANGALORE, EARTH (FOR NOW)", 60, 440, 29, ACID, "mono")}"""
    svg("hero.svg", 1200, 480, "Musaddiq. Not from around here. An alien with a pink mohawk, blinking.", css, body, clips + dots)


def abduction():
    rng = random.Random(7)
    x, sky = 0, "M0 300"
    while x < 1200:
        w, h = rng.randint(34, 86), rng.randint(28, 104)
        sky += f"V{300 - h}H{min(x + w, 1200)}"
        x += w
    windows = "".join(f'<rect x="{rng.randint(6, 1190)}" y="{rng.randint(250, 290)}" width="5" height="7" fill="{ACID}"/>' for _ in range(60))
    glyphs = "".join(
        f'<g class="up" style="animation-delay:-{i * .75:.2f}s"><g transform="translate({gx} 0) rotate({rot})">'
        f'{put(s, 0, 0, 40, c, "mono", anchor="middle")}</g></g>'
        for i, (s, gx, rot, c) in enumerate([("{", -34, -14, BONE), (";", 26, 10, PINK), ("}", -8, 18, BONE),
                                             ("</>", 14, -8, PINK), ("[ ]", -26, 9, BONE), ("()", 30, -16, PINK)]))
    lights = "".join(f'<circle class="lamp" style="animation-delay:-{i * .2:.1f}s" cx="{cx}" cy="{cy}" r="7" fill="{PINK}"/>'
                     for i, (cx, cy) in enumerate([(-84, 5), (-44, 14), (0, 17), (44, 14), (84, 5)]))
    css = TWINKLE + """
.fly{animation:fly 16s ease-in-out infinite alternate}@keyframes fly{from{transform:translateX(190px)}to{transform:translateX(1010px)}}
.hov{animation:hov 1.6s ease-in-out infinite alternate}@keyframes hov{from{transform:translateY(-5px) rotate(-3deg)}to{transform:translateY(5px) rotate(3deg)}}
.beam{animation:beam .9s steps(3) infinite alternate}@keyframes beam{from{opacity:.34}to{opacity:.5}}
.lamp{animation:lamp 1s steps(2) infinite}@keyframes lamp{50%{opacity:.15}}
.up{animation:up 4.5s linear infinite}@keyframes up{from{transform:translateY(276px) scale(1);opacity:0}12%{opacity:1}85%{opacity:1}to{transform:translateY(98px) scale(.25);opacity:0}}
"""
    body = f"""<rect width="1200" height="300" fill="{VOID}"/>{stars(rng, 55, 1200, 200)}
<path d="{sky}V300Z" fill="#16231D"/>{windows}
<g class="fly"><path class="beam" d="M-46 84L-112 300L112 300L46 84Z" fill="{ACID}"/>{glyphs}
<g transform="translate(0 66)"><g class="hov"><path d="M-52-6C-52-62 52-62 52-6Z" fill="{BONE}" opacity=".9"/>
<path d="M0-40C15-40 20-28 17-19C14-10 6-4 0-4C-6-4-14-10-17-19C-20-28-15-40 0-40Z" fill="{SHADE}"/><path d="M-14-22l10 7M14-22l-10 7" stroke="{VOID}" stroke-width="6" stroke-linecap="round"/>
<path d="M0-38l-9-13 7 4 2-12 3 12 7-4z" fill="{PINK}"/>
<ellipse cy="4" rx="124" ry="25" fill="#26332D" stroke="{ACID}" stroke-width="5"/>{lights}</g></g></g>"""
    svg("abduction.svg", 1200, 300, "A flying saucer beams up brackets and semicolons from a city.", css, body)


def tape():
    def strip(words, colour, ink, y, rot, cls):
        d, w = text(words, 46, track=2)
        w += 2
        n = math.ceil(1500 / w) + 1
        ident = cls + "t"
        run = "".join(f'<use href="#{ident}" x="{i * w:.1f}"/>' for i in range(n))
        css = f".{cls}{{animation:{cls} {w / 55:.0f}s linear infinite}}@keyframes {cls}{{to{{transform:translateX(-{w:.1f}px)}}}}"
        return css, f'<path id="{ident}" d="{d}"/>', (
            f'<g transform="translate(600 {y}) rotate({rot})"><rect x="-660" y="-33" width="1320" height="66" fill="{colour}"/>'
            f'<g transform="translate(-660 19)" fill="{ink}"><g class="{cls}">{run}</g></g></g>')
    a = strip("PYTHON  //  COMPUTER VISION  //  JAVA  //  RAG AGENTS  //  JUPYTER  //  ", ACID, VOID, 139, 1.6, "ta")
    b = strip("BREAK THINGS  ×  FIX THEM AGAIN  ×  STAY WEIRD  ×  ", PINK, VOID, 61, -1.6, "tb")
    svg("tape.svg", 1200, 200, "Python, computer vision, Java, RAG agents, Jupyter. Break things, fix them again, stay weird.",
        a[0] + b[0], f'<rect width="1200" height="200" fill="{VOID}"/>{b[2]}{a[2]}', a[1] + b[1])


def jar(name, colour, title, lines, creature, css, label):
    body = f"""<rect width="400" height="500" fill="{VOID}"/>
<rect x="6" y="6" width="388" height="488" fill="none" stroke="{colour}" stroke-width="6" stroke-dasharray="26 9"/>
<g transform="translate(200 175)"><path d="M-92-100H92C112-92 118-76 118-56V104C118 122 106 130 90 130H-90C-106 130-118 122-118 104V-56C-118-76-112-92-92-100Z" fill="#101a16"/>
<path d="M-118-40H118V104C118 122 106 130 90 130H-90C-106 130-118 122-118 104Z" fill="{colour}" opacity=".2"/>
{''.join(f'<circle class="bub" style="animation-delay:-{i * .9:.1f}s" cx="{bx}" cy="112" r="{r}" fill="none" stroke="{colour}" stroke-width="3"/>' for i, (bx, r) in enumerate([(-86, 6), (-60, 4), (78, 7), (94, 4)]))}
<g class="float">{creature}</g>
<path d="M-92-100H92C112-92 118-76 118-56V104C118 122 106 130 90 130H-90C-106 130-118 122-118 104V-56C-118-76-112-92-92-100Z" fill="none" stroke="{BONE}" stroke-width="6"/>
<rect x="-100" y="-134" width="200" height="34" rx="5" fill="{colour}"/><path d="M-98-56V44" stroke="{BONE}" stroke-width="7" stroke-linecap="round" opacity=".7"/></g>
{put(title, 200, 382, 46, colour, track=1, anchor="middle")}
{''.join(put(t, 200, 422 + i * 32, 23, BONE, "mono", anchor="middle") for i, t in enumerate(lines))}"""
    svg(name, 400, 500, label, """
.float{animation:fl 4s ease-in-out infinite alternate}@keyframes fl{from{transform:translateY(-7px) rotate(-3deg)}to{transform:translateY(9px) rotate(3deg)}}
.bub{animation:bub 3.6s linear infinite}@keyframes bub{from{transform:none;opacity:1}to{transform:translateY(-146px);opacity:0}}""" + css, body)


def jars():
    face = f"""<path d="M0-66C44-66 62-36 58-4C54 36 24 66 0 74C-24 66-54 36-58-4C-62-36-44-66 0-66Z" fill="{SKIN}"/>
<path d="M12 14C16-10 36-22 50-18C50 4 34 20 12 14ZM-12 14C-16-10-36-22-50-18C-50 4-34 20-12 14Z" fill="{VOID}"/>
<path class="m1" d="M-20 42C-8 54 8 54 20 42" fill="none" stroke="{VOID}" stroke-width="6" stroke-linecap="round"/>
<path class="m2" d="M-20 52C-8 40 8 40 20 52" fill="none" stroke="{VOID}" stroke-width="6" stroke-linecap="round"/>
<path d="M-76-52V-78H-50M76-52V-78H50M-76 62V88H-50M76 62V88H50" fill="none" stroke="{PINK}" stroke-width="6"/>
<path class="scan" d="M-72-66H72" stroke="{PINK}" stroke-width="5"/>"""
    jar("face.svg", PINK, "FACE-DETECTION", ["READS HUMAN EMOTION", "CNN + VGG16"], face,
        ".m1{animation:m 4s steps(1) infinite}.m2{opacity:0;animation:m 4s steps(1) -2s infinite}@keyframes m{0%{opacity:1}50%,100%{opacity:0}}"
        ".scan{animation:sc 2.6s ease-in-out infinite alternate}@keyframes sc{to{transform:translateY(142px)}}",
        "Face-detection: facial emotion notebooks with CNN and VGG16")
    brain = f"""<path d="M-4-52C-30-66-58-50-58-26C-82-14-80 20-60 30C-56 56-26 64-4 50Z" fill="{PINK}"/><path d="M4-52C30-66 58-50 58-26C82-14 80 20 60 30C56 56 26 64 4 50Z" fill="#C4125F"/>
<path d="M-20-36C-38-30-34-14-20-12M-52 2C-36-4-26 8-34 20M-18 14C-6 22-14 38-26 36M20-36C38-30 34-14 20-12M52 2C36-4 26 8 34 20M18 14C6 22 14 38 26 36" fill="none" stroke="{VOID}" stroke-width="5" stroke-linecap="round"/>
<path class="zap" d="M-92-34l18 8-10 8 20 8M92-34l-18 8 10 8-20 8" fill="none" stroke="{ACID}" stroke-width="5" stroke-linejoin="round"/>
<path d="M-20 56C-26 76-10 80-16 98M0 54C-4 74 8 82 2 102M20 56C26 76 12 82 20 96" fill="none" stroke="{PINK}" stroke-width="6" stroke-linecap="round"/>"""
    jar("learning.svg", ACID, "LEARNING", ["BRAIN ON THE LOOSE", "RAG AGENTS + NLP"], brain,
        ".zap{animation:z .7s steps(2) infinite}@keyframes z{50%{opacity:0}}", "Learning: experiments with RAG agents and NLP")
    cup = f"""<path d="M-50-14H42V34C42 62 22 74-4 74C-30 74-50 62-50 34Z" fill="{BONE}"/><path d="M42 0C76-6 76 48 40 44" fill="none" stroke="{BONE}" stroke-width="10"/>
<ellipse cx="-4" cy="-14" rx="46" ry="11" fill="#5a2c16"/>
<g class="ten"><path d="M-22-14C-40-44-6-50-22-84C-2-64 8-40-6-14Z" fill="{SKIN}"/><circle cx="-18" cy="-36" r="4" fill="{SHADE}"/><circle cx="-12" cy="-52" r="3" fill="{SHADE}"/></g>
<g class="ten t2"><path d="M4-14C22-34 0-50 28-70C22-46 40-34 22-14Z" fill="{SKIN}"/><circle cx="18" cy="-34" r="4" fill="{SHADE}"/></g>
<path d="M-32 20C-30 6-18 0-8 3C-8 16-18 26-32 20ZM24 20C22 6 10 0 0 3C0 16 10 26 24 20Z" fill="{VOID}"/><path d="M-16 46C-8 52 0 52 8 46" fill="none" stroke="{VOID}" stroke-width="5" stroke-linecap="round"/>"""
    jar("bajaj.svg", BONE, "BAJAJCHALLENGE", ["HAUNTED COFFEE", "JAVA"], cup,
        ".ten{transform-box:fill-box;transform-origin:50% 100%;animation:t 1.8s ease-in-out infinite alternate}.t2{animation-delay:-.9s}@keyframes t{from{transform:rotate(-9deg)}to{transform:rotate(9deg)}}",
        "BajajChallenge: a Java project")


if __name__ == "__main__":
    hero()
    abduction()
    tape()
    jars()
