"""Commit-habit cards (period of day, weekday, short summary, lines added per semester) in the glass style of stats_card.py,
inspired by anmol098/waka-readme-stats but computed straight from the GitHub GraphQL API (public repos you own, no WakaTime).

Usage: dev_cards.py [outdir]  -> writes outdir/dev-{period,week,info,loc}-{dark,light}.svg
Needs GITHUB_TOKEN (falls back to `gh auth token` locally).
"""
import json, os, subprocess, sys, urllib.request
from datetime import datetime
from xml.sax.saxutils import escape
from zoneinfo import ZoneInfo

from stats_card import MODES, glass

USER, TZ = "Chan-28", ZoneInfo("America/Sao_Paulo")
OUTDIR = sys.argv[1] if len(sys.argv) > 1 else "assets"
W, H, PAD, SEMESTERS = 380, 224, 26, 10
MAX_LINES = 10_000  # shortcut: one commit counts at most this many lines, so dumps of generated/data files don't flatten the chart
DAYS = ["Segunda", "Terça", "Quarta", "Quinta", "Sexta", "Sábado", "Domingo"]
PERIODS = ["Manhã", "Tarde", "Noite", "Madrugada"]

USER_Q = """query($u:String!,$from:DateTime!){user(login:$u){id isHireable
  contributionsCollection(from:$from){contributionCalendar{totalContributions}}
  repositories(ownerAffiliations:OWNER,isFork:false,privacy:PUBLIC,first:100){totalCount nodes{name diskUsage}}}}"""  # shortcut: first 100 repos, paginate past that
HIST_Q = """query($o:String!,$n:String!,$id:ID!,$after:String){repository(owner:$o,name:$n){defaultBranchRef{target{... on Commit{
  history(first:100,after:$after,author:{id:$id}){pageInfo{hasNextPage endCursor} nodes{authoredDate additions}}}}}}}"""


def gql(query, **variables):
    token = os.environ.get("GITHUB_TOKEN") or subprocess.check_output(["gh", "auth", "token"], text=True).strip()
    req = urllib.request.Request("https://api.github.com/graphql", json.dumps({"query": query, "variables": variables}).encode(),
                                 {"Authorization": "Bearer " + token, "User-Agent": "profile-readme"})
    out = json.load(urllib.request.urlopen(req, timeout=60))
    assert "errors" not in out, out["errors"]  # abort before writing so the last good files stay committed
    return out["data"]


def fetch():
    year = datetime.now(TZ).year
    u = gql(USER_Q, u=USER, **{"from": f"{year}-01-01T00:00:00Z"})["user"]
    commits = []  # (local datetime, lines added)
    for repo in u["repositories"]["nodes"]:
        after = None
        while True:
            branch = gql(HIST_Q, o=USER, n=repo["name"], id=u["id"], after=after)["repository"]["defaultBranchRef"]
            if not branch:  # empty repo
                break
            h = branch["target"]["history"]
            commits += [(datetime.fromisoformat(n["authoredDate"].replace("Z", "+00:00")).astimezone(TZ), n["additions"]) for n in h["nodes"]]
            if not h["pageInfo"]["hasNextPage"]:
                break
            after = h["pageInfo"]["endCursor"]
    return dict(commits=commits, year=year, hireable=u["isHireable"], repos=u["repositories"]["totalCount"],
                contribs=u["contributionsCollection"]["contributionCalendar"]["totalContributions"],
                kb=sum(r["diskUsage"] or 0 for r in u["repositories"]["nodes"]))


