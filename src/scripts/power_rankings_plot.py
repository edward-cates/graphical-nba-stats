"""Generate NBA power rankings from head-to-head results (Bradley-Terry model).

Each team gets a strength s; P(A beats B) = s_A / (s_A + s_B). Strengths are fit
to every game played, so wins over good teams count more than wins over bad ones.
Each team also gets one virtual win and one virtual loss against an average team,
which keeps unbeaten/winless teams finite and the graph connected early in the season.
"""

import base64
import sys
from datetime import datetime
from pathlib import Path

import numpy as np
import plotly.graph_objects as go

from src.run_date import run_date
from src.season import season_label
from src.scrape.teams import TEAMS
from src.scrape.team_wins_losses import get_team_wins_losses_cached

LOGO_DIR = Path("img/logos")


def get_logo_base64(team: str) -> str | None:
    logo_path = LOGO_DIR / f"{team}.png"
    if not logo_path.exists():
        return None
    return "data:image/png;base64," + base64.b64encode(logo_path.read_bytes()).decode()


def bradley_terry(wins: dict) -> tuple[dict, dict]:
    """wins[a][b] = games a won vs b  ->  ({team: strength}, {team: SE of log strength}).

    The virtual games vs an s=1 team anchor the scale, so no renormalizing is needed
    and the Fisher information is invertible (it gives the standard errors)."""
    teams = sorted(wins)
    m = np.array([[wins[a].get(b, 0) for b in teams] for a in teams], float)
    games = m + m.T
    s = np.ones(len(teams))
    for _ in range(10000):  # MM updates (Hunter 2004); prior = 1-1 vs an s=1 team
        new = (m.sum(1) + 1) / ((games / (s[:, None] + s[None, :])).sum(1) + 2 / (s + 1))
        if np.abs(new - s).max() < 1e-12:
            break
        s = new
    s = new
    p = s[:, None] / (s[:, None] + s[None, :])
    info = -games * p * p.T  # off-diagonal: -n_ij p_ij (1 - p_ij)
    np.fill_diagonal(info, 0)
    np.fill_diagonal(info, -info.sum(1) + 2 * s / (s + 1) ** 2)
    se = np.sqrt(np.diag(np.linalg.inv(info)))
    return dict(zip(teams, s)), dict(zip(teams, se))


def head_to_head_wins(before: str | None = None) -> dict:
    """wins[a][b] = games a won vs b, counting only games dated before `before` (YYYY-MM-DD)."""
    cutoff = before[2:] if before else None  # game dates are YY-MM-DD
    wins = {team: {opp: 0 for opp in TEAMS} for team in TEAMS}
    for team in TEAMS:
        for game in get_team_wins_losses_cached(team):
            if game["win"] and game["opponent_abbrev"] in TEAMS and (not cutoff or game["date"] < cutoff):
                wins[team][game["opponent_abbrev"]] += 1
    return wins


def compute_power_rankings(before: str | None = None) -> list[dict]:
    wins = head_to_head_wins(before)
    strength, se = bradley_terry(wins)
    rows = []
    for team, s in strength.items():
        lo, hi = s * np.exp(-1.96 * se[team]), s * np.exp(1.96 * se[team])
        w = sum(wins[team].values())
        l = sum(wins[opp][team] for opp in wins)
        rows.append({"team": team, "w": w, "l": l, "strength": s,
                     "vs_avg": s / (s + 1),
                     "lo": lo / (lo + 1), "hi": hi / (hi + 1)})  # 95% interval  # chance to beat a league-average team
    rows.sort(key=lambda r: -r["strength"])
    # "vs W%" arrows: spots above/below the team's win% rank. Teams tied on win% share
    # a range of ranks; anywhere inside that range counts as no move.
    pct = {r["team"]: r["w"] / max(r["w"] + r["l"], 1) for r in rows}
    for i, r in enumerate(rows):
        r["rank"] = rank = i + 1
        best = 1 + sum(p > pct[r["team"]] for p in pct.values())
        worst = sum(p >= pct[r["team"]] for p in pct.values())
        r["vs_record"] = best - rank if rank < best else (worst - rank if rank > worst else 0)
    return rows


