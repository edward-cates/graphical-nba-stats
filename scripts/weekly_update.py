#!/usr/bin/env python3
"""Weekly update: generates graphs, copies images, updates all site files."""

import os
import re
import shutil
import subprocess
import sys
from datetime import datetime
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from src.run_date import default_run_date  # noqa: E402
from src.season import season_label  # noqa: E402

SEASON = season_label()


def fatal(msg: str):
    print(f"ERROR: {msg}", file=sys.stderr)
    sys.exit(1)


def human_date(dt: datetime) -> str:
    return f"{dt.strftime('%B')} {dt.day}, {dt.year}"


def insert_after(content: str, marker: str, insertion: str) -> str:
    idx = content.find(marker)
    if idx == -1:
        fatal(f"Marker not found: {marker!r}")
    end = idx + len(marker)
    return content[:end] + insertion + content[end:]


def insert_after_in_section(content: str, section_marker: str, after_tag: str, insertion: str) -> str:
    section_idx = content.find(section_marker)
    if section_idx == -1:
        fatal(f"Section not found: {section_marker!r}")
    tag_idx = content.find(after_tag, section_idx)
    if tag_idx == -1:
        fatal(f"Tag not found after section {section_marker!r}: {after_tag!r}")
    end = tag_idx + len(after_tag)
    return content[:end] + insertion + content[end:]


def generate_graphs():
    targets = [
        ("East standings", ["src.scripts.standings_plot", "east"]),
        ("West standings", ["src.scripts.standings_plot", "west"]),
        ("Head-to-head", ["src.scripts.head_to_head_plot"]),
        ("East vs West", ["src.scripts.conference_battle_plot"]),
        ("Power rankings", ["src.scripts.power_rankings_plot"]),
    ]
    for label, module in targets:
        print(f"  {label}...")
        result = subprocess.run([sys.executable, "-m", *module], cwd=ROOT, capture_output=True, text=True)
        if result.returncode != 0:
            print(result.stdout, file=sys.stderr)
            print(result.stderr, file=sys.stderr)
            fatal(f"Graph generation failed: {label}")


def average_games_played() -> int:
    from src.scrape.team_wins_losses import get_team_wins_losses_cached
    from src.scrape.teams import TEAMS

    counts = [len(get_team_wins_losses_cached(team, ROOT / ".teams")) for team in TEAMS]
    return round(sum(counts) / len(counts))


def copy_images(date: str):
    copies = [
        (".standings/east_standings.png", f"img/standings/nba-eastern-conference-cumulative-standings-{date}.png"),
        (".standings/west_standings.png", f"img/standings/nba-western-conference-cumulative-standings-{date}.png"),
        (".head_to_head/head_to_head.png", f"img/head-to-head/nba-head-to-head-{date}.png"),
        (".conference_battle/conference_battle.png", f"img/east-vs-west/nba-east-vs-west-{date}.png"),
        (".power_rankings/power_rankings.png", f"img/power-rankings/nba-power-rankings-{date}.png"),
    ]
    for src, dst in copies:
        src_path = ROOT / src
        if not src_path.exists():
            fatal(f"Generated image not found: {src}")
        (ROOT / dst).parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(src_path, ROOT / dst)


