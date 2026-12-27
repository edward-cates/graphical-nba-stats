"""Text content for the site: weekly summaries, the nav bar, structured data and team pages.

Everything here is generated from the same cached ESPN game lists the graphs use, so the
weekly update can rewrite it without anyone touching HTML by hand.
"""

import html
import json
from datetime import datetime
from pathlib import Path

from src.scrape.team_wins_losses import get_team_wins_losses_cached
from src.scrape.teams import TEAMS
from src.run_date import run_date
from src.season import season_label

ROOT = Path(__file__).resolve().parent.parent
SITE = "https://hoopsgraphs.com"

FULL_NAMES = {
    "atl": "Atlanta Hawks", "bos": "Boston Celtics", "bkn": "Brooklyn Nets", "cha": "Charlotte Hornets",
    "chi": "Chicago Bulls", "cle": "Cleveland Cavaliers", "det": "Detroit Pistons", "ind": "Indiana Pacers",
    "mia": "Miami Heat", "mil": "Milwaukee Bucks", "ny": "New York Knicks", "orl": "Orlando Magic",
    "phi": "Philadelphia 76ers", "tor": "Toronto Raptors", "wsh": "Washington Wizards",
    "dal": "Dallas Mavericks", "den": "Denver Nuggets", "gs": "Golden State Warriors", "hou": "Houston Rockets",
    "lac": "LA Clippers", "lal": "Los Angeles Lakers", "mem": "Memphis Grizzlies",
    "min": "Minnesota Timberwolves", "no": "New Orleans Pelicans", "okc": "Oklahoma City Thunder",
    "phx": "Phoenix Suns", "por": "Portland Trail Blazers", "sac": "Sacramento Kings",
    "sa": "San Antonio Spurs", "utah": "Utah Jazz",
}
# Nicknames as fans search them (TEAMS[...]["name"] has chart-friendly short forms like "Wolves").
NICKNAMES = {abbr: full.split(" ")[-1] if abbr not in ("por",) else "Trail Blazers" for abbr, full in FULL_NAMES.items()}


def slug(team: str) -> str:
    return FULL_NAMES[team].lower().replace(" ", "-")


SLUGS = {slug(t): t for t in FULL_NAMES}


def team_url(team: str) -> str:
    return f"/nba-teams/{slug(team)}/"


def esc(text) -> str:
    return html.escape(str(text), quote=True)


def human_date(dt: datetime) -> str:
    return f"{dt.strftime('%B')} {dt.day}, {dt.year}"


# =============================================================================
# Game data
# =============================================================================

def games(team: str, before: str | None = None, since: str | None = None) -> list[dict]:
    """A team's completed games with since <= date < before (YYYY-MM-DD; game dates are YY-MM-DD)."""
    out = []
    for g in get_team_wins_losses_cached(team, ROOT / ".teams"):
        if before and g["date"] >= before[2:]:
            continue
        if since and g["date"] < since[2:]:
            continue
        out.append(g)
    return out


def record(gs: list[dict]) -> tuple[int, int]:
    w = sum(1 for g in gs if g["win"])
    return w, len(gs) - w


def wl(w: int, l: int) -> str:
    return f"{w}-{l}"


def over_500(w: int, l: int) -> str:
    d = w - l
    return f"+{d}" if d > 0 else (str(d) if d < 0 else "even")


def conference_table(conf: str, before: str | None = None) -> list[tuple[str, int, int]]:
    rows = []
    for team, info in TEAMS.items():
        if info["conference"] == conf:
            rows.append((team, *record(games(team, before))))
    rows.sort(key=lambda r: (-(r[1] / max(r[1] + r[2], 1)), -r[1]))
    return rows


def power(before: str | None = None) -> list[dict]:
    from src.scripts.power_rankings_plot import compute_power_rankings
    return compute_power_rankings(before)


def team_link(team: str) -> str:
    return f'<a href="{team_url(team)}">{esc(NICKNAMES[team])}</a>'


