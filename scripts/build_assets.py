"""Rebuild the static animated SVGs:  python3 scripts/build_assets.py"""
from pathlib import Path
from xml.sax.saxutils import escape

OUT = Path(__file__).resolve().parent.parent / "assets"
BG, PANEL, CYAN, PURPLE, TXT, DIM = "#08090D", "#111318", "#00E5FF", "#8B5CF6", "#E6E9EF", "#8A93A6"
MONO = "'JetBrains Mono','Fira Code',Consolas,Menlo,monospace"
SANS = "'Segoe UI',Inter,Helvetica,Arial,sans-serif"

def svg(name, w, h, body, css=""):
    OUT.mkdir(exist_ok=True)
    (OUT / name).write_text(
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{w}" height="{h}">'
        f'<defs><linearGradient id="g" gradientUnits="userSpaceOnUse" x1="0" y1="0" x2="{w}" y2="0">'
        f'<stop offset="0" stop-color="{CYAN}"/><stop offset="1" stop-color="{PURPLE}"/></linearGradient></defs>'
        f'<style>.m{{font-family:{MONO}}}.s{{font-family:{SANS}}}{css}'
        '@media (prefers-reduced-motion:reduce){*{animation:none!important}}</style>'
        f'{body}</svg>\n', encoding="utf-8")

def text(x, y, s, size, fill=TXT, cls="m", extra=""):
    return f'<text x="{x}" y="{y}" class="{cls}" font-size="{size}" fill="{fill}" {extra}>{escape(s)}</text>'

def banner():
    titles = ["DevOps Engineer", "Cloud Infrastructure Enthusiast", "Automation Engineer",
              "Linux &amp; Networking", "Software Developer"]
    step, total = 3, 3 * len(titles)
    pct = 100 / len(titles)
    css = (f'.r{{opacity:0;animation:r {total}s infinite}}'
           f'@keyframes r{{0%{{opacity:0}}2%,{pct-2}%{{opacity:1}}{pct}%,100%{{opacity:0}}}}'
           '.p{animation:p 1.6s ease-in-out infinite}@keyframes p{50%{opacity:.25}}'
           '.f{stroke-dasharray:6 14;animation:f 2s linear infinite}@keyframes f{to{stroke-dashoffset:-40}}'
           '.scan{animation:sc 6s linear infinite}@keyframes sc{from{transform:translateY(-10px)}to{transform:translateY(430px)}}'
           '@media (prefers-reduced-motion:reduce){.r:first-of-type{opacity:1}}')
    b = f'<rect width="900" height="420" rx="18" fill="{BG}"/>'
    for x in range(45, 900, 45):
        b += f'<path d="M{x} 0V420" stroke="{PANEL}"/>'
    for y in range(42, 420, 42):
        b += f'<path d="M0 {y}H900" stroke="{PANEL}"/>'
    b += f'<rect class="scan" width="900" height="2" fill="{CYAN}" opacity=".18"/>'
    b += f'<rect x="1" y="1" width="898" height="418" rx="17" fill="none" stroke="url(#g)" stroke-width="2"/>'
    b += text(450, 72, "// INFRASTRUCTURE · AUTOMATION · CLOUD", 19, DIM, extra='text-anchor="middle" letter-spacing="2"')
    b += text(450, 160, "ROHID STANIKZAI", 70, TXT, "s", 'text-anchor="middle" font-weight="800" letter-spacing="4"')
    b += text(450, 218, "DEVOPS ENGINEER", 34, "url(#g)", "s", 'text-anchor="middle" font-weight="600" letter-spacing="12"')
    b += text(450, 244, "in the making", 17, DIM, extra='text-anchor="middle"')
    for i, t in enumerate(titles):
        b += (f'<text x="450" y="300" class="m r" style="animation-delay:{i*step}s" font-size="28" '
              f'fill="{CYAN}" text-anchor="middle">&gt; {t}_</text>')
    b += '<path class="f" d="M60 330H840" stroke="url(#g)" stroke-width="2"/>'
    for i, (label, c) in enumerate([("LEARNING", "#22C55E"), ("BUILDING", CYAN), ("AFGHANISTAN", PURPLE)]):
        x = 150 + i * 250
        b += f'<circle class="p" style="animation-delay:{i*.4}s" cx="{x}" cy="375" r="7" fill="{c}"/>'
        b += text(x + 18, 382, label, 20)
    svg("banner.svg", 900, 420, b, css)

