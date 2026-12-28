"""Rebuild the animated SVG art:  python3 scripts/build_assets.py
Needs fontTools and Inter (pre-rendered output is committed, so CI never runs this)."""
import math, random
from pathlib import Path
from xml.sax.saxutils import escape
from fontTools.ttLib import TTFont
from fontTools.pens.svgPathPen import SVGPathPen

ROOT = Path(__file__).resolve().parent.parent
BG, PANEL, LINE, TXT, DIM, CYAN, VIO = "#08090D", "#111318", "#232733", "#E8EBF2", "#8B93A7", "#00E5FF", "#8B5CF6"
FONT = TTFont("/usr/share/fonts/opentype/inter/InterDisplay-Black.otf")
MONO = "ui-monospace,'JetBrains Mono',Consolas,Menlo,monospace"
RM = "@media (prefers-reduced-motion:reduce){*{animation:none!important}}"

def word(s, x, y, size, attrs, track=-0.03, cls=None):
    """Text as outlines, so the typography is identical on every device."""
    gs, cmap = FONT.getGlyphSet(), FONT.getBestCmap()
    k, pen_x, out = size / FONT["head"].unitsPerEm, x, []
    for i, ch in enumerate(s):
        name = cmap[ord(ch)]
        pen = SVGPathPen(gs); gs[name].draw(pen)
        path = f'<path d="{pen.getCommands()}" transform="translate({pen_x:.1f} {y}) scale({k:.5f} {-k:.5f})"/>'
        out.append(f'<g class="{cls}" style="animation-delay:{i*.06:.2f}s">{path}</g>' if cls else path)
        pen_x += gs[name].width * k + track * size
    return f'<g {attrs}>{"".join(out)}</g>'

def mono(x, y, s, size=20, fill=DIM, extra=""):
    return f'<text x="{x}" y="{y}" font-family="{MONO}" font-size="{size}" fill="{fill}" {extra}>{escape(s)}</text>'

def save(path, w, h, body, css=""):
    p = ROOT / path; p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{w}" height="{h}">'
        f'<defs><linearGradient id="g" x1="0" y1="0" x2="1" y2="1"><stop stop-color="{CYAN}"/><stop offset="1" stop-color="{VIO}"/></linearGradient>'
        f'<radialGradient id="a"><stop stop-color="{VIO}" stop-opacity=".38"/><stop offset="1" stop-color="{VIO}" stop-opacity="0"/></radialGradient></defs>'
        f'<style>{css}{RM}</style><rect width="{w}" height="{h}" fill="{BG}"/>{body}</svg>\n', encoding="utf-8")

def cube(cx, cy, a, h, i):
    """isometric server slab"""
    b = a / 2
    top = f"M{cx} {cy-b}L{cx+a} {cy}L{cx} {cy+b}L{cx-a} {cy}Z"
    left = f"M{cx-a} {cy}L{cx} {cy+b}V{cy+b+h}L{cx-a} {cy+h}Z"
    right = f"M{cx+a} {cy}L{cx} {cy+b}V{cy+b+h}L{cx+a} {cy+h}Z"
    leds = "".join(f'<circle class="led" style="animation-delay:{(i+j)*.37:.2f}s" cx="{cx-a+22+j*16}" cy="{cy+h*.5+11+j*8}" r="3.5" fill="{CYAN}"/>' for j in range(3))
    return (f'<g class="bob" style="animation-delay:{i*.35}s"><path d="{left}" fill="#0d0f15" stroke="{LINE}"/><path d="{right}" fill="#151824" stroke="{LINE}"/>'
            f'<path d="{top}" fill="{PANEL}" stroke="url(#g)" stroke-width="1.6"/>{leds}</g>')