def join(items: list[str]) -> str:
    if len(items) <= 1:
        return "".join(items)
    return ", ".join(items[:-1]) + " and " + items[-1]


# =============================================================================
# Weekly summaries (one short paragraph per graph per week)
# =============================================================================

def standings_summary(before: str, prev: str | None) -> str:
    parts = []
    for conf, label in (("east", "East"), ("west", "West")):
        table = conference_table(conf, before)
        lead = table[0]
        last = table[-1]
        parts.append(f"In the {label}, the {team_link(lead[0])} lead at {wl(lead[1], lead[2])} "
                     f"({over_500(lead[1], lead[2])}) and the {team_link(last[0])} sit last at {wl(last[1], last[2])}.")
    if prev:
        week = [(t, *record(games(t, before, prev))) for t in TEAMS]
        week = [r for r in week if r[1] + r[2] >= 2]
        if week:
            hot = max(week, key=lambda r: (r[1] - r[2], r[1]))
            cold = min(week, key=lambda r: (r[1] - r[2], -r[2]))
            parts.append(f"Hottest this week: the {team_link(hot[0])} ({wl(hot[1], hot[2])}). "
                         f"Coldest: the {team_link(cold[0])} ({wl(cold[1], cold[2])}).")
    return " ".join(parts)


def east_vs_west_tally(before: str | None, since: str | None = None) -> tuple[int, int]:
    east = west = 0
    for team, info in TEAMS.items():
        if info["conference"] != "east":
            continue
        for g in games(team, before, since):
            if TEAMS.get(g["opponent_abbrev"], {}).get("conference") == "west":
                if g["win"]:
                    east += 1
                else:
                    west += 1
    return east, west


def east_vs_west_summary(before: str, prev: str | None) -> str:
    east, west = east_vs_west_tally(before)
    if east == west:
        text = f"East and West are even at {east}-{west} in inter-conference games."
    else:
        leader, lw, ll = ("East", east, west) if east > west else ("West", west, east)
        text = f"The {leader} leads the inter-conference series {lw}-{ll} ({lw / (lw + ll):.3f}).".replace("(0.", "(.")
    if prev:
        we, ww = east_vs_west_tally(before, prev)
        if we + ww:
            text += f" This week: East {we}, West {ww}."
    return text


def head_to_head_summary(before: str, prev: str | None) -> str:
    wins = {}
    total = 0
    for team in TEAMS:
        for g in games(team, before):
            if g["win"] and g["opponent_abbrev"] in TEAMS:
                wins[(team, g["opponent_abbrev"])] = wins.get((team, g["opponent_abbrev"]), 0) + 1
                total += 1
    pairs = {tuple(sorted(k)) for k in wins}
    sweeps = sorted(((w, a, b) for (a, b), w in wins.items() if w >= 2 and (b, a) not in wins), reverse=True)
    text = f"{total} games played so far; {len(pairs)} of the 435 possible matchups have met at least once."
    if sweeps:
        shown = [f"{team_link(a)} {w}-0 vs {team_link(b)}" for w, a, b in sweeps[:3]]
        text += f" Most one-sided season series: {join(shown)}."
    return text


def power_rankings_summary(before: str, prev: str | None) -> str:
    rows = power(before)
    top = rows[0]
    text = (f"The {team_link(top['team'])} are No. 1 with a {top['vs_avg'] * 100:.0f}% chance to beat an average team, "
            f"ahead of the {team_link(rows[1]['team'])} and {team_link(rows[2]['team'])}.")
    if prev:
        before_rank = {r["team"]: r["rank"] for r in power(prev)}
        moves = sorted(((before_rank[r["team"]] - r["rank"], r["team"]) for r in rows), reverse=True)
        risers = [f"{team_link(t)} (+{m})" for m, t in moves[:2] if m >= 3]
        fallers = [f"{team_link(t)} ({m})" for m, t in moves[::-1][:2] if m <= -3]
        if risers:
            text += f" Biggest risers: {join(risers)}."
        if fallers:
            text += f" Biggest drops: {join(fallers)}."
    gap = max(rows, key=lambda r: abs(r["vs_record"]))
    if abs(gap["vs_record"]) >= 3:
        direction = "above" if gap["vs_record"] > 0 else "below"
        text += (f" Biggest gap from the standings: the {team_link(gap['team'])} rank {gap['rank']} "
                 f"at {wl(gap['w'], gap['l'])}, {abs(gap['vs_record'])} spots {direction} their win% rank.")
    return text