def generate_power_rankings_plot(output_dir: Path = Path(".power_rankings"), before: str | None = None):
    """Render the rankings. `before` (YYYY-MM-DD) backfills a past week: only earlier games count."""
    output_dir.mkdir(exist_ok=True)
    rows = compute_power_rankings(before)
    n = len(rows)

    text_color = "#1f2937"
    muted = "#6b7280"
    grid_color = "#e5e5e5"
    stripe = "#f7f7f8"
    domain = (0.40, 0.93)  # chart part of the width; the table sits to its left

    fig = go.Figure()
    shapes, annotations = [], []

    # Zebra stripes across the full width, table included.
    for i in range(0, n, 2):
        shapes.append(dict(type="rect", xref="paper", yref="y", x0=-0.01, x1=1.0, y0=i - 0.5, y1=i + 0.5,
                           fillcolor=stripe, line=dict(width=0), layer="below"))
    # Top-8 / bottom cut-off is noise early on; one divider after the top 10 helps scanning.
    shapes.append(dict(type="line", xref="paper", yref="y", x0=-0.01, x1=1.0, y0=9.5, y1=9.5,
                       line=dict(color="#d1d5db", width=1)))

    for i, r in enumerate(rows):
        info = TEAMS[r["team"]]
        lo, mid, hi = r["lo"] * 100, r["vs_avg"] * 100, r["hi"] * 100
        # 95% interval: soft team-colored capsule
        fig.add_trace(go.Scatter(x=[lo, hi], y=[i, i], mode="lines", hoverinfo="skip",
                                 line=dict(color=info["color"], width=16), opacity=0.22))
        fig.add_trace(go.Scatter(x=[lo, hi], y=[i, i], mode="lines", hoverinfo="skip",
                                 line=dict(color=info["color"], width=2), opacity=0.55))
        # Estimate: the same two-color dot as the standings chart's line ends
        fig.add_trace(go.Scatter(x=[mid], y=[i], mode="markers", hoverinfo="skip",
                                 marker=dict(size=22, color=info["color"], line=dict(color=info["color2"], width=3))))
        annotations.append(dict(x=hi + 1.5, y=i, xref="x", yref="y", xanchor="left", showarrow=False,
                                text=f"<b>{mid:.0f}%</b>", font=dict(size=15, color=text_color)))

        # Table columns (paper x)
        annotations += [
            dict(x=0.03, y=i, text=f"<b>{r['rank']}</b>", xanchor="right", font=dict(size=18, color=text_color)),
            dict(x=0.095, y=i, text=info["name"], xanchor="left", font=dict(size=16, color=text_color)),
            dict(x=0.29, y=i, text=f"{r['w']}-{r['l']}", xanchor="right", font=dict(size=15, color=muted)),
        ]
        delta = r["vs_record"]
        if delta:
            annotations.append(dict(
                x=0.355, y=i, xanchor="right",
                text=f"<b>{'▲' if delta > 0 else '▼'}{abs(delta)}</b>",
                font=dict(size=13, color="#059669" if delta > 0 else "#dc2626")))
        logo = get_logo_base64(r["team"])
        if logo:
            fig.add_layout_image(dict(source=logo, xref="paper", yref="y", x=0.062, y=i,
                                      sizex=0.045, sizey=0.8, xanchor="center", yanchor="middle"))
    for a in annotations:
        a.setdefault("xref", "paper")
        a.setdefault("yref", "y")
        a.update(showarrow=False, yanchor="middle")

    # Column headers
    for x, text, anchor in [(0.29, "W-L", "right"), (0.355, "vs W%", "right")]:
        annotations.append(dict(x=x, y=-0.95, xref="paper", yref="y", text=text, xanchor=anchor, yanchor="middle",
                                showarrow=False, font=dict(size=12, color=muted)))
    annotations.append(dict(x=50, y=-0.95, xref="x", yref="y", text="average team", xanchor="center",
                            yanchor="middle", showarrow=False, font=dict(size=12, color=muted)))

    today = (datetime.strptime(before, "%Y-%m-%d") if before else run_date()).strftime("%B %d, %Y")
    annotations += [
        dict(x=0, y=1.075, xref="paper", yref="paper", xanchor="left", yanchor="bottom", showarrow=False,
             text="<b>NBA Power Rankings</b>", font=dict(size=32, color=text_color)),
        dict(x=0, y=1.05, xref="paper", yref="paper", xanchor="left", yanchor="bottom", showarrow=False,
             text=f"{season_label('-')} Season · Ranked by who you beat · {today}", font=dict(size=16, color=muted)),
        dict(x=0, y=-0.035, xref="paper", yref="paper", xanchor="left", yanchor="top", showarrow=False,
             text="Dot = chance to beat an average team · band = 95% range · "
                  "Bradley-Terry model fit to every head-to-head result",
             font=dict(size=13, color=muted)),
    ]

    fig.update_layout(
        shapes=shapes,
        annotations=annotations,
        font=dict(family="Arial, Helvetica, sans-serif", color=text_color),
        paper_bgcolor="#ffffff",
        plot_bgcolor="rgba(0,0,0,0)",
        showlegend=False,
        xaxis=dict(domain=list(domain), range=[5, 112], tickvals=[25, 50, 75, 100], ticktext=["25%", "50%", "75%", "100%"], ticksuffix="%", side="top",
                   gridcolor=grid_color, zeroline=False, showline=False,
                   tickfont=dict(size=13, color=muted)),
        yaxis=dict(range=[n - 0.5, -1.4], showgrid=False, zeroline=False, showticklabels=False),
        width=1200,
        height=1950,
        margin=dict(l=20, r=30, t=175, b=90),
    )
    # Emphasize the 50% line like the .500 line on the standings chart
    fig.add_shape(type="line", xref="x", yref="y", x0=50, x1=50, y0=-0.5, y1=n - 0.5,
                  line=dict(color="#9ca3af", width=2), layer="below")

    output_path = output_dir / "power_rankings.png"
    fig.write_image(str(output_path), scale=2)
    print(f"Saved: {output_path}")
    return output_path


if __name__ == "__main__":
    generate_power_rankings_plot(before=sys.argv[1] if len(sys.argv) > 1 else None)