def hero():
    random.seed(7)
    css = (".c{animation:up .9s cubic-bezier(.2,.8,.2,1) both}@keyframes up{from{opacity:0;transform:translateY(40px)}}"
           ".bob{animation:bob 4s ease-in-out infinite}@keyframes bob{50%{transform:translateY(-9px)}}"
           ".led{animation:led 1.3s steps(1) infinite}@keyframes led{50%{opacity:.15}}"
           ".wire{stroke-dasharray:3 13;animation:w 1.6s linear infinite}@keyframes w{to{stroke-dashoffset:-32}}"
           ".tw{animation:t 5s ease-in-out infinite}@keyframes t{50%{opacity:.1}}"
           ".r{opacity:0;animation:r 12s infinite}@keyframes r{0%{opacity:0}3%,22%{opacity:1}25%,100%{opacity:0}}"
           "@media (prefers-reduced-motion:reduce){.r.first{opacity:1}}")
    b = '<circle cx="640" cy="560" r="330" fill="url(#a)"/>'
    for _ in range(70):
        b += f'<circle class="tw" style="animation-delay:{random.random()*5:.1f}s" cx="{random.randint(0,800)}" cy="{random.randint(0,860)}" r="{random.random()*1.6+.4:.1f}" fill="{DIM}"/>'
    b += mono(48, 70, "ROHID://OS", 22, TXT) + mono(752, 70, "AFGHANISTAN", 22, DIM, 'text-anchor="end"')
    b += f'<path d="M48 94H752" stroke="{LINE}"/>'
    b += word("ROHID", 40, 250, 168, f'fill="{TXT}"', cls="c")
    b += word("STANIKZAI", 44, 372, 124, f'fill="none" stroke="{TXT}" stroke-width="14"', track=-0.02, cls="c")
    b += mono(48, 440, "DEVOPS ENGINEER IN THE MAKING", 29, CYAN, 'letter-spacing="3"')
    for i, t in enumerate(["cloud infrastructure", "automation", "linux & networking", "software development"]):
        b += f'<text x="48" y="490" class="r{" first" if i == 0 else ""}" style="animation-delay:{i*3}s" font-family="{MONO}" font-size="24" fill="{DIM}">&gt; {escape(t)}_</text>'
    # infrastructure sculpture
    for d in ["M150 640H300L400 700", "M660 590H600L470 672", "M130 790H280L390 744", "M690 790H560L450 752"]:
        b += f'<path d="{d}" fill="none" stroke="{LINE}" stroke-width="2"/><path class="wire" d="{d}" fill="none" stroke="{CYAN}" stroke-width="3"/>'
    for i, cy in enumerate([750, 690, 630]):
        b += cube(420, cy, 130, 30, i)
    for x, y, t in [(48, 647, "git push"), (752, 596, "container"), (48, 797, "linux"), (752, 797, "monitor")]:
        b += mono(x, y, t, 22, TXT, 'text-anchor="end"' if x > 400 else "") 
    save("assets/hero/hero.svg", 800, 860, b, css)

def cta():
    css = ".s{animation:s 3s ease-in-out infinite}@keyframes s{0%{transform:translateX(-260px)}60%,100%{transform:translateX(860px)}}.a{animation:a 1.2s ease-in-out infinite}@keyframes a{50%{transform:translateX(12px)}}"
    b = (f'<rect x="2" y="2" width="796" height="146" fill="{PANEL}" stroke="url(#g)" stroke-width="3"/>'
         f'<rect class="s" x="0" y="4" width="110" height="142" fill="{CYAN}" opacity=".07" transform="skewX(-20)"/>'
         + word("ENTER THE PORTFOLIO", 40, 78, 46, f'fill="{TXT}"', track=-0.01)
         + mono(42, 118, "interactive command center · skill map · lab", 21, CYAN)
         + f'<path class="a" d="M715 75h45m-18-18l18 18-18 18" fill="none" stroke="{TXT}" stroke-width="5"/>')
    save("assets/hero/enter.svg", 800, 150, b, css)

def title(name, num, text):
    css = ".l{animation:l 4s ease-in-out infinite alternate}@keyframes l{to{transform:translateX(600px)}}"
    b = (mono(4, 34, num, 24, VIO) + word(text, 70, 52, 48, f'fill="{TXT}"')
         + f'<path d="M0 80H800" stroke="{LINE}"/><rect class="l" y="78" width="200" height="4" fill="url(#g)"/>')
    save(f"assets/illustrations/title-{name}.svg", 800, 92, b, css)