SUMMARIES = {
    "nba-standings.html": standings_summary,
    "nba-east-vs-west.html": east_vs_west_summary,
    "nba-head-to-head.html": head_to_head_summary,
    "nba-power-rankings.html": power_rankings_summary,
}


def insert_week_summary(page: Path, date: str, text: str):
    """Put (or replace) the summary paragraph under the week header for `date`."""
    content = page.read_text()
    start = content.find(f'id="{date}"')
    if start == -1:
        raise ValueError(f"week {date} not found in {page.name}")
    end = content.find("</header>", start) + len("</header>")
    block = f'\n            <p class="week-summary">{text}</p>'
    nxt = content[end:end + 400]
    if nxt.lstrip().startswith('<p class="week-summary">'):
        old_end = content.find("</p>", end) + len("</p>")
        content = content[:end] + block + content[old_end:]
    else:
        content = content[:end] + block + content[end:]
    page.write_text(content)


def this_week_html(before: str, prev: str | None) -> str:
    items = [
        ("Power Rankings", "/nba-power-rankings/", power_rankings_summary(before, prev)),
        ("Standings", "/nba-standings/", standings_summary(before, prev)),
        ("East vs West", "/nba-east-vs-west/", east_vs_west_summary(before, prev)),
    ]
    lis = "\n".join(f'                <li><a class="tw-label" href="{href}">{label}</a> {text}</li>'
                    for label, href, text in items)
    return f'''<!-- this-week -->
        <section class="this-week">
            <h2>This Week in the NBA</h2>
            <ul>
{lis}
            </ul>
        </section>
        <!-- /this-week -->'''


def replace_between(content: str, start_marker: str, end_marker: str, new_block: str) -> str:
    a = content.find(start_marker)
    b = content.find(end_marker)
    if a == -1 or b == -1:
        raise ValueError(f"markers {start_marker!r} / {end_marker!r} not found")
    return content[:a] + new_block + content[b + len(end_marker):]


# =============================================================================
# Shared page pieces: nav bar and structured data
# =============================================================================

NAV_LINKS = [
    ("/", "Home"),
    ("/nba-standings/", "Standings"),
    ("/nba-power-rankings/", "Power Rankings"),
    ("/nba-head-to-head/", "Head-to-Head"),
    ("/nba-east-vs-west/", "East vs West"),
    ("/nba-teams/", "Teams"),
]

NAV_CSS = """
        /* site-nav */
        .site-nav { background: #111; border-top: 1px solid rgba(255,255,255,0.08); }
        .site-nav ul { list-style: none; display: flex; flex-wrap: wrap; justify-content: center; gap: 0.25rem 1.5rem;
                       max-width: 1100px; margin: 0 auto; padding: 0.7rem 1rem; }
        .site-nav a { color: rgba(248,246,243,0.75); text-decoration: none; font-size: 0.875rem; font-weight: 500; }
        .site-nav a:hover, .site-nav a[aria-current] { color: #fff; }
        .site-nav a[aria-current] { border-bottom: 2px solid #fff; padding-bottom: 2px; }
        .week-summary { font-size: 0.9375rem; color: var(--text-secondary); line-height: 1.6; margin: -0.75rem 0 1.25rem; max-width: 820px; }
        .week-summary a { color: inherit; }
        /* /site-nav */
"""


