"""Generate NBA power rankings from head-to-head results (Bradley-Terry model).

Each team gets a strength s; P(A beats B) = s_A / (s_A + s_B). Strengths are fit
to every game played, so wins over good teams count more than wins over bad ones.
Each team also gets one virtual win and one virtual loss against an average team,
which keeps unbeaten/winless teams finite and the graph connected early in the season.
"""

import base64
from datetime import datetime
from pathlib import Path

import numpy as np
import plotly.graph_objects as go

from src.season import season_label
from src.scrape.teams import TEAMS
from src.scripts.head_to_head_plot import get_head_to_head_cached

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


def compute_power_rankings() -> list[dict]:
    wins = get_head_to_head_cached()["wins"]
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
    # Rank by plain win% for the "vs record" arrows (ties share the better rank).
    pct = {r["team"]: r["w"] / max(r["w"] + r["l"], 1) for r in rows}
    for i, r in enumerate(rows):
        r["rank"] = i + 1
        r["record_rank"] = 1 + sum(p > pct[r["team"]] for p in pct.values())
    return rows


def generate_power_rankings_plot(output_dir: Path = Path(".power_rankings")):
    output_dir.mkdir(exist_ok=True)
    rows = compute_power_rankings()
    n = len(rows)
    text_color = "#1f2937"
    muted = "#6b7280"

    fig = go.Figure()
    fig.add_trace(go.Bar(
        x=[r["vs_avg"] * 100 for r in rows],
        y=list(range(n)),
        orientation="h",
        marker=dict(color=[TEAMS[r["team"]]["color"] for r in rows]),
        width=0.72,
        hoverinfo="skip",
        error_x=dict(type="data", symmetric=False, color="#9ca3af", thickness=1.5, width=4,
                     array=[(r["hi"] - r["vs_avg"]) * 100 for r in rows],
                     arrayminus=[(r["vs_avg"] - r["lo"]) * 100 for r in rows]),
    ))

    annotations = []
    for i, r in enumerate(rows):
        y = i
        annotations += [
            dict(x=-38, y=y, text=f"<b>{r['rank']}</b>", xanchor="right", font=dict(size=14, color=text_color)),
            dict(x=-27, y=y, text=TEAMS[r["team"]]["name"], xanchor="left", font=dict(size=13, color=text_color)),
            dict(x=-1.5, y=y, text=f"{r['w']}-{r['l']}", xanchor="right", font=dict(size=12, color=muted)),
            dict(x=r["hi"] * 100 + 1, y=y, text=f"{r['vs_avg'] * 100:.0f}%", xanchor="left",
                 font=dict(size=12, color=text_color)),
        ]
        delta = r["record_rank"] - r["rank"]
        if abs(delta) >= 2:
            up = delta > 0
            annotations.append(dict(
                x=r["hi"] * 100 + 7, y=y, xanchor="left",
                text=f"{'▲' if up else '▼'} {abs(delta)} vs record",
                font=dict(size=10, color="#16a34a" if up else "#dc2626")))
    for a in annotations:
        a.update(xref="x", yref="y", showarrow=False, yanchor="middle")

    for i, r in enumerate(rows):
        logo = get_logo_base64(r["team"])
        if logo:
            fig.add_layout_image(dict(source=logo, xref="x", yref="y", x=-32, y=i,
                                      sizex=5, sizey=0.8, xanchor="center", yanchor="middle"))

    today = datetime.now().strftime("%B %d, %Y")
    annotations += [
        dict(x=0.5, y=1.05, xref="paper", yref="paper", showarrow=False, xanchor="center",
             text="NBA Power Rankings", font=dict(size=20, color=text_color)),
        dict(x=0.5, y=1.025, xref="paper", yref="paper", showarrow=False, xanchor="center",
             text=f"{season_label('–')} Season  ·  {today}  ·  ranked by who you beat, not just how often",
             font=dict(size=11, color=muted)),
        dict(x=0.5, y=-0.03, xref="paper", yref="paper", showarrow=False, xanchor="center",
             text="Bar = chance to beat a league-average team (Bradley-Terry fit to every head-to-head result)  ·  whiskers = 95% interval",
             font=dict(size=11, color=muted)),
    ]

    fig.update_layout(
        annotations=annotations,
        font=dict(family="Arial, Helvetica, sans-serif", color=text_color),
        paper_bgcolor="#ffffff",
        plot_bgcolor="#ffffff",
        showlegend=False,
        xaxis=dict(range=[-41, 125], showgrid=False, zeroline=False, showticklabels=False),
        yaxis=dict(range=[n - 0.4, -0.6], showgrid=False, zeroline=False, showticklabels=False),
        shapes=[dict(type="line", x0=50, x1=50, y0=-0.5, y1=n - 0.5, xref="x", yref="y",
                     line=dict(color="#d1d5db", width=1, dash="dot"))],
        width=800,
        height=1100,
        margin=dict(l=10, r=10, t=80, b=40),
    )

    output_path = output_dir / "power_rankings.png"
    fig.write_image(str(output_path), scale=2)
    print(f"Saved: {output_path}")
    return output_path


if __name__ == "__main__":
    generate_power_rankings_plot()