def update_main_py(date: str, date_under: str, prev_date: str):
    path = ROOT / "src" / "main.py"
    content = path.read_text()

    routes = [
        (
            "# STANDINGS - Eastern Conference",
            f'''@app.get("/nba-standings/eastern-conference/{date}.png")
async def standings_east_{date_under}():
    return FileResponse(
        "img/standings/nba-eastern-conference-cumulative-standings-{date}.png",
        media_type="image/png",
        headers=CACHE_HEADERS,
    )''',
        ),
        (
            "# STANDINGS - Western Conference",
            f'''@app.get("/nba-standings/western-conference/{date}.png")
async def standings_west_{date_under}():
    return FileResponse(
        "img/standings/nba-western-conference-cumulative-standings-{date}.png",
        media_type="image/png",
        headers=CACHE_HEADERS,
    )''',
        ),
        (
            "# HEAD-TO-HEAD",
            f'''@app.get("/nba-head-to-head/{date}.png")
async def head_to_head_{date_under}():
    return FileResponse(
        "img/head-to-head/nba-head-to-head-{date}.png",
        media_type="image/png",
        headers=CACHE_HEADERS,
    )''',
        ),
        (
            "# EAST VS WEST",
            f'''@app.get("/nba-east-vs-west/{date}.png")
async def east_vs_west_{date_under}():
    return FileResponse(
        "img/east-vs-west/nba-east-vs-west-{date}.png",
        media_type="image/png",
        headers=CACHE_HEADERS,
    )''',
        ),
        (
            "# POWER RANKINGS",
            power_rankings_route(date, date_under),
        ),
    ]

    for section_marker, route_block in routes:
        idx = content.find(section_marker)
        if idx == -1:
            fatal(f"Section not found in main.py: {section_marker}")
        app_idx = content.find("@app.get", idx + len(section_marker))
        if app_idx == -1:
            fatal(f"No @app.get found after section: {section_marker}")
        content = content[:app_idx] + route_block + "\n\n\n" + content[app_idx:]

    latest_patterns = [
        (r'(async def standings_east_latest\(\):\s+return FileResponse\(\s+"img/standings/nba-eastern-conference-cumulative-standings-)\d{4}-\d{2}-\d{2}(\.png")',
         rf'\g<1>{date}\g<2>'),
        (r'(async def standings_west_latest\(\):\s+return FileResponse\(\s+"img/standings/nba-western-conference-cumulative-standings-)\d{4}-\d{2}-\d{2}(\.png")',
         rf'\g<1>{date}\g<2>'),
        (r'(async def head_to_head_latest\(\):\s+return FileResponse\(\s+"img/head-to-head/nba-head-to-head-)\d{4}-\d{2}-\d{2}(\.png")',
         rf'\g<1>{date}\g<2>'),
        (r'(async def east_vs_west_latest\(\):\s+return FileResponse\(\s+"img/east-vs-west/nba-east-vs-west-)\d{4}-\d{2}-\d{2}(\.png")',
         rf'\g<1>{date}\g<2>'),
        (r'(async def power_rankings_latest\(\):\s+return FileResponse\(\s+"img/power-rankings/nba-power-rankings-)\d{4}-\d{2}-\d{2}(\.png")',
         rf'\g<1>{date}\g<2>'),
    ]

    for pattern, replacement in latest_patterns:
        content, n = re.subn(pattern, replacement, content)
        if n != 1:
            fatal(f"Expected 1 replacement for latest route, got {n}")

    path.write_text(content)


def update_index_html(date_human: str, week: int, games: str):
    path = ROOT / "src" / "web" / "index.html"
    content = path.read_text()

    content, n = re.subn(r'<p class="section-meta">Week \d+ · [^<]+</p>',
                         f'<p class="section-meta">Week {week} · {date_human}</p>', content)
    if n != 1:
        fatal(f"Expected 1 week section-meta in index.html, found {n}")
    content, n = re.subn(r'<p class="section-meta">[A-Z][a-z]+ \d{1,2}, \d{4}</p>',
                         f'<p class="section-meta">{date_human}</p>', content)
    if n != 3:
        fatal(f"Expected 3 date-only section-meta in index.html, found {n}")
    content = re.sub(r"Games over \.500 through ~?\d+ games played", f"Games over .500 through {games} games played", content)

    path.write_text(content)