def nav_html(current: str) -> str:
    items = "".join(
        f'<li><a href="{href}"{" aria-current=\"page\"" if href == current else ""}>{label}</a></li>'
        for href, label in NAV_LINKS)
    return f'<!-- site-nav -->\n    <nav class="site-nav" aria-label="Site"><ul>{items}</ul></nav>\n    <!-- /site-nav -->'


def jsonld(data: dict) -> str:
    return '<script type="application/ld+json">\n' + json.dumps(data, indent=2, ensure_ascii=False) + "\n    </script>"


def breadcrumbs(*crumbs: tuple[str, str]) -> dict:
    return {
        "@context": "https://schema.org",
        "@type": "BreadcrumbList",
        "itemListElement": [
            {"@type": "ListItem", "position": i + 1, "name": name, "item": SITE + path}
            for i, (name, path) in enumerate(crumbs)
        ],
    }


# Terms for reusing the graphs; every ImageObject points here (Google's image license metadata).
LICENSE_PATH = "/image-license/"


def image_object(url: str, name: str, caption: str) -> dict:
    return {
        "@context": "https://schema.org",
        "@type": "ImageObject",
        "contentUrl": SITE + url,
        "name": name,
        "caption": caption,
        "creditText": "Hoops Graphs",
        "creator": {"@type": "Organization", "name": "Hoops Graphs", "url": SITE + "/"},
        "copyrightNotice": "Hoops Graphs",
        "license": SITE + LICENSE_PATH,
        "acquireLicensePage": SITE + LICENSE_PATH,
    }


# =============================================================================
# Team pages
# =============================================================================

