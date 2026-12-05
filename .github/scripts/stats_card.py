"""Fetch the profile widgets (yeblu palette) and restyle them as mica/acrylic glass, in a dark and a light variant.

Usage: stats_card.py [outdir]  -> writes outdir/<name>-dark.svg and outdir/<name>-light.svg
The glass is simulated in SVG: blurred colour blobs (the "wallpaper"), a tint, grain, a sheen and a glowing olive border.
"""
import re, sys, urllib.parse, urllib.request

USER = "Chan-28"
WAKA = "b9b5cea6-ec2f-437a-b62a-e756ec524c53"
OUTDIR = sys.argv[1] if len(sys.argv) > 1 else "assets"
GSE = "https://github-stats-extended.vercel.app/api"

# per-mode palette: glass + text colours used to ask the services for matching card colours
MODES = {
    "dark": dict(tint="#002046", tint_op=".58", sheen=".24", grain="#ffffff", grain_op=".20", border="#b8c92b", hl="#ffffff", hl_op=".55",
                 blobs=[("#ffff00", ".60"), ("#b8c92b", ".55"), ("#2f7fd0", ".80")],
                 title="ffff00", text="ffffff", icon="ffff00", ring="ffff00", sub="d6e4f5", line="#ffffff"),
    "light": dict(tint="#f2f7fd", tint_op=".52", sheen=".85", grain="#1c4a7a", grain_op=".17", border="#8fa012", hl="#ffffff", hl_op=".95",
                  blobs=[("#ffff00", ".80"), ("#b8c92b", ".70"), ("#5aa5ea", ".75")],
                  title="1c4a7a", text="002046", icon="5b6a00", ring="1c4a7a", sub="1c4a7a", line="#1c4a7a"),
}


def card_urls(name, m):
    c = MODES[m]
    gse_colors = f"&title_color={c['title']}&text_color={c['text']}&icon_color={c['icon']}&ring_color={c['ring']}&theme=yeblu&hide_border=true"
    if name == "stats":
        return f"{GSE}?username={USER}&hide_title=true&show_icons=true&include_all_commits=true{gse_colors}"
    if name == "langs":
        return f"{GSE}/top-langs?username={USER}&layout=compact&langs_count=6{gse_colors}"
    if name == "waka":
        return f"{GSE}/wakatime?username={WAKA}&langs_count=5&display_format=percent{gse_colors}"
    if name == "streak":
        return ("https://streak-stats.demolab.com/?user=" + USER + "&hide_border=true&background=00000000"
                f"&ring={c['ring']}&fire={c['icon'] if m == 'light' else 'ffff00'}&currStreakNum={c['text']}&currStreakLabel={c['title']}"
                f"&sideNums={c['text']}&sideLabels={c['sub']}&dates={c['sub']}")
    if name == "trophy":
        return f"https://github-trophies.vercel.app/?username={USER}&theme={'algolia' if m == 'dark' else 'flat'}&column=7&row=2&rank=SECRET%2CSSS%2CSS%2CS%2CAAA%2CAA%2CA%2CB%2CC"
    raise KeyError(name)


