"""Render the recent-activity list as a glass card (same style as stats_card.py), in a dark and a light variant.

Usage: activity_card.py [outdir]  -> writes outdir/activity-dark.svg and outdir/activity-light.svg
"""
import json, os, sys, urllib.request
from xml.sax.saxutils import escape

from stats_card import MODES, glass  # same glass look as the other cards

USER, MAX_LINES, W, PAD, ROW = "Chan-28", 10, 560, 26, 30
OUTDIR = sys.argv[1] if len(sys.argv) > 1 else "assets"


def events():
    req = urllib.request.Request(f"https://api.github.com/users/{USER}/events/public?per_page=100", headers={"User-Agent": "profile-readme"})
    if os.environ.get("GITHUB_TOKEN"):
        req.add_header("Authorization", "Bearer " + os.environ["GITHUB_TOKEN"])
    lines = []
    for e in json.load(urllib.request.urlopen(req, timeout=30)):
        p, repo = e["payload"], e["repo"]["name"]
        if e["type"] == "PullRequestEvent":
            pr = p["pull_request"]
            if p["action"] == "closed":
                verb = "🎉 Merged PR" if pr.get("merged") else "❌ Closed PR"
            elif p["action"] in ("opened", "reopened"):
                verb = "💪 Opened PR"
            else:
                continue
            lines.append(f"{verb} #{pr['number']} in {repo}")
        elif e["type"] == "IssuesEvent" and p["action"] in ("opened", "closed"):
            lines.append(f"{'❗' if p['action'] == 'opened' else '🔒'} {p['action'].capitalize()} issue #{p['issue']['number']} in {repo}")
    return lines[:MAX_LINES] or ["Ainda esperando... (⚆_⚆)"]


def build(lines, m):
    c, h = MODES[m], 2 * PAD + ROW * len(lines) - 8
    text = "".join(
        f'<text x="{PAD + 8}" y="{PAD + 14 + i * ROW}"><tspan class="n">{i + 1}.</tspan><tspan x="{PAD + 44}" class="t">{escape(s)}</tspan></text>'
        for i, s in enumerate(lines))
    style = (f"text{{font:600 15px 'Segoe UI',Ubuntu,'Helvetica Neue',Sans-Serif}}"
             f".n{{fill:#{c['title']}}}.t{{fill:#{c['text']}}}")
    return (f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{h}" viewBox="0 0 {W} {h}" role="img" aria-label="Atividade recente">'
            f'<style>{style}</style>{glass(W, h, m, 5, True)}{text}</svg>')


if __name__ == "__main__":
    lines = events()  # an HTTP error aborts before writing, so the last good file stays committed
    for m in MODES:
        open(f"{OUTDIR}/activity-{m}.svg", "w").write(build(lines, m))