def terminal():
    lines = [("$ whoami", CYAN), ("rohid-stanikzai · computer science student", TXT),
             ("$ cat focus.txt", CYAN), ("devops · cloud engineering · automation", TXT),
             ("$ cat learning.txt", CYAN), ("linux · networking · git · docker · ci/cd", TXT),
             ("$ echo $GOAL", CYAN), ("reliable infrastructure, practical software", PURPLE)]
    css = '.l{opacity:0;animation:l .3s forwards}@keyframes l{to{opacity:1}}.c{animation:c 1s steps(1) infinite}@keyframes c{50%{opacity:0}}@media (prefers-reduced-motion:reduce){.l{opacity:1}}'
    b = (f'<rect width="900" height="440" rx="14" fill="{PANEL}"/><rect x="1" y="1" width="898" height="438" rx="13" fill="none" stroke="{PURPLE}" opacity=".5"/>'
         '<circle cx="30" cy="28" r="8" fill="#FF5F57"/><circle cx="56" cy="28" r="8" fill="#FEBC2E"/><circle cx="82" cy="28" r="8" fill="#28C840"/>')
    b += text(450, 35, "rohid@infra: ~", 18, DIM, extra='text-anchor="middle"') + '<path d="M0 54H900" stroke="#232733"/>'
    for i, (s, c) in enumerate(lines):
        b += f'<g class="l" style="animation-delay:{i*.7}s">{text(34, 100 + i*40, s, 25, c)}</g>'
    b += f'<rect class="c" x="34" y="405" width="14" height="22" fill="{CYAN}"/>'
    svg("terminal.svg", 900, 440, b, css)

def pipeline():
    stages = [("CODE", "write & test"), ("GIT", "version control"), ("CI/CD", "GitHub Actions"),
              ("DOCKER", "containerize"), ("DEPLOY", "release"), ("MONITOR", "observe & fix")]
    css = ('.f{stroke-dasharray:8 10;animation:f 1s linear infinite}@keyframes f{to{stroke-dashoffset:-36}}'
           '.n{animation:n 6s infinite}@keyframes n{0%,18%,100%{stroke:#2A2F3D}8%{stroke:#00E5FF}}')
    pos = [(30, 70), (345, 70), (660, 70), (660, 250), (345, 250), (30, 250)]
    b = f'<rect width="900" height="380" rx="14" fill="{BG}"/>' + text(30, 40, "$ ./pipeline --learning-path", 20, DIM)
    for d in ["M240 115H345", "M555 115H660", "M765 160V250", "M660 295H555", "M345 295H240", "M30 295H14V115H30"]:
        b += f'<path class="f" d="{d}" fill="none" stroke="url(#g)" stroke-width="3"/>'
    for i, ((x, y), (t, sub)) in enumerate(zip(pos, stages)):
        b += f'<rect class="n" style="animation-delay:{i}s" x="{x}" y="{y}" width="210" height="90" rx="10" fill="{PANEL}" stroke="#2A2F3D" stroke-width="3"/>'
        b += text(x + 105, y + 42, t, 30, TXT, extra='text-anchor="middle" font-weight="700"')
        b += text(x + 105, y + 70, sub, 17, CYAN, extra='text-anchor="middle"')
    b += text(450, 366, "feedback loop: monitor → code", 16, DIM, extra='text-anchor="middle"')
    svg("pipeline.svg", 900, 380, b, css)

def divider():
    css = '.d{animation:d 4s ease-in-out infinite alternate}@keyframes d{from{transform:translateX(0)}to{transform:translateX(780px)}}'
    svg("divider.svg", 900, 16, f'<path d="M0 8H900" stroke="url(#g)" opacity=".45"/><rect class="d" y="5" width="120" height="6" rx="3" fill="url(#g)"/>', css)

def footer():
    css = '.w{animation:w 8s linear infinite}@keyframes w{to{transform:translateX(-450px)}}'
    wave = "M0 40" + "q112.5 -34 225 0t225 0" * 4
    b = (f'<rect width="900" height="150" rx="14" fill="{BG}"/>'
         + text(450, 72, "Automate the repeatable. Understand the rest.", 27, TXT, "s", 'text-anchor="middle" font-weight="600"')
         + f'<g transform="translate(0 70)"><path class="w" d="{wave}" fill="none" stroke="url(#g)" stroke-width="3"/></g>'
         + text(450, 138, "exit 0", 17, DIM, extra='text-anchor="middle"'))
    svg("footer.svg", 900, 150, b, css)

if __name__ == "__main__":
    banner(); terminal(); pipeline(); divider(); footer()