def glass(w, h, m, inset, glow):
    c = MODES[m]
    x = y = inset
    rw, rh = w - 2 * inset, h - 2 * inset
    r = 10
    b1, b2, b3 = c["blobs"]
    box = f'x="{x}" y="{y}" width="{rw}" height="{rh}" rx="{r}"'
    return f"""<defs>
<clipPath id="gclip"><rect {box}/></clipPath>
<linearGradient id="sheen" x1="0" y1="0" x2="0" y2="1">
  <stop offset="0" stop-color="#fff" stop-opacity="{c['sheen']}"/>
  <stop offset=".5" stop-color="#fff" stop-opacity="0"/>
  <stop offset="1" stop-color="#fff" stop-opacity="{'.06' if m == 'dark' else '.25'}"/>
</linearGradient>
<linearGradient id="edge" x1="0" y1="0" x2="1" y2="1">
  <stop offset="0" stop-color="{c['hl']}" stop-opacity="{c['hl_op']}"/>
  <stop offset=".5" stop-color="{c['hl']}" stop-opacity=".06"/>
  <stop offset="1" stop-color="{c['hl']}" stop-opacity=".30"/>
</linearGradient>
<filter id="blur" x="-30%" y="-30%" width="160%" height="160%"><feGaussianBlur stdDeviation="{max(12, h / 9):.0f}"/></filter>
<filter id="glow" x="-10%" y="-10%" width="120%" height="120%"><feGaussianBlur stdDeviation="3.5"/></filter>
<filter id="grain" x="0" y="0" width="100%" height="100%">
  <feTurbulence type="fractalNoise" baseFrequency=".85" numOctaves="3" seed="11" result="n"/>
  <feColorMatrix in="n" type="matrix" values="0 0 0 0 {int(c['grain'][1:3], 16) / 255:.2f}  0 0 0 0 {int(c['grain'][3:5], 16) / 255:.2f}  0 0 0 0 {int(c['grain'][5:7], 16) / 255:.2f}  0 0 0 {c['grain_op']} 0" result="g"/>
  <feComposite in="g" in2="SourceGraphic" operator="in"/>
</filter>
</defs>
{f'<rect {box} fill="none" stroke="{c["border"]}" stroke-width="4" opacity=".8" filter="url(#glow)"/>' if glow else ''}
<rect {box} fill="{c['tint']}"/>
<g clip-path="url(#gclip)">
  <g filter="url(#blur)">
    <ellipse cx="{w * .90:.0f}" cy="{h * .05:.0f}" rx="{w * .34:.0f}" ry="{h * .75:.0f}" fill="{b1[0]}" opacity="{b1[1]}"/>
    <ellipse cx="{w * .08:.0f}" cy="{h * .98:.0f}" rx="{w * .34:.0f}" ry="{h * .75:.0f}" fill="{b2[0]}" opacity="{b2[1]}"/>
    <ellipse cx="{w * .48:.0f}" cy="{h * .60:.0f}" rx="{w * .24:.0f}" ry="{h * .5:.0f}" fill="{b3[0]}" opacity="{b3[1]}"/>
  </g>
  <rect {box} fill="{c['tint']}" opacity="{c['tint_op']}"/>
  <rect {box} fill="#fff" filter="url(#grain)"/>
  <rect {box} fill="url(#sheen)"/>
</g>
<rect x="{x + 1}" y="{y + 1}" width="{rw - 2}" height="{rh - 2}" rx="{r - 1}" fill="none" stroke="url(#edge)" stroke-width="1.2"/>
<rect {box} fill="none" stroke="{c['border']}" stroke-width="1.5"/>"""


def build(name, m):
    svg = urllib.request.urlopen(urllib.request.Request(card_urls(name, m), headers={"User-Agent": "profile-readme"}), timeout=30).read().decode()
    c = MODES[m]
    w, h = (float(v) for v in re.search(r'viewBox=["\']0 0 ([\d.]+) ([\d.]+)["\']', svg).groups())
    if name == "trophy":
        block = glass(w, h, m, 0, False)
        svg = re.sub(r"(<svg[^>]*>)", lambda mt: mt.group(1) + block, svg, count=1)
        # tiles become translucent so the glass shows through
        svg, n = re.subn(r'(<rect\s+x="0.5"\s+y="0.5"\s+rx="4.5"\s+width="109"\s+height="109"\s+stroke=")[^"]*("\s+fill=")[^"]*("\s+stroke-opacity=")[^"]*("\s+fill-opacity=")[^"]*(")',
                         lambda t: f'{t[1]}{c["border"]}{t[2]}{c["tint"]}{t[3]}.45{t[4]}.35{t[5]}', svg)
        assert n >= 1, "trophy tiles not found: service markup changed"
        return svg
    block = glass(w, h, m, 5, True)
    if name == "streak":
        svg, n = re.subn(r"<rect stroke='[^']*'[^>]*rx='4.5' x='0.5'[^>]*/>", lambda _: block, svg, count=1)
        svg = svg.replace("stroke='#E4E2E2'", f"stroke='{c['line']}' stroke-opacity='.35'")
    else:
        svg, n = re.subn(r'<rect\s+data-testid="card-bg".*?/>', lambda _: block, svg, count=1, flags=re.S)
    assert n == 1 and 'id="gclip"' in svg, f"{name}: background rect not found, service markup changed"
    return svg


if __name__ == "__main__":
    for name in ("stats", "langs", "waka", "streak", "trophy"):
        for m in MODES:
            # an assert/HTTP error aborts the run before writing, so the last good file stays committed
            open(f"{OUTDIR}/{name}-{m}.svg", "w").write(build(name, m))