def update_standings_html(date: str, date_human: str, week: int, games: str):
    path = ROOT / "src" / "web" / "nba-standings.html"
    content = path.read_text()

    block = f'''
        <!-- Week {week}: {date_human} -->
        <article class="standings-week" id="{date}">
            <header class="week-header">
                <h2>Week {week}</h2>
                <time datetime="{date}">{date_human}</time>
            </header>

            <div class="standings-grid">
                <article class="standings-card">
                    <figure>
                        <a href="/nba-standings/eastern-conference/{date}.png" title="View full size">
                            <div class="card-header">
                                <h3>Eastern Conference</h3>
                                <span class="conference-badge east">East</span>
                            </div>
                            <img
                                src="/nba-standings/eastern-conference/{date}.png"
                                alt="NBA Eastern Conference Cumulative Standings Graph {date_human} - Shows win-loss record progression for all 15 Eastern Conference teams through the {SEASON} NBA season"
                                width="1200"
                                height="800"
                                loading="lazy"
                            >
                        </a>
                        <figcaption class="card-footer">
                            Games over .500 through {games} games played
                        </figcaption>
                    </figure>
                </article>

                <article class="standings-card">
                    <figure>
                        <a href="/nba-standings/western-conference/{date}.png" title="View full size">
                            <div class="card-header">
                                <h3>Western Conference</h3>
                                <span class="conference-badge west">West</span>
                            </div>
                            <img
                                src="/nba-standings/western-conference/{date}.png"
                                alt="NBA Western Conference Cumulative Standings Graph {date_human} - Shows win-loss record progression for all 15 Western Conference teams through the {SEASON} NBA season"
                                width="1200"
                                height="800"
                                loading="lazy"
                            >
                        </a>
                        <figcaption class="card-footer">
                            Games over .500 through {games} games played
                        </figcaption>
                    </figure>
                </article>
            </div>
        </article>
        '''

    content = insert_after(content, "<main>\n", block)
    path.write_text(content)


def update_head_to_head_html(date: str, date_human: str, week: int):
    path = ROOT / "src" / "web" / "nba-head-to-head.html"
    content = path.read_text()

    block = f'''
        <!-- {date_human} -->
        <article class="graph-week" id="{date}">
            <header class="week-header">
                <h2>Week {week}</h2>
                <time datetime="{date}">{date_human}</time>
            </header>

            <article class="graph-card">
                <figure>
                    <a href="/nba-head-to-head/{date}.png" title="View full size">
                        <img
                            src="/nba-head-to-head/{date}.png"
                            alt="NBA Head-to-Head Records Heatmap {date_human} - Shows every team's record against every other team in the {SEASON} NBA season"
                            width="1000"
                            height="1000"
                            loading="lazy"
                        >
                    </a>
                    <figcaption class="card-footer">
                        Every team's record against every other team
                    </figcaption>
                </figure>
            </article>
        </article>
        '''

    content = insert_after(content, "<main>\n", block)
    path.write_text(content)


def update_east_vs_west_html(date: str, date_human: str, week: int):
    path = ROOT / "src" / "web" / "nba-east-vs-west.html"
    content = path.read_text()

    block = f'''
        <!-- {date_human} -->
        <article class="graph-week" id="{date}">
            <header class="week-header">
                <h2>Week {week}</h2>
                <time datetime="{date}">{date_human}</time>
            </header>

            <article class="graph-card">
                <figure>
                    <a href="/nba-east-vs-west/{date}.png" title="View full size">
                        <img
                            src="/nba-east-vs-west/{date}.png"
                            alt="NBA East vs West Conference Battle {date_human} - Shows cumulative inter-conference record throughout the {SEASON} NBA season"
                            width="900"
                            height="450"
                            loading="lazy"
                        >
                    </a>
                    <figcaption class="card-footer">
                        Cumulative inter-conference record
                    </figcaption>
                </figure>
            </article>
        </article>
        '''

    content = insert_after(content, "<main>\n", block)
    path.write_text(content)


def power_rankings_route(date: str, date_under: str) -> str:
    return f'''@app.get("/nba-power-rankings/{date}.png")
async def power_rankings_{date_under}():
    return FileResponse(
        "img/power-rankings/nba-power-rankings-{date}.png",
        media_type="image/png",
        headers=CACHE_HEADERS,
    )'''