PAGE_CSS = """
        :root { --bg-page: #f8f6f3; --bg-card: #ffffff; --bg-header: #1a1a1a; --text-primary: #1a1a1a;
                --text-secondary: #666666; --text-muted: #999999; --text-inverse: #f8f6f3; --border-light: #e8e6e3;
                --win: #059669; --loss: #dc2626; }
        * { margin: 0; padding: 0; box-sizing: border-box; }
        html { font-size: 16px; -webkit-font-smoothing: antialiased; }
        body { font-family: 'Inter', -apple-system, BlinkMacSystemFont, sans-serif; background: var(--bg-page);
               color: var(--text-primary); line-height: 1.5; min-height: 100vh; }
        .site-header { background: var(--bg-header); color: var(--text-inverse); padding: 3rem 1.5rem; text-align: center; }
        .header-content { max-width: 760px; margin: 0 auto; }
        .site-header h1 { font-family: 'Instrument Serif', Georgia, serif; font-size: clamp(2rem, 4vw, 2.75rem);
                          font-weight: 400; line-height: 1.15; margin-bottom: 0.5rem; }
        .site-header .tagline { color: rgba(248,246,243,0.7); }
        .breadcrumb { max-width: 1100px; margin: 0 auto; padding: 1rem 1.5rem; font-size: 0.875rem; color: var(--text-muted); }
        .breadcrumb a { color: var(--text-secondary); text-decoration: none; }
        .breadcrumb a:hover { text-decoration: underline; }
        main { max-width: 1100px; margin: 0 auto; padding: 0 1.5rem 4rem; }
        h2 { font-family: 'Instrument Serif', Georgia, serif; font-size: 1.6rem; font-weight: 400; margin: 2.5rem 0 1rem; }
        .lede { font-size: 1.0625rem; color: var(--text-secondary); max-width: 820px; line-height: 1.65; }
        .lede a, td a, .team-grid a { color: var(--text-primary); }
        .stats { display: grid; grid-template-columns: repeat(auto-fit, minmax(150px, 1fr)); gap: 1rem; margin: 1.5rem 0; }
        .stat { background: var(--bg-card); border: 1px solid var(--border-light); border-radius: 8px; padding: 1rem 1.25rem; }
        .stat .label { font-size: 0.75rem; text-transform: uppercase; letter-spacing: 0.08em; color: var(--text-muted); }
        .stat .value { font-size: 1.5rem; font-weight: 600; }
        .stat .sub { font-size: 0.8125rem; color: var(--text-secondary); }
        .table-wrap { overflow-x: auto; background: var(--bg-card); border: 1px solid var(--border-light); border-radius: 8px; }
        table { width: 100%; border-collapse: collapse; font-size: 0.9rem; }
        th, td { text-align: left; padding: 0.6rem 0.9rem; border-bottom: 1px solid var(--border-light); white-space: nowrap; }
        th { font-size: 0.75rem; text-transform: uppercase; letter-spacing: 0.06em; color: var(--text-muted); font-weight: 600; }
        tr:last-child td { border-bottom: none; }
        td.games { white-space: normal; color: var(--text-secondary); }
        .w { color: var(--win); font-weight: 600; } .l { color: var(--loss); font-weight: 600; }
        .muted { color: var(--text-muted); }
        figure.graph { background: var(--bg-card); border: 1px solid var(--border-light); border-radius: 8px; overflow: hidden; }
        figure.graph img { width: 100%; height: auto; display: block; }
        figure.graph figcaption { padding: 0.8rem 1.25rem; font-size: 0.875rem; color: var(--text-secondary); border-top: 1px solid var(--border-light); }
        .two-up { display: grid; grid-template-columns: 1fr 1fr; gap: 1.25rem; }
        @media (max-width: 800px) { .two-up { grid-template-columns: 1fr; } }
        .team-grid { display: grid; grid-template-columns: repeat(auto-fill, minmax(220px, 1fr)); gap: 0.6rem; }
        .team-grid a { display: flex; align-items: center; gap: 0.75rem; background: var(--bg-card); border: 1px solid var(--border-light);
                       border-radius: 8px; padding: 0.6rem 0.9rem; text-decoration: none; }
        .team-grid a:hover { border-color: #ccc; }
        .team-grid img { width: 32px; height: 32px; object-fit: contain; }
        .team-grid .rec { margin-left: auto; color: var(--text-muted); font-size: 0.85rem; }
        @media (max-width: 640px) {
            /* Opponent table becomes one card per opponent: rank, name, series, then the games underneath */
            thead { display: none; }
            tr { display: grid; grid-template-columns: 2rem 1fr auto; align-items: baseline; column-gap: 0.5rem;
                 padding: 0.7rem 0.9rem; border-bottom: 1px solid var(--border-light); }
            tr:last-child { border-bottom: none; }
            td { padding: 0; border: none; white-space: normal; }
            td:first-child { color: var(--text-muted); font-size: 0.85rem; }
            td.games { grid-column: 1 / -1; font-size: 0.85rem; margin-top: 0.2rem; }
        }
        .site-footer { text-align: center; padding: 2rem 1.5rem; border-top: 1px solid var(--border-light); background: var(--bg-card);
                       font-size: 0.875rem; color: var(--text-muted); }
        .site-footer a { color: var(--text-secondary); }
"""

ANALYTICS = """<script async src="https://plausible.io/js/pa-XY_KuMczzKVAMMReewoJH.js"></script>
    <script>
    window.plausible=window.plausible||function(){(plausible.q=plausible.q||[]).push(arguments)},plausible.init=plausible.init||function(i){plausible.o=i||{}};
    plausible.init()
    </script>"""