def system_map():
    css = (".o{transform-origin:400px 400px;animation:o 60s linear infinite}.i{animation-duration:40s;animation-direction:reverse}@keyframes o{to{transform:rotate(360deg)}}"
           ".n{transform-box:fill-box;transform-origin:center;animation:o 60s linear infinite reverse}.m{animation-duration:40s;animation-direction:normal}")
    b = '<circle cx="400" cy="400" r="190" fill="url(#a)"/>'
    for r, items, ring, dash, color, nr in [
        (175, ["Python", "Java", "JS", "C++", "PHP", "MySQL", "MSSQL", "Git", "Win"], "o i", "", CYAN, 37),
        (325, ["Linux", "Docker", "CI/CD", "Network", "Cloud", "Monitor"], "o", ' stroke-dasharray="5 7"', VIO, 56)]:
        b += f'<circle cx="400" cy="400" r="{r}" fill="none" stroke="{LINE}" stroke-width="2"{dash}/><g class="{ring}">'
        for i, name in enumerate(items):
            a = i / len(items) * 2 * math.pi - math.pi / 2
            x, y = 400 + r * math.cos(a), 400 + r * math.sin(a)
            b += (f'<g class="n{" m" if "i" in ring else ""}"><circle cx="{x:.0f}" cy="{y:.0f}" r="{nr}" fill="{PANEL}" stroke="{color}" stroke-width="2"{dash}/>'
                  + mono(f"{x:.0f}", f"{y+7:.0f}", name, 20 if nr < 50 else 22, TXT, 'text-anchor="middle"') + "</g>")
        b += "</g>"
    b += word("CORE", 335, 415, 50, f'fill="{TXT}"')
    b += (f'<path d="M20 780h50" stroke="{CYAN}" stroke-width="3"/>' + mono(82, 787, "in use", 24, TXT)
          + f'<path d="M620 780h50" stroke="{VIO}" stroke-width="3" stroke-dasharray="6 5"/>' + mono(682, 787, "learning", 24, TXT))
    save("assets/illustrations/system-map.svg", 800, 800, b, css)

def art(key, label, draw):
    css = (".f{stroke-dasharray:6 14;animation:f 1.5s linear infinite}@keyframes f{to{stroke-dashoffset:-40}}"
           ".p{animation:p 2.4s ease-in-out infinite}@keyframes p{50%{opacity:.25}}"
           ".y{animation:y 3s ease-in-out infinite}@keyframes y{50%{transform:translateY(-14px)}}")
    b = '<circle cx="560" cy="140" r="340" fill="url(#a)"/>'
    b += "".join(f'<path d="M{x} 0V500" stroke="{PANEL}"/>' for x in range(50, 800, 50))
    b += "".join(f'<path d="M0 {y}H800" stroke="{PANEL}"/>' for y in range(50, 500, 50))
    save(f"portfolio/assets/art/{key}.svg", 800, 500, b + draw() + mono(32, 470, label, 22, TXT), css)

S = lambda c=CYAN, w=3: f'fill="none" stroke="{c}" stroke-width="{w}"'
def a_profile():
    pts = [(160, 250), (320, 150), (320, 350), (480, 250), (640, 160), (640, 340)]
    o = "".join(f'<path class="f" d="M{pts[i][0]} {pts[i][1]}L{pts[j][0]} {pts[j][1]}" {S()}/>' for i, j in [(0,1),(0,2),(1,3),(2,3),(3,4),(3,5)])
    return o + "".join(f'<circle class="p" style="animation-delay:{i*.3}s" cx="{x}" cy="{y}" r="28" fill="{PANEL}" stroke="{VIO}" stroke-width="4"/>' for i,(x,y) in enumerate(pts))
def a_java():
    o = f'<path class="y" d="M290 230h190v70a95 95 0 01-190 0zM480 250h30a35 35 0 010 70h-40" {S(TXT,5)}/>'
    return o + "".join(f'<path class="f" d="M{x} 210c-30-35 30-55 0-100" {S(CYAN,5)}/>' for x in (335, 385, 435))
def a_clinic():
    o = "".join(f'<circle cx="400" cy="240" r="{r}" {S(LINE,2)}/>' for r in (60, 110, 160))
    return o + f'<circle class="f" cx="400" cy="240" r="190" {S(VIO)}/><path class="f" d="M80 240H310l25-60 40 130 35-105 20 35H720" {S(CYAN,5)}/>'