def power_rankings_week_html(date: str, date_human: str, week: int) -> str:
    return f'''
        <!-- {date_human} -->
        <article class="graph-week" id="{date}">
            <header class="week-header">
                <h2>Week {week}</h2>
                <time datetime="{date}">{date_human}</time>
            </header>

            <article class="graph-card">
                <figure>
                    <a href="/nba-power-rankings/{date}.png" title="View full size">
                        <img
                            src="/nba-power-rankings/{date}.png"
                            alt="NBA Power Rankings {date_human} - All 30 teams ranked by strength of their wins, with 95% ranges, in the {SEASON} NBA season"
                            width="1200"
                            height="1950"
                            loading="lazy"
                        >
                    </a>
                    <figcaption class="card-footer">
                        Ranked by who you beat, not just how often
                    </figcaption>
                </figure>
            </article>
        </article>
        '''


def update_power_rankings_html(date: str, date_human: str, week: int):
    path = ROOT / "src" / "web" / "nba-power-rankings.html"
    content = path.read_text()
    content = insert_after(content, "<main>\n", power_rankings_week_html(date, date_human, week))
    path.write_text(content)


def power_rankings_sitemap_images(date: str, date_human: str) -> str:
    return f"""
    <image:image>
      <image:loc>https://hoopsgraphs.com/nba-power-rankings/{date}.png</image:loc>
      <image:title>NBA Power Rankings - {date_human}</image:title>
      <image:caption>NBA power rankings by strength of wins (Bradley-Terry) through {date_human}</image:caption>
    </image:image>"""


def teams_sitemap_block(date: str) -> str:
    from src.site_content import FULL_NAMES, team_url
    urls = ["/nba-teams/"] + [team_url(t) for t in FULL_NAMES]
    entries = "".join(f"""
  <url>
    <loc>https://hoopsgraphs.com{u}</loc>
    <lastmod>{date}</lastmod>
    <changefreq>weekly</changefreq>
    <priority>{"0.8" if u == "/nba-teams/" else "0.7"}</priority>
  </url>""" for u in urls)
    return f"<!-- Teams -->{entries}\n  <!-- /Teams -->"


def update_text_content(date: str, prev_date: str):
    """Weekly summaries under each new week, the homepage 'This Week' box, and the 30 team pages."""
    from src.site_content import SUMMARIES, insert_week_summary, replace_between, this_week_html, write_team_pages
    for page, summary in SUMMARIES.items():
        insert_week_summary(ROOT / "src" / "web" / page, date, summary(date, prev_date))
    index = ROOT / "src" / "web" / "index.html"
    index.write_text(replace_between(index.read_text(), "<!-- this-week -->", "<!-- /this-week -->",
                                     this_week_html(date, prev_date)))
    write_team_pages(datetime.strptime(date, "%Y-%m-%d"))


