"""Build this week's ready-to-paste r/nba post from the power-rankings page and post it to Zipper."""
import glob, html, re, subprocess, sys

page = open("src/web/nba-power-rankings.html").read()
page = re.sub(r"(?s)<(script|style).*?</\1>", "", page)
text = html.unescape(re.sub(r"\s+", " ", re.sub(r"<[^>]+>", " ", page)))
m = re.search(r"Week (\d+) (\w+ \d+, \d{4}) (.*?) Ranked by who you beat", text)
if not m:
    sys.exit("couldn't find this week's summary")
week, date, summary = m.groups()
summary = re.sub(r" ([.,])", r"\1", summary).strip()
top = re.search(r"The (.+?) are No\. 1", summary)
title = f"[OC] NBA power rankings by who you beat, not just how often: {top.group(1) if top else 'Week ' + week} No. 1 (Week {week})"
img = sorted(glob.glob("img/power-rankings/nba-power-rankings-*.png"))[-1]

msg = f"""**r/nba draft, Week {week}.** Post the attached image (no Spoiler/NSFW tags; flair: Original Content or closest).

**Title:** {title}

**Body text:**
Ratings come from a Bradley-Terry model on every game this season, so beating a good team counts more than beating a bad one. Dots = rating, bars = 95% intervals.

{summary}

**Then comment on your own post:**
Updated every Tuesday, along with standings-over-time and head-to-head graphs: hoopsgraphs.com"""
subprocess.run(["zipper-post", "--file", img, msg], check=True)