def a_query():
    o = "".join(f'<path class="y" style="animation-delay:{i*.3}s" d="M150 {140+i*80}a90 30 0 00180 0v55a90 30 0 01-180 0z" {S(VIO)}/>' for i in range(3))
    return o + "".join(f'<rect class="p" style="animation-delay:{i*.25}s" x="420" y="{140+i*48}" width="{[260,190,230,150,210][i]}" height="18" fill="url(#g)"/>' for i in range(5))
def a_peer():
    o = f'<path class="f" d="M190 220Q400 80 610 220" {S()}/><path class="f" d="M610 280Q400 420 190 280" {S(VIO)}/>'
    return o + "".join(f'<circle cx="{x}" cy="250" r="72" fill="{PANEL}" stroke="{TXT}" stroke-width="4"/><circle class="p" cx="{x}" cy="250" r="18" fill="{CYAN}"/>' for x in (190, 610))
def a_weather():
    o = f'<circle class="p" cx="300" cy="190" r="80" fill="url(#g)"/><path class="y" d="M300 330a60 60 0 0110-118 85 85 0 01160 10 55 55 0 015 108z" fill="{PANEL}" stroke="{TXT}" stroke-width="4"/>'
    return o + f'<path class="f" d="M80 400l90-35 90 20 90-60 90 30 90-70 90 25 100-60" {S()}/>'
def a_type():
    o = ""
    for r, row in enumerate(["ضصثقفغعه", "شسیبلاتن", "ظطزرذدپو"]):
        for i, ch in enumerate(row):
            x, y = 130 + i * 68 + r * 16, 130 + r * 82
            o += f'<g class="p" style="animation-delay:{((i*3+r*5)%11)*.2:.1f}s"><rect x="{x}" y="{y}" width="58" height="68" rx="6" fill="{PANEL}" stroke="{VIO}" stroke-width="2"/>' + mono(x+29, y+45, ch, 28, CYAN, 'text-anchor="middle"') + "</g>"
    return o
def a_piano():
    o = "".join(f'<rect x="{160+i*40}" y="220" width="37" height="190" fill="{TXT}" class="{"p" if i%3==0 else ""}" style="animation-delay:{i*.15}s"/>' for i in range(12))
    o += "".join(f'<rect x="{185+i*40}" y="220" width="27" height="115" fill="{BG}"/>' for i in range(11) if i % 7 not in (2, 6))
    return o + f'<path class="f" d="M80 130q40-90 80 0t80 0t80 0t80 0t80 0t80 0t80 0t80 0" {S()}/>'
def a_nebula():
    random.seed(3)
    o = "".join(f'<circle class="p" style="animation-delay:{random.random()*2:.1f}s" cx="{random.randint(20,780)}" cy="{random.randint(20,430)}" r="{random.random()*3+1:.1f}" fill="{TXT}"/>' for _ in range(60))
    o += f'<path class="y" d="M400 270l45 110-45-25-45 25z" fill="url(#g)"/><path class="f" d="M400 260V60" {S(CYAN,6)}/>'
    return o + "".join(f'<path class="y" style="animation-delay:{i*.5}s" d="M{x} {y}l28 16v30l-28 16-28-16v-30z" {S(VIO,4)}/>' for i,(x,y) in enumerate([(230,90),(590,120),(520,40)]))

if __name__ == "__main__":
    hero(); cta(); system_map()
    title("ecosystem", "01", "Technology orbit"); title("lab", "02", "Project lab"); title("signal", "03", "Live signal"); title("contact", "04", "Open channel")
    for key, label, fn in [("profile","identity.system",a_profile),("java","java_projects",a_java),("clinic","radiology.center",a_clinic),("query","querydeck",a_query),
                           ("peer","peivand",a_peer),("weather","rasadkhaneh",a_weather),("type","typemaster",a_type),("piano","grand.piano",a_piano),("nebula","nebula.striker",a_nebula)]:
        art(key, label, fn)
    save("portfolio/assets/favicon.svg", 64, 64, word("R", 14, 48, 46, f'fill="{CYAN}"'))