def update_sitemap(date: str, date_human: str, prev_date: str):
    path = ROOT / "src" / "web" / "sitemap.xml"
    content = path.read_text()

    # Bump lastmod only on the live pages, not on past seasons' archives.
    for loc in ["/", "/nba-standings/", "/nba-head-to-head/", "/nba-east-vs-west/", "/nba-power-rankings/"]:
        content = re.sub(rf"(<loc>https://hoopsgraphs.com{re.escape(loc)}</loc>\s*<lastmod>)[^<]+", rf"\g<1>{date}", content)

    standings_images = f"""
    <image:image>
      <image:loc>https://hoopsgraphs.com/nba-standings/eastern-conference/{date}.png</image:loc>
      <image:title>NBA Eastern Conference Standings Over Time - {date_human}</image:title>
      <image:caption>Graph showing NBA Eastern Conference standings over time through {date_human}</image:caption>
    </image:image>
    <image:image>
      <image:loc>https://hoopsgraphs.com/nba-standings/western-conference/{date}.png</image:loc>
      <image:title>NBA Western Conference Standings Over Time - {date_human}</image:title>
      <image:caption>Graph showing NBA Western Conference standings over time through {date_human}</image:caption>
    </image:image>"""
    content = insert_after_in_section(content, "<!-- Standings Archive -->", "<priority>0.9</priority>", standings_images)

    h2h_images = f"""
    <image:image>
      <image:loc>https://hoopsgraphs.com/nba-head-to-head/{date}.png</image:loc>
      <image:title>NBA Head-to-Head Records - {date_human}</image:title>
      <image:caption>Heatmap showing every NBA team's record against every other team through {date_human}</image:caption>
    </image:image>"""
    content = insert_after_in_section(content, "<!-- Head-to-Head Archive -->", "<priority>0.9</priority>", h2h_images)

    evw_images = f"""
    <image:image>
      <image:loc>https://hoopsgraphs.com/nba-east-vs-west/{date}.png</image:loc>
      <image:title>NBA East vs West Conference Battle - {date_human}</image:title>
      <image:caption>Graph showing cumulative inter-conference record between East and West through {date_human}</image:caption>
    </image:image>"""
    content = insert_after_in_section(content, "<!-- East vs West Archive -->", "<priority>0.9</priority>", evw_images)

    content = insert_after_in_section(content, "<!-- Power Rankings Archive -->", "<priority>0.9</priority>",
                                      power_rankings_sitemap_images(date, date_human))

    from src.site_content import replace_between
    content = replace_between(content, "<!-- Teams -->", "<!-- /Teams -->", teams_sitemap_block(date))

    path.write_text(content)


def main():
    date_str = sys.argv[1] if len(sys.argv) > 1 else default_run_date().strftime("%Y-%m-%d")

    try:
        date = datetime.strptime(date_str, "%Y-%m-%d")
    except ValueError:
        fatal(f"Invalid date format: {date_str}. Expected YYYY-MM-DD.")

    DATE = date.strftime("%Y-%m-%d")
    os.environ["HOOPSGRAPHS_DATE"] = DATE  # graph titles use the same date (subprocesses inherit it)
    DATE_UNDER = DATE.replace("-", "_")
    DATE_HUMAN = human_date(date)

    main_py = (ROOT / "src" / "main.py").read_text()
    m = re.search(r'async def standings_east_latest\b.*?standings-(\d{4}-\d{2}-\d{2})\.png', main_py, re.DOTALL)
    if not m:
        fatal("Could not find previous date in main.py latest route")
    PREV_DATE = m.group(1)
    prev = datetime.strptime(PREV_DATE, "%Y-%m-%d")
    PREV_DATE_HUMAN = human_date(prev)

    if DATE == PREV_DATE:
        fatal(f"Date {DATE} already exists in the site")

    standings_html = (ROOT / "src" / "web" / "nba-standings.html").read_text()
    m = re.search(r'<h2>Week (\d+)</h2>', standings_html)
    PREV_WEEK = int(m.group(1)) if m else 0  # no weeks yet: first update of a new season
    WEEK = PREV_WEEK + 1

    print(f"Week {WEEK}: {DATE} ({DATE_HUMAN})")
    print(f"Previous: Week {PREV_WEEK}, {PREV_DATE}")
    print()

    print("Generating graphs...")
    generate_graphs()
    print()

    GAMES = f"~{average_games_played()}"

    print("Copying images...")
    copy_images(DATE)
    print()

    print("Updating site files...")
    update_main_py(DATE, DATE_UNDER, PREV_DATE)
    update_index_html(DATE_HUMAN, WEEK, GAMES)
    update_standings_html(DATE, DATE_HUMAN, WEEK, GAMES)
    update_head_to_head_html(DATE, DATE_HUMAN, WEEK)
    update_east_vs_west_html(DATE, DATE_HUMAN, WEEK)
    update_power_rankings_html(DATE, DATE_HUMAN, WEEK)
    update_text_content(DATE, PREV_DATE)
    update_sitemap(DATE, DATE_HUMAN, PREV_DATE)
    print()

    print("Done!")


if __name__ == "__main__":
    main()