def page_shell(*, title: str, description: str, path: str, og_image: str, h1: str, tagline: str,
               crumbs: list[tuple[str, str]], body: str, structured: list[dict], nav_current: str) -> str:
    crumb_html = " → ".join(
        f'<a href="{p}">{esc(n)}</a>' if i < len(crumbs) - 1 else esc(n) for i, (n, p) in enumerate(crumbs))
    ld = "\n    ".join(jsonld(d) for d in structured)
    return f"""<!DOCTYPE html>
<html lang="en">
<head>
    {ANALYTICS}

    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>{esc(title)}</title>
    <meta name="description" content="{esc(description)}">
    <meta name="robots" content="index, follow, max-image-preview:large">
    <link rel="canonical" href="{SITE}{path}">

    <meta property="og:type" content="website">
    <meta property="og:url" content="{SITE}{path}">
    <meta property="og:title" content="{esc(title)}">
    <meta property="og:description" content="{esc(description)}">
    <meta property="og:image" content="{SITE}{og_image}">
    <meta name="twitter:card" content="summary_large_image">
    <meta name="twitter:title" content="{esc(title)}">
    <meta name="twitter:description" content="{esc(description)}">
    <meta name="twitter:image" content="{SITE}{og_image}">

    {ld}

    <link rel="preconnect" href="https://fonts.googleapis.com">
    <link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
    <link href="https://fonts.googleapis.com/css2?family=Instrument+Serif:ital@0;1&family=Inter:wght@400;500;600&display=swap" rel="stylesheet">
    <style>{PAGE_CSS}{NAV_CSS}    </style>
</head>
<body>
    <header class="site-header">
        <div class="header-content">
            <h1>{esc(h1)}</h1>
            <p class="tagline">{esc(tagline)}</p>
        </div>
    </header>
    {nav_html(nav_current)}

    <nav class="breadcrumb" aria-label="Breadcrumb">{crumb_html}</nav>

    <main>
{body}
    </main>

    <footer class="site-footer">
        <p><a href="/">Hoops Graphs</a> · Simple NBA visualizations, updated weekly · <a href="{LICENSE_PATH}">Image license</a></p>
    </footer>
</body>
</html>
"""


def ordinal(n: int) -> str:
    suffix = "th" if 10 <= n % 100 <= 20 else {1: "st", 2: "nd", 3: "rd"}.get(n % 10, "th")
    return f"{n}{suffix}"


def streak(gs: list[dict]) -> str:
    if not gs:
        return "—"
    last = gs[-1]["win"]
    n = 0
    for g in reversed(gs):
        if g["win"] != last:
            break
        n += 1
    return f"{'W' if last else 'L'}{n}"


def game_cell(g: dict) -> str:
    when = datetime.strptime(g["date"], "%y-%m-%d")
    where = "" if "home" not in g else ("vs " if g["home"] else "@ ")
    score = f" {g['score']}-{g['opp_score']}" if g.get("score") else ""
    cls, letter = ("w", "W") if g["win"] else ("l", "L")
    return f'{when.strftime("%b")} {when.day} {where}<span class="{cls}">{letter}</span>{score}'