def aggregate(commits):
    period, week, loc = [0] * 4, [0] * 7, {}
    for d, add in commits:
        period[[3, 0, 1, 2][d.hour // 6]] += 1  # 0-5 madrugada, 6-11 manhã, 12-17 tarde, 18-23 noite
        week[d.weekday()] += 1
        k = (d.year, d.month > 6)
        loc[k] = loc.get(k, 0) + min(add, MAX_LINES)
    assert sum(period) == sum(week) == len(commits)
    if loc:  # fill empty semesters between the first commit and now
        now, k = datetime.now(TZ), min(loc)
        while k <= (now.year, now.month > 6):
            loc.setdefault(k, 0)
            k = (k[0] + k[1], not k[1])
    return list(zip(PERIODS, period)), list(zip(DAYS, week)), sorted(loc.items())[-SEMESTERS:]


def fmt(n):
    return f"{n / 1e6:.1f}M" if n >= 1e6 else f"{n / 1e3:.1f}k" if n >= 1e3 else str(n)


def svg(title, body, m):
    c = MODES[m]
    style = (f"text{{font:600 13px 'Segoe UI',Ubuntu,'Helvetica Neue',Sans-Serif}}.h{{font-size:15px;font-weight:700;fill:#{c['title']}}}"
             f".t{{fill:#{c['text']}}}.s{{fill:#{c['sub']}}}.v{{fill:#{c['title']}}}.x{{font-size:10px}}")
    return (f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" role="img" aria-label="{escape(title)}">'
            f'<style>{style}</style>{glass(W, H, m, 5, True)}<text class="h" x="{PAD + 8}" y="{PAD + 14}">{escape(title)}</text>{body}</svg>')


def bars(rows, step, m):
    c, total, top = MODES[m], sum(n for _, n in rows) or 1, max(n for _, n in rows) or 1
    x0, bw = PAD + 92, W - 2 * PAD - 92 - 56
    out = ""
    for i, (label, n) in enumerate(rows):
        y = PAD + 52 + i * step
        out += (f'<text class="t" x="{PAD + 8}" y="{y}">{label}</text>'
                f'<rect x="{x0}" y="{y - 9}" width="{bw}" height="8" rx="4" fill="#{c["text"]}" opacity=".18"/>'
                f'<rect x="{x0}" y="{y - 9}" width="{max(bw * n / top, 0):.1f}" height="8" rx="4" fill="#{c["title"]}"/>'
                f'<text class="s" x="{W - PAD - 8}" y="{y}" text-anchor="end">{n / total:.0%}</text>')
    return out


def columns(rows, m):
    c, top = MODES[m], max(n for _, n in rows) or 1
    slot, base = (W - 2 * PAD - 16) / len(rows), H - PAD - 34
    out = ""
    for i, ((year, second), n) in enumerate(rows):
        cx, bh = PAD + 8 + slot * (i + .5), (base - PAD - 56) * n / top
        out += (f'<rect x="{cx - slot * .3:.1f}" y="{base - bh:.1f}" width="{slot * .6:.1f}" height="{max(bh, 1):.1f}" rx="3" fill="#{c["title"]}"/>'
                f'<text class="t x" x="{cx:.1f}" y="{base - bh - 5:.1f}" text-anchor="middle">{fmt(n)}</text>'
                f'<text class="s x" x="{cx:.1f}" y="{base + 14}" text-anchor="middle">S{1 + second}</text>'
                f'<text class="s x" x="{cx:.1f}" y="{base + 26}" text-anchor="middle">\'{year % 100}</text>')
    return out


def info(d, m):
    kb = d["kb"]
    rows = [(f"Contribuições em {d['year']}", str(d["contribs"])), ("Commits (repos públicos)", str(len(d["commits"]))),
            ("Repositórios públicos", str(d["repos"])), ("Espaço no GitHub", f"{kb / 1024:.1f} MB" if kb >= 1024 else f"{kb} kB"),
            ("Disponível para contratação", "Sim" if d["hireable"] else "Não")]
    return "".join(f'<text class="s" x="{PAD + 8}" y="{PAD + 52 + i * 26}">{escape(k)}</text>'
                   f'<text class="v" x="{W - PAD - 8}" y="{PAD + 52 + i * 26}" text-anchor="end">{escape(v)}</text>' for i, (k, v) in enumerate(rows))


if __name__ == "__main__":
    d = fetch()
    period, week, loc = aggregate(d["commits"])
    for m in MODES:
        for name, title, body in (("period", "Commits por período", bars(period, 34, m)),
                                  ("week", "Commits por dia da semana", bars(week, 20, m)),
                                  ("info", "Resumo", info(d, m)),
                                  ("loc", "Linhas adicionadas por semestre", columns(loc, m))):
            open(f"{OUTDIR}/dev-{name}-{m}.svg", "w").write(svg(title, body, m))