def team_page(team: str, ranks: dict, today: datetime) -> str:
    full = FULL_NAMES[team]
    nick = NICKNAMES[team]
    info = TEAMS[team]
    conf = info["conference"]
    conf_name = "Eastern" if conf == "east" else "Western"
    season = season_label()
    gs = games(team)
    w, l = record(gs)
    table = conference_table(conf)
    conf_rank = [t for t, *_ in table].index(team) + 1
    pr = ranks[team]
    home = record([g for g in gs if g.get("home") is True])
    away = record([g for g in gs if g.get("home") is False])
    last10 = record(gs[-10:])
    updated = human_date(today)

    by_opp: dict[str, list[dict]] = {}
    for g in gs:
        by_opp.setdefault(g["opponent_abbrev"], []).append(g)
    opponents = sorted((t for t in TEAMS if t != team), key=lambda t: ranks[t]["rank"])
    rows = []
    for opp in opponents:
        og = by_opp.get(opp, [])
        if og:
            ow, ol = record(og)
            series = f'<span class="{"w" if ow > ol else ("l" if ol > ow else "")}">{wl(ow, ol)}</span>'
            cells = "; ".join(game_cell(g) for g in og)
        else:
            series = '<span class="muted">—</span>'
            cells = '<span class="muted">Not played yet</span>'
        rows.append(f"""                <tr><td>{ranks[opp]['rank']}</td><td><a href="{team_url(opp)}">{esc(FULL_NAMES[opp])}</a></td>"""
                    f"""<td>{series}</td><td class="games">{cells}</td></tr>""")
    played = [o for o in opponents if o in by_opp]
    beat_top10 = sum(1 for g in gs if g["win"] and ranks.get(g["opponent_abbrev"], {}).get("rank", 99) <= 10)
    vs_top10 = sum(1 for g in gs if ranks.get(g["opponent_abbrev"], {}).get("rank", 99) <= 10)

    if pr["vs_record"] > 0:
        gap = f"{pr['vs_record']} spots higher than their record alone would put them, thanks to the quality of their wins"
    elif pr["vs_record"] < 0:
        gap = f"{-pr['vs_record']} spots lower than their record alone would put them, because their wins came against weaker teams"
    else:
        gap = "right where their record puts them"
    lede = (f"The {esc(full)} are {wl(w, l)} in the {season} NBA season, {ordinal(conf_rank)} in the {conf_name} Conference. "
            f"Our <a href=\"/nba-power-rankings/\">power rankings</a> have the {esc(nick)} at No. {pr['rank']} of 30, "
            f"{gap}. They are {wl(beat_top10, vs_top10 - beat_top10)} against current top-10 teams and have played "
            f"{len(played)} of their 29 opponents so far. Updated {updated}.")

    conf_slug = "eastern-conference" if conf == "east" else "western-conference"
    body = f"""        <p class="lede">{lede}</p>

        <div class="stats">
            <div class="stat"><div class="label">Record</div><div class="value">{wl(w, l)}</div><div class="sub">{over_500(w, l)} · {ordinal(conf_rank)} in the {conf_name.split()[0]}</div></div>
            <div class="stat"><div class="label">Power rank</div><div class="value">#{pr['rank']}</div><div class="sub">{pr['vs_avg'] * 100:.0f}% vs an average team</div></div>
            <div class="stat"><div class="label">Home / Away</div><div class="value">{wl(*home)}</div><div class="sub">{wl(*away)} on the road</div></div>
            <div class="stat"><div class="label">Last 10</div><div class="value">{wl(*last10)}</div><div class="sub">Streak {streak(gs)}</div></div>
        </div>

        <h2>{esc(nick)} record vs every NBA team ({season})</h2>
        <div class="table-wrap">
            <table>
                <thead><tr><th>Opp. power rank</th><th>Opponent</th><th>Series</th><th>Games</th></tr></thead>
                <tbody>
{chr(10).join(rows)}
                </tbody>
            </table>
        </div>

        <h2>{esc(nick)} in the graphs</h2>
        <div class="two-up">
            <figure class="graph">
                <a href="/nba-standings/{conf_slug}/latest.png"><img src="/nba-standings/{conf_slug}/latest.png" alt="NBA {conf_name} Conference standings over time, {season}, including the {esc(full)}" width="1200" height="800" loading="lazy"></a>
                <figcaption>{conf_name} Conference standings over time · <a href="/nba-standings/">all weeks</a></figcaption>
            </figure>
            <figure class="graph">
                <a href="/nba-power-rankings/latest.png"><img src="/nba-power-rankings/latest.png" alt="NBA power rankings {season}, {esc(full)} ranked No. {pr['rank']}" width="1200" height="1950" loading="lazy"></a>
                <figcaption>Power rankings · <a href="/nba-power-rankings/">all weeks</a></figcaption>
            </figure>
        </div>

        <h2>Other {conf_name} Conference teams</h2>
        <div class="team-grid">
{team_grid([t for t, *_ in table if t != team])}
        </div>"""

    path = team_url(team)
    structured = [
        breadcrumbs(("Home", "/"), ("Teams", "/nba-teams/"), (full, path)),
        {
            "@context": "https://schema.org",
            "@type": "SportsTeam",
            "name": full,
            "sport": "Basketball",
            "memberOf": {"@type": "SportsOrganization", "name": "NBA"},
            "url": SITE + path,
        },
    ]
    return page_shell(
        title=f"{full} Record vs Every Team & Power Ranking | {season} | Hoops Graphs",
        description=(f"{full} {season}: {wl(w, l)} record, power ranking No. {pr['rank']}, and head-to-head record "
                     f"against every NBA team with game results. Updated weekly."),
        path=path,
        og_image=f"/nba-standings/{conf_slug}/latest.png",
        h1=f"{full} {season.replace('-', '–')}",
        tagline="Record vs every NBA team, power ranking and results. Updated weekly.",
        crumbs=[("Home", "/"), ("Teams", "/nba-teams/"), (full, path)],
        body=body,
        structured=structured,
        nav_current="/nba-teams/",
    )


def team_grid(teams: list[str]) -> str:
    out = []
    for t in teams:
        w, l = record(games(t))
        out.append(f'            <a href="{team_url(t)}"><img src="/img/logos/{t}.png" alt="" width="32" height="32" loading="lazy">'
                   f'{esc(FULL_NAMES[t])}<span class="rec">{wl(w, l)}</span></a>')
    return "\n".join(out)


def teams_index_page(today: datetime) -> str:
    season = season_label()
    sections = []
    for conf, name in (("east", "Eastern Conference"), ("west", "Western Conference")):
        teams = [t for t, *_ in conference_table(conf)]
        sections.append(f"""        <h2>{name}</h2>
        <div class="team-grid">
{team_grid(teams)}
        </div>""")
    body = (f'        <p class="lede">Pick a team to see its {season} record against every other NBA team, '
            f'game-by-game results, home and road splits and where it sits in our '
            f'<a href="/nba-power-rankings/">power rankings</a>. Updated {human_date(today)}.</p>\n\n'
            + "\n\n".join(sections))
    return page_shell(
        title=f"NBA Teams {season}: Record vs Every Team | Hoops Graphs",
        description=f"All 30 NBA teams for {season}: head-to-head record against every opponent, results and power ranking. Updated weekly.",
        path="/nba-teams/",
        og_image="/nba-power-rankings/latest.png",
        h1="NBA Teams",
        tagline=f"Every team's {season.replace('-', '–')} record against every other team",
        crumbs=[("Home", "/"), ("Teams", "/nba-teams/")],
        body=body,
        structured=[breadcrumbs(("Home", "/"), ("Teams", "/nba-teams/"))],
        nav_current="/nba-teams/",
    )


def license_page() -> str:
    body = """        <h2>Using our graphs</h2>
        <p class="lede">You may share and republish Hoops Graphs images for free, including on commercial sites, if you credit
            "Hoops Graphs" with a link to <a href="https://hoopsgraphs.com/">hoopsgraphs.com</a>. Please don't remove the credit
            or resell the images.</p>
        <p class="lede">This covers our charts only: NBA team names and logos belong to their owners.</p>"""
    crumbs = [("Home", "/"), ("Image license", LICENSE_PATH)]
    return page_shell(
        title="Image License | Hoops Graphs",
        description="How you can share and republish Hoops Graphs images: free with credit and a link.",
        path=LICENSE_PATH,
        og_image="/nba-power-rankings/latest.png",
        h1="Image License",
        tagline="Free to share with credit and a link",
        crumbs=crumbs,
        body=body,
        structured=[breadcrumbs(*crumbs)],
        nav_current="",
    )


def write_team_pages(today: datetime | None = None):
    today = today or run_date()
    ranks = {r["team"]: r for r in power()}
    out = ROOT / "src" / "web" / "teams"
    out.mkdir(exist_ok=True)
    for team in FULL_NAMES:
        (out / f"{slug(team)}.html").write_text(team_page(team, ranks, today))
    (ROOT / "src" / "web" / "nba-teams.html").write_text(teams_index_page(today))
    (ROOT / "src" / "web" / "image-license.html").write_text(license_page())


if __name__ == "__main__":
    write_team_pages()
    print("wrote team pages")
