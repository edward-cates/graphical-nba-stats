import os
from pathlib import Path
import json

from fastapi import FastAPI
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse, HTMLResponse, Response

# Load environment variables from .env.json
env_path = Path('.env.json')
if env_path.exists():
    with open(env_path) as f:
        env_vars = json.load(f)
        for key, value in env_vars.items():
            os.environ[key] = str(value)

app = FastAPI()

TEAM_SLUGS = {p.stem for p in Path("src/web/teams").glob("*.html")}


@app.middleware("http")
async def answer_head_requests(request, call_next):
    # FastAPI routes only answer GET; crawlers and link checkers also send HEAD.
    if request.method != "HEAD":
        return await call_next(request)
    request.scope["method"] = "GET"
    response = await call_next(request)
    return Response(status_code=response.status_code, headers=dict(response.headers))

# Mount static files
app.mount("/static", StaticFiles(directory="src/web"), name="static")
app.mount("/img", StaticFiles(directory="img"), name="images")

# Cache headers for immutable images
CACHE_HEADERS = {"Cache-Control": "public, max-age=31536000, immutable"}


# =============================================================================
# STANDINGS - Eastern Conference
# =============================================================================

@app.get("/nba-standings/eastern-conference/2026-12-29.png")
async def standings_east_2026_12_29():
    return FileResponse(
        "img/standings/nba-eastern-conference-cumulative-standings-2026-12-29.png",
        media_type="image/png",
        headers=CACHE_HEADERS,
    )


@app.get("/nba-standings/eastern-conference/2026-12-22.png")
async def standings_east_2026_12_22():
    return FileResponse(
        "img/standings/nba-eastern-conference-cumulative-standings-2026-12-22.png",
        media_type="image/png",
        headers=CACHE_HEADERS,
    )


@app.get("/nba-standings/eastern-conference/2026-12-15.png")
async def standings_east_2026_12_15():
    return FileResponse(
        "img/standings/nba-eastern-conference-cumulative-standings-2026-12-15.png",
        media_type="image/png",
        headers=CACHE_HEADERS,
    )


@app.get("/nba-standings/eastern-conference/2026-12-09.png")
async def standings_east_2026_12_09():
    return FileResponse(
        "img/standings/nba-eastern-conference-cumulative-standings-2026-12-09.png",
        media_type="image/png",
        headers=CACHE_HEADERS,
    )


@app.get("/nba-standings/eastern-conference/2026-12-02.png")
async def standings_east_2026_12_02():
    return FileResponse(
        "img/standings/nba-eastern-conference-cumulative-standings-2026-12-02.png",
        media_type="image/png",
        headers=CACHE_HEADERS,
    )


@app.get("/nba-standings/eastern-conference/2026-11-24.png")
async def standings_east_2026_11_24():
    return FileResponse(
        "img/standings/nba-eastern-conference-cumulative-standings-2026-11-24.png",
        media_type="image/png",
        headers=CACHE_HEADERS,
    )


@app.get("/nba-standings/eastern-conference/2026-11-17.png")
async def standings_east_2026_11_17():
    return FileResponse(
        "img/standings/nba-eastern-conference-cumulative-standings-2026-11-17.png",
        media_type="image/png",
        headers=CACHE_HEADERS,
    )


@app.get("/nba-standings/eastern-conference/2026-11-10.png")
async def standings_east_2026_11_10():
    return FileResponse(
        "img/standings/nba-eastern-conference-cumulative-standings-2026-11-10.png",
        media_type="image/png",
        headers=CACHE_HEADERS,
    )


@app.get("/nba-standings/eastern-conference/2026-11-03.png")
async def standings_east_2026_11_03():
    return FileResponse(
        "img/standings/nba-eastern-conference-cumulative-standings-2026-11-03.png",
        media_type="image/png",
        headers=CACHE_HEADERS,
    )


@app.get("/nba-standings/eastern-conference/2026-10-27.png")
async def standings_east_2026_10_27():
    return FileResponse(
        "img/standings/nba-eastern-conference-cumulative-standings-2026-10-27.png",
        media_type="image/png",
        headers=CACHE_HEADERS,
    )


@app.get("/nba-standings/eastern-conference/2026-10-21.png")
async def standings_east_2026_10_21():
    return FileResponse(
        "img/standings/nba-eastern-conference-cumulative-standings-2026-10-21.png",
        media_type="image/png",
        headers=CACHE_HEADERS,
    )


@app.get("/nba-standings/eastern-conference/2026-04-21.png")
async def standings_east_2026_04_21():
    return FileResponse(
        "img/standings/nba-eastern-conference-cumulative-standings-2026-04-21.png",
        media_type="image/png",
        headers=CACHE_HEADERS,
    )


@app.get("/nba-standings/eastern-conference/2026-04-19.png")
async def standings_east_2026_04_19():
    return FileResponse(
        "img/standings/nba-eastern-conference-cumulative-standings-2026-04-19.png",
        media_type="image/png",
        headers=CACHE_HEADERS,
    )


@app.get("/nba-standings/eastern-conference/2026-04-07.png")
async def standings_east_2026_04_07():
    return FileResponse(
        "img/standings/nba-eastern-conference-cumulative-standings-2026-04-07.png",
        media_type="image/png",
        headers=CACHE_HEADERS,
    )


@app.get("/nba-standings/eastern-conference/2026-03-31.png")
async def standings_east_2026_03_31():
    return FileResponse(
        "img/standings/nba-eastern-conference-cumulative-standings-2026-03-31.png",
        media_type="image/png",
        headers=CACHE_HEADERS,
    )


@app.get("/nba-standings/eastern-conference/2026-03-24.png")
async def standings_east_2026_03_24():
    return FileResponse(
        "img/standings/nba-eastern-conference-cumulative-standings-2026-03-24.png",
        media_type="image/png",
        headers=CACHE_HEADERS,
    )


@app.get("/nba-standings/eastern-conference/2026-03-17.png")
async def standings_east_2026_03_17():
    return FileResponse(
        "img/standings/nba-eastern-conference-cumulative-standings-2026-03-17.png",
        media_type="image/png",
        headers=CACHE_HEADERS,
    )


@app.get("/nba-standings/eastern-conference/2026-03-10.png")
async def standings_east_2026_03_10():
    return FileResponse(
        "img/standings/nba-eastern-conference-cumulative-standings-2026-03-10.png",
        media_type="image/png",
        headers=CACHE_HEADERS,
    )


@app.get("/nba-standings/eastern-conference/2026-03-03.png")
async def standings_east_2026_03_03():
    return FileResponse(
        "img/standings/nba-eastern-conference-cumulative-standings-2026-03-03.png",
        media_type="image/png",
        headers=CACHE_HEADERS,
    )


@app.get("/nba-standings/eastern-conference/2026-02-26.png")
async def standings_east_2026_02_26():
    return FileResponse(
        "img/standings/nba-eastern-conference-cumulative-standings-2026-02-26.png",
        media_type="image/png",
        headers=CACHE_HEADERS,
    )


@app.get("/nba-standings/eastern-conference/2026-02-18.png")
async def standings_east_2026_02_18():
    return FileResponse(
        "img/standings/nba-eastern-conference-cumulative-standings-2026-02-18.png",
        media_type="image/png",
        headers=CACHE_HEADERS,
    )


@app.get("/nba-standings/eastern-conference/2026-02-11.png")
async def standings_east_2026_02_11():
    return FileResponse(
        "img/standings/nba-eastern-conference-cumulative-standings-2026-02-11.png",
        media_type="image/png",
        headers=CACHE_HEADERS,
    )


@app.get("/nba-standings/eastern-conference/2026-02-04.png")
async def standings_east_2026_02_04():
    return FileResponse(
        "img/standings/nba-eastern-conference-cumulative-standings-2026-02-04.png",
        media_type="image/png",
        headers=CACHE_HEADERS,
    )


@app.get("/nba-standings/eastern-conference/2026-01-28.png")
async def standings_east_2026_01_28():
    return FileResponse(
        "img/standings/nba-eastern-conference-cumulative-standings-2026-01-28.png",
        media_type="image/png",
        headers=CACHE_HEADERS,
    )


@app.get("/nba-standings/eastern-conference/2026-01-21.png")
async def standings_east_2026_01_21():
    return FileResponse(
        "img/standings/nba-eastern-conference-cumulative-standings-2026-01-21.png",
        media_type="image/png",
        headers=CACHE_HEADERS,
    )


@app.get("/nba-standings/eastern-conference/2026-01-14.png")
async def standings_east_2026_01_14():
    return FileResponse(
        "img/standings/nba-eastern-conference-cumulative-standings-2026-01-14.png",
        media_type="image/png",
        headers=CACHE_HEADERS,
    )


@app.get("/nba-standings/eastern-conference/2026-01-07.png")
async def standings_east_2026_01_07():
    return FileResponse(
        "img/standings/nba-eastern-conference-cumulative-standings-2026-01-07.png",
        media_type="image/png",
        headers=CACHE_HEADERS,
    )


@app.get("/nba-standings/eastern-conference/2025-12-31.png")
async def standings_east_2025_12_31():
    return FileResponse(
        "img/standings/nba-eastern-conference-cumulative-standings-2025-12-31.png",
        media_type="image/png",
        headers=CACHE_HEADERS,
    )


@app.get("/nba-standings/eastern-conference/2025-12-24.png")
async def standings_east_2025_12_24():
    return FileResponse(
        "img/standings/nba-eastern-conference-cumulative-standings-2025-12-24.png",
        media_type="image/png",
        headers=CACHE_HEADERS,
    )


@app.get("/nba-standings/eastern-conference/2025-12-17.png")
async def standings_east_2025_12_17():
    return FileResponse(
        "img/standings/nba-eastern-conference-cumulative-standings-2025-12-17.png",
        media_type="image/png",
        headers=CACHE_HEADERS,
    )


# =============================================================================
# STANDINGS - Western Conference
# =============================================================================

@app.get("/nba-standings/western-conference/2026-12-29.png")
async def standings_west_2026_12_29():
    return FileResponse(
        "img/standings/nba-western-conference-cumulative-standings-2026-12-29.png",
        media_type="image/png",
        headers=CACHE_HEADERS,
    )


@app.get("/nba-standings/western-conference/2026-12-22.png")
async def standings_west_2026_12_22():
    return FileResponse(
        "img/standings/nba-western-conference-cumulative-standings-2026-12-22.png",
        media_type="image/png",
        headers=CACHE_HEADERS,
    )


@app.get("/nba-standings/western-conference/2026-12-15.png")
async def standings_west_2026_12_15():
    return FileResponse(
        "img/standings/nba-western-conference-cumulative-standings-2026-12-15.png",
        media_type="image/png",
        headers=CACHE_HEADERS,
    )


@app.get("/nba-standings/western-conference/2026-12-09.png")
async def standings_west_2026_12_09():
    return FileResponse(
        "img/standings/nba-western-conference-cumulative-standings-2026-12-09.png",
        media_type="image/png",
        headers=CACHE_HEADERS,
    )


@app.get("/nba-standings/western-conference/2026-12-02.png")
async def standings_west_2026_12_02():
    return FileResponse(
        "img/standings/nba-western-conference-cumulative-standings-2026-12-02.png",
        media_type="image/png",
        headers=CACHE_HEADERS,
    )


@app.get("/nba-standings/western-conference/2026-11-24.png")
async def standings_west_2026_11_24():
    return FileResponse(
        "img/standings/nba-western-conference-cumulative-standings-2026-11-24.png",
        media_type="image/png",
        headers=CACHE_HEADERS,
    )


@app.get("/nba-standings/western-conference/2026-11-17.png")
async def standings_west_2026_11_17():
    return FileResponse(
        "img/standings/nba-western-conference-cumulative-standings-2026-11-17.png",
        media_type="image/png",
        headers=CACHE_HEADERS,
    )


@app.get("/nba-standings/western-conference/2026-11-10.png")
async def standings_west_2026_11_10():
    return FileResponse(
        "img/standings/nba-western-conference-cumulative-standings-2026-11-10.png",
        media_type="image/png",
        headers=CACHE_HEADERS,
    )


@app.get("/nba-standings/western-conference/2026-11-03.png")
async def standings_west_2026_11_03():
    return FileResponse(
        "img/standings/nba-western-conference-cumulative-standings-2026-11-03.png",
        media_type="image/png",
        headers=CACHE_HEADERS,
    )


@app.get("/nba-standings/western-conference/2026-10-27.png")
async def standings_west_2026_10_27():
    return FileResponse(
        "img/standings/nba-western-conference-cumulative-standings-2026-10-27.png",
        media_type="image/png",
        headers=CACHE_HEADERS,
    )


@app.get("/nba-standings/western-conference/2026-10-21.png")
async def standings_west_2026_10_21():
    return FileResponse(
        "img/standings/nba-western-conference-cumulative-standings-2026-10-21.png",
        media_type="image/png",
        headers=CACHE_HEADERS,
    )


@app.get("/nba-standings/western-conference/2026-04-21.png")
async def standings_west_2026_04_21():
    return FileResponse(
        "img/standings/nba-western-conference-cumulative-standings-2026-04-21.png",
        media_type="image/png",
        headers=CACHE_HEADERS,
    )


@app.get("/nba-standings/western-conference/2026-04-19.png")
async def standings_west_2026_04_19():
    return FileResponse(
        "img/standings/nba-western-conference-cumulative-standings-2026-04-19.png",
        media_type="image/png",
        headers=CACHE_HEADERS,
    )


@app.get("/nba-standings/western-conference/2026-04-07.png")
async def standings_west_2026_04_07():
    return FileResponse(
        "img/standings/nba-western-conference-cumulative-standings-2026-04-07.png",
        media_type="image/png",
        headers=CACHE_HEADERS,
    )


@app.get("/nba-standings/western-conference/2026-03-31.png")
async def standings_west_2026_03_31():
    return FileResponse(
        "img/standings/nba-western-conference-cumulative-standings-2026-03-31.png",
        media_type="image/png",
        headers=CACHE_HEADERS,
    )


@app.get("/nba-standings/western-conference/2026-03-24.png")
async def standings_west_2026_03_24():
    return FileResponse(
        "img/standings/nba-western-conference-cumulative-standings-2026-03-24.png",
        media_type="image/png",
        headers=CACHE_HEADERS,
    )


@app.get("/nba-standings/western-conference/2026-03-17.png")
async def standings_west_2026_03_17():
    return FileResponse(
        "img/standings/nba-western-conference-cumulative-standings-2026-03-17.png",
        media_type="image/png",
        headers=CACHE_HEADERS,
    )


@app.get("/nba-standings/western-conference/2026-03-10.png")
async def standings_west_2026_03_10():
    return FileResponse(
        "img/standings/nba-western-conference-cumulative-standings-2026-03-10.png",
        media_type="image/png",
        headers=CACHE_HEADERS,
    )


@app.get("/nba-standings/western-conference/2026-03-03.png")
async def standings_west_2026_03_03():
    return FileResponse(
        "img/standings/nba-western-conference-cumulative-standings-2026-03-03.png",
        media_type="image/png",
        headers=CACHE_HEADERS,
    )


@app.get("/nba-standings/western-conference/2026-02-26.png")
async def standings_west_2026_02_26():
    return FileResponse(
        "img/standings/nba-western-conference-cumulative-standings-2026-02-26.png",
        media_type="image/png",
        headers=CACHE_HEADERS,
    )


@app.get("/nba-standings/western-conference/2026-02-18.png")
async def standings_west_2026_02_18():
    return FileResponse(
        "img/standings/nba-western-conference-cumulative-standings-2026-02-18.png",
        media_type="image/png",
        headers=CACHE_HEADERS,
    )


@app.get("/nba-standings/western-conference/2026-02-11.png")
async def standings_west_2026_02_11():
    return FileResponse(
        "img/standings/nba-western-conference-cumulative-standings-2026-02-11.png",
        media_type="image/png",
        headers=CACHE_HEADERS,
    )


@app.get("/nba-standings/western-conference/2026-02-04.png")
async def standings_west_2026_02_04():
    return FileResponse(
        "img/standings/nba-western-conference-cumulative-standings-2026-02-04.png",
        media_type="image/png",
        headers=CACHE_HEADERS,
    )


@app.get("/nba-standings/western-conference/2026-01-28.png")
async def standings_west_2026_01_28():
    return FileResponse(
        "img/standings/nba-western-conference-cumulative-standings-2026-01-28.png",
        media_type="image/png",
        headers=CACHE_HEADERS,
    )


@app.get("/nba-standings/western-conference/2026-01-21.png")
async def standings_west_2026_01_21():
    return FileResponse(
        "img/standings/nba-western-conference-cumulative-standings-2026-01-21.png",
        media_type="image/png",
        headers=CACHE_HEADERS,
    )


@app.get("/nba-standings/western-conference/2026-01-14.png")
async def standings_west_2026_01_14():
    return FileResponse(
        "img/standings/nba-western-conference-cumulative-standings-2026-01-14.png",
        media_type="image/png",
        headers=CACHE_HEADERS,
    )


@app.get("/nba-standings/western-conference/2026-01-07.png")
async def standings_west_2026_01_07():
    return FileResponse(
        "img/standings/nba-western-conference-cumulative-standings-2026-01-07.png",
        media_type="image/png",
        headers=CACHE_HEADERS,
    )


@app.get("/nba-standings/western-conference/2025-12-31.png")
async def standings_west_2025_12_31():
    return FileResponse(
        "img/standings/nba-western-conference-cumulative-standings-2025-12-31.png",
        media_type="image/png",
        headers=CACHE_HEADERS,
    )


@app.get("/nba-standings/western-conference/2025-12-24.png")
async def standings_west_2025_12_24():
    return FileResponse(
        "img/standings/nba-western-conference-cumulative-standings-2025-12-24.png",
        media_type="image/png",
        headers=CACHE_HEADERS,
    )


@app.get("/nba-standings/western-conference/2025-12-17.png")
async def standings_west_2025_12_17():
    return FileResponse(
        "img/standings/nba-western-conference-cumulative-standings-2025-12-17.png",
        media_type="image/png",
        headers=CACHE_HEADERS,
    )


# =============================================================================
# HEAD-TO-HEAD
# =============================================================================

@app.get("/nba-head-to-head/2026-12-29.png")
async def head_to_head_2026_12_29():
    return FileResponse(
        "img/head-to-head/nba-head-to-head-2026-12-29.png",
        media_type="image/png",
        headers=CACHE_HEADERS,
    )


@app.get("/nba-head-to-head/2026-12-22.png")
async def head_to_head_2026_12_22():
    return FileResponse(
        "img/head-to-head/nba-head-to-head-2026-12-22.png",
        media_type="image/png",
        headers=CACHE_HEADERS,
    )


@app.get("/nba-head-to-head/2026-12-15.png")
async def head_to_head_2026_12_15():
    return FileResponse(
        "img/head-to-head/nba-head-to-head-2026-12-15.png",
        media_type="image/png",
        headers=CACHE_HEADERS,
    )


@app.get("/nba-head-to-head/2026-12-09.png")
async def head_to_head_2026_12_09():
    return FileResponse(
        "img/head-to-head/nba-head-to-head-2026-12-09.png",
        media_type="image/png",
        headers=CACHE_HEADERS,
    )


@app.get("/nba-head-to-head/2026-12-02.png")
async def head_to_head_2026_12_02():
    return FileResponse(
        "img/head-to-head/nba-head-to-head-2026-12-02.png",
        media_type="image/png",
        headers=CACHE_HEADERS,
    )


@app.get("/nba-head-to-head/2026-11-24.png")
async def head_to_head_2026_11_24():
    return FileResponse(
        "img/head-to-head/nba-head-to-head-2026-11-24.png",
        media_type="image/png",
        headers=CACHE_HEADERS,
    )


@app.get("/nba-head-to-head/2026-11-17.png")
async def head_to_head_2026_11_17():
    return FileResponse(
        "img/head-to-head/nba-head-to-head-2026-11-17.png",
        media_type="image/png",
        headers=CACHE_HEADERS,
    )


@app.get("/nba-head-to-head/2026-11-10.png")
async def head_to_head_2026_11_10():
    return FileResponse(
        "img/head-to-head/nba-head-to-head-2026-11-10.png",
        media_type="image/png",
        headers=CACHE_HEADERS,
    )


@app.get("/nba-head-to-head/2026-11-03.png")
async def head_to_head_2026_11_03():
    return FileResponse(
        "img/head-to-head/nba-head-to-head-2026-11-03.png",
        media_type="image/png",
        headers=CACHE_HEADERS,
    )


@app.get("/nba-head-to-head/2026-10-27.png")
async def head_to_head_2026_10_27():
    return FileResponse(
        "img/head-to-head/nba-head-to-head-2026-10-27.png",
        media_type="image/png",
        headers=CACHE_HEADERS,
    )


@app.get("/nba-head-to-head/2026-10-21.png")
async def head_to_head_2026_10_21():
    return FileResponse(
        "img/head-to-head/nba-head-to-head-2026-10-21.png",
        media_type="image/png",
        headers=CACHE_HEADERS,
    )


@app.get("/nba-head-to-head/2026-04-21.png")
async def head_to_head_2026_04_21():
    return FileResponse(
        "img/head-to-head/nba-head-to-head-2026-04-21.png",
        media_type="image/png",
        headers=CACHE_HEADERS,
    )


@app.get("/nba-head-to-head/2026-04-19.png")
async def head_to_head_2026_04_19():
    return FileResponse(
        "img/head-to-head/nba-head-to-head-2026-04-19.png",
        media_type="image/png",
        headers=CACHE_HEADERS,
    )


@app.get("/nba-head-to-head/2026-04-07.png")
async def head_to_head_2026_04_07():
    return FileResponse(
        "img/head-to-head/nba-head-to-head-2026-04-07.png",
        media_type="image/png",
        headers=CACHE_HEADERS,
    )


@app.get("/nba-head-to-head/2026-03-31.png")
async def head_to_head_2026_03_31():
    return FileResponse(
        "img/head-to-head/nba-head-to-head-2026-03-31.png",
        media_type="image/png",
        headers=CACHE_HEADERS,
    )


@app.get("/nba-head-to-head/2026-03-24.png")
async def head_to_head_2026_03_24():
    return FileResponse(
        "img/head-to-head/nba-head-to-head-2026-03-24.png",
        media_type="image/png",
        headers=CACHE_HEADERS,
    )


@app.get("/nba-head-to-head/2026-03-17.png")
async def head_to_head_2026_03_17():
    return FileResponse(
        "img/head-to-head/nba-head-to-head-2026-03-17.png",
        media_type="image/png",
        headers=CACHE_HEADERS,
    )


@app.get("/nba-head-to-head/2026-03-10.png")
async def head_to_head_2026_03_10():
    return FileResponse(
        "img/head-to-head/nba-head-to-head-2026-03-10.png",
        media_type="image/png",
        headers=CACHE_HEADERS,
    )


@app.get("/nba-head-to-head/2026-03-03.png")
async def head_to_head_2026_03_03():
    return FileResponse(
        "img/head-to-head/nba-head-to-head-2026-03-03.png",
        media_type="image/png",
        headers=CACHE_HEADERS,
    )


@app.get("/nba-head-to-head/2026-02-26.png")
async def head_to_head_2026_02_26():
    return FileResponse(
        "img/head-to-head/nba-head-to-head-2026-02-26.png",
        media_type="image/png",
        headers=CACHE_HEADERS,
    )


@app.get("/nba-head-to-head/2026-02-18.png")
async def head_to_head_2026_02_18():
    return FileResponse(
        "img/head-to-head/nba-head-to-head-2026-02-18.png",
        media_type="image/png",
        headers=CACHE_HEADERS,
    )


@app.get("/nba-head-to-head/2026-02-11.png")
async def head_to_head_2026_02_11():
    return FileResponse(
        "img/head-to-head/nba-head-to-head-2026-02-11.png",
        media_type="image/png",
        headers=CACHE_HEADERS,
    )


@app.get("/nba-head-to-head/2026-02-04.png")
async def head_to_head_2026_02_04():
    return FileResponse(
        "img/head-to-head/nba-head-to-head-2026-02-04.png",
        media_type="image/png",
        headers=CACHE_HEADERS,
    )


@app.get("/nba-head-to-head/2026-01-28.png")
async def head_to_head_2026_01_28():
    return FileResponse(
        "img/head-to-head/nba-head-to-head-2026-01-28.png",
        media_type="image/png",
        headers=CACHE_HEADERS,
    )


@app.get("/nba-head-to-head/2026-01-21.png")
async def head_to_head_2026_01_21():
    return FileResponse(
        "img/head-to-head/nba-head-to-head-2026-01-21.png",
        media_type="image/png",
        headers=CACHE_HEADERS,
    )


@app.get("/nba-head-to-head/2026-01-14.png")
async def head_to_head_2026_01_14():
    return FileResponse(
        "img/head-to-head/nba-head-to-head-2026-01-14.png",
        media_type="image/png",
        headers=CACHE_HEADERS,
    )


@app.get("/nba-head-to-head/2026-01-07.png")
async def head_to_head_2026_01_07():
    return FileResponse(
        "img/head-to-head/nba-head-to-head-2026-01-07.png",
        media_type="image/png",
        headers=CACHE_HEADERS,
    )


@app.get("/nba-head-to-head/2025-12-31.png")
async def head_to_head_2025_12_31():
    return FileResponse(
        "img/head-to-head/nba-head-to-head-2025-12-31.png",
        media_type="image/png",
        headers=CACHE_HEADERS,
    )


@app.get("/nba-head-to-head/2025-12-24.png")
async def head_to_head_2025_12_24():
    return FileResponse(
        "img/head-to-head/nba-head-to-head-2025-12-24.png",
        media_type="image/png",
        headers=CACHE_HEADERS,
    )


# =============================================================================
# EAST VS WEST
# =============================================================================

@app.get("/nba-east-vs-west/2026-12-29.png")
async def east_vs_west_2026_12_29():
    return FileResponse(
        "img/east-vs-west/nba-east-vs-west-2026-12-29.png",
        media_type="image/png",
        headers=CACHE_HEADERS,
    )


@app.get("/nba-east-vs-west/2026-12-22.png")
async def east_vs_west_2026_12_22():
    return FileResponse(
        "img/east-vs-west/nba-east-vs-west-2026-12-22.png",
        media_type="image/png",
        headers=CACHE_HEADERS,
    )


@app.get("/nba-east-vs-west/2026-12-15.png")
async def east_vs_west_2026_12_15():
    return FileResponse(
        "img/east-vs-west/nba-east-vs-west-2026-12-15.png",
        media_type="image/png",
        headers=CACHE_HEADERS,
    )


@app.get("/nba-east-vs-west/2026-12-09.png")
async def east_vs_west_2026_12_09():
    return FileResponse(
        "img/east-vs-west/nba-east-vs-west-2026-12-09.png",
        media_type="image/png",
        headers=CACHE_HEADERS,
    )


@app.get("/nba-east-vs-west/2026-12-02.png")
async def east_vs_west_2026_12_02():
    return FileResponse(
        "img/east-vs-west/nba-east-vs-west-2026-12-02.png",
        media_type="image/png",
        headers=CACHE_HEADERS,
    )


@app.get("/nba-east-vs-west/2026-11-24.png")
async def east_vs_west_2026_11_24():
    return FileResponse(
        "img/east-vs-west/nba-east-vs-west-2026-11-24.png",
        media_type="image/png",
        headers=CACHE_HEADERS,
    )


@app.get("/nba-east-vs-west/2026-11-17.png")
async def east_vs_west_2026_11_17():
    return FileResponse(
        "img/east-vs-west/nba-east-vs-west-2026-11-17.png",
        media_type="image/png",
        headers=CACHE_HEADERS,
    )


@app.get("/nba-east-vs-west/2026-11-10.png")
async def east_vs_west_2026_11_10():
    return FileResponse(
        "img/east-vs-west/nba-east-vs-west-2026-11-10.png",
        media_type="image/png",
        headers=CACHE_HEADERS,
    )


@app.get("/nba-east-vs-west/2026-11-03.png")
async def east_vs_west_2026_11_03():
    return FileResponse(
        "img/east-vs-west/nba-east-vs-west-2026-11-03.png",
        media_type="image/png",
        headers=CACHE_HEADERS,
    )


@app.get("/nba-east-vs-west/2026-10-27.png")
async def east_vs_west_2026_10_27():
    return FileResponse(
        "img/east-vs-west/nba-east-vs-west-2026-10-27.png",
        media_type="image/png",
        headers=CACHE_HEADERS,
    )


@app.get("/nba-east-vs-west/2026-10-21.png")
async def east_vs_west_2026_10_21():
    return FileResponse(
        "img/east-vs-west/nba-east-vs-west-2026-10-21.png",
        media_type="image/png",
        headers=CACHE_HEADERS,
    )


@app.get("/nba-east-vs-west/2026-04-21.png")
async def east_vs_west_2026_04_21():
    return FileResponse(
        "img/east-vs-west/nba-east-vs-west-2026-04-21.png",
        media_type="image/png",
        headers=CACHE_HEADERS,
    )


@app.get("/nba-east-vs-west/2026-04-19.png")
async def east_vs_west_2026_04_19():
    return FileResponse(
        "img/east-vs-west/nba-east-vs-west-2026-04-19.png",
        media_type="image/png",
        headers=CACHE_HEADERS,
    )


@app.get("/nba-east-vs-west/2026-04-07.png")
async def east_vs_west_2026_04_07():
    return FileResponse(
        "img/east-vs-west/nba-east-vs-west-2026-04-07.png",
        media_type="image/png",
        headers=CACHE_HEADERS,
    )


@app.get("/nba-east-vs-west/2026-03-31.png")
async def east_vs_west_2026_03_31():
    return FileResponse(
        "img/east-vs-west/nba-east-vs-west-2026-03-31.png",
        media_type="image/png",
        headers=CACHE_HEADERS,
    )


@app.get("/nba-east-vs-west/2026-03-24.png")
async def east_vs_west_2026_03_24():
    return FileResponse(
        "img/east-vs-west/nba-east-vs-west-2026-03-24.png",
        media_type="image/png",
        headers=CACHE_HEADERS,
    )


@app.get("/nba-east-vs-west/2026-03-17.png")
async def east_vs_west_2026_03_17():
    return FileResponse(
        "img/east-vs-west/nba-east-vs-west-2026-03-17.png",
        media_type="image/png",
        headers=CACHE_HEADERS,
    )


@app.get("/nba-east-vs-west/2026-03-10.png")
async def east_vs_west_2026_03_10():
    return FileResponse(
        "img/east-vs-west/nba-east-vs-west-2026-03-10.png",
        media_type="image/png",
        headers=CACHE_HEADERS,
    )


@app.get("/nba-east-vs-west/2026-03-03.png")
async def east_vs_west_2026_03_03():
    return FileResponse(
        "img/east-vs-west/nba-east-vs-west-2026-03-03.png",
        media_type="image/png",
        headers=CACHE_HEADERS,
    )


@app.get("/nba-east-vs-west/2026-02-26.png")
async def east_vs_west_2026_02_26():
    return FileResponse(
        "img/east-vs-west/nba-east-vs-west-2026-02-26.png",
        media_type="image/png",
        headers=CACHE_HEADERS,
    )


@app.get("/nba-east-vs-west/2026-02-18.png")
async def east_vs_west_2026_02_18():
    return FileResponse(
        "img/east-vs-west/nba-east-vs-west-2026-02-18.png",
        media_type="image/png",
        headers=CACHE_HEADERS,
    )


@app.get("/nba-east-vs-west/2026-02-11.png")
async def east_vs_west_2026_02_11():
    return FileResponse(
        "img/east-vs-west/nba-east-vs-west-2026-02-11.png",
        media_type="image/png",
        headers=CACHE_HEADERS,
    )


@app.get("/nba-east-vs-west/2026-02-04.png")
async def east_vs_west_2026_02_04():
    return FileResponse(
        "img/east-vs-west/nba-east-vs-west-2026-02-04.png",
        media_type="image/png",
        headers=CACHE_HEADERS,
    )


@app.get("/nba-east-vs-west/2026-01-28.png")
async def east_vs_west_2026_01_28():
    return FileResponse(
        "img/east-vs-west/nba-east-vs-west-2026-01-28.png",
        media_type="image/png",
        headers=CACHE_HEADERS,
    )


@app.get("/nba-east-vs-west/2026-01-21.png")
async def east_vs_west_2026_01_21():
    return FileResponse(
        "img/east-vs-west/nba-east-vs-west-2026-01-21.png",
        media_type="image/png",
        headers=CACHE_HEADERS,
    )


@app.get("/nba-east-vs-west/2026-01-14.png")
async def east_vs_west_2026_01_14():
    return FileResponse(
        "img/east-vs-west/nba-east-vs-west-2026-01-14.png",
        media_type="image/png",
        headers=CACHE_HEADERS,
    )


@app.get("/nba-east-vs-west/2026-01-07.png")
async def east_vs_west_2026_01_07():
    return FileResponse(
        "img/east-vs-west/nba-east-vs-west-2026-01-07.png",
        media_type="image/png",
        headers=CACHE_HEADERS,
    )


@app.get("/nba-east-vs-west/2025-12-31.png")
async def east_vs_west_2025_12_31():
    return FileResponse(
        "img/east-vs-west/nba-east-vs-west-2025-12-31.png",
        media_type="image/png",
        headers=CACHE_HEADERS,
    )


@app.get("/nba-east-vs-west/2025-12-24.png")
async def east_vs_west_2025_12_24():
    return FileResponse(
        "img/east-vs-west/nba-east-vs-west-2025-12-24.png",
        media_type="image/png",
        headers=CACHE_HEADERS,
    )


# =============================================================================
# POWER RANKINGS
# =============================================================================


# =============================================================================
# LATEST (stable URLs for SEO - serve image directly, no redirect)
# =============================================================================

@app.get("/nba-power-rankings/2026-12-29.png")
async def power_rankings_2026_12_29():
    return FileResponse(
        "img/power-rankings/nba-power-rankings-2026-12-29.png",
        media_type="image/png",
        headers=CACHE_HEADERS,
    )


@app.get("/nba-power-rankings/2026-12-22.png")
async def power_rankings_2026_12_22():
    return FileResponse(
        "img/power-rankings/nba-power-rankings-2026-12-22.png",
        media_type="image/png",
        headers=CACHE_HEADERS,
    )


@app.get("/nba-power-rankings/2026-12-15.png")
async def power_rankings_2026_12_15():
    return FileResponse(
        "img/power-rankings/nba-power-rankings-2026-12-15.png",
        media_type="image/png",
        headers=CACHE_HEADERS,
    )


@app.get("/nba-power-rankings/2026-12-09.png")
async def power_rankings_2026_12_09():
    return FileResponse(
        "img/power-rankings/nba-power-rankings-2026-12-09.png",
        media_type="image/png",
        headers=CACHE_HEADERS,
    )


@app.get("/nba-power-rankings/2026-12-02.png")
async def power_rankings_2026_12_02():
    return FileResponse(
        "img/power-rankings/nba-power-rankings-2026-12-02.png",
        media_type="image/png",
        headers=CACHE_HEADERS,
    )


@app.get("/nba-power-rankings/2026-11-24.png")
async def power_rankings_2026_11_24():
    return FileResponse(
        "img/power-rankings/nba-power-rankings-2026-11-24.png",
        media_type="image/png",
        headers=CACHE_HEADERS,
    )


@app.get("/nba-power-rankings/2026-11-17.png")
async def power_rankings_2026_11_17():
    return FileResponse(
        "img/power-rankings/nba-power-rankings-2026-11-17.png",
        media_type="image/png",
        headers=CACHE_HEADERS,
    )


@app.get("/nba-power-rankings/2026-11-10.png")
async def power_rankings_2026_11_10():
    return FileResponse(
        "img/power-rankings/nba-power-rankings-2026-11-10.png",
        media_type="image/png",
        headers=CACHE_HEADERS,
    )


@app.get("/nba-power-rankings/2026-11-03.png")
async def power_rankings_2026_11_03():
    return FileResponse(
        "img/power-rankings/nba-power-rankings-2026-11-03.png",
        media_type="image/png",
        headers=CACHE_HEADERS,
    )


@app.get("/nba-power-rankings/2026-10-27.png")
async def power_rankings_2026_10_27():
    return FileResponse(
        "img/power-rankings/nba-power-rankings-2026-10-27.png",
        media_type="image/png",
        headers=CACHE_HEADERS,
    )


@app.get("/nba-standings/eastern-conference/latest.png")
async def standings_east_latest():
    return FileResponse(
        "img/standings/nba-eastern-conference-cumulative-standings-2026-12-29.png",
        media_type="image/png",
    )


@app.get("/nba-standings/western-conference/latest.png")
async def standings_west_latest():
    return FileResponse(
        "img/standings/nba-western-conference-cumulative-standings-2026-12-29.png",
        media_type="image/png",
    )


@app.get("/nba-head-to-head/latest.png")
async def head_to_head_latest():
    return FileResponse(
        "img/head-to-head/nba-head-to-head-2026-12-29.png",
        media_type="image/png",
    )


@app.get("/nba-east-vs-west/latest.png")
async def east_vs_west_latest():
    return FileResponse(
        "img/east-vs-west/nba-east-vs-west-2026-12-29.png",
        media_type="image/png",
    )


@app.get("/nba-power-rankings/latest.png")
async def power_rankings_latest():
    return FileResponse(
        "img/power-rankings/nba-power-rankings-2026-12-29.png",
        media_type="image/png",
    )


# =============================================================================
# PLAYOFF BRACKET (prototype, not in production sitemap)
# =============================================================================

@app.get("/nba-playoff-bracket/latest.png")
async def playoff_bracket_latest():
    return FileResponse(
        "img/playoff-bracket/latest.png",
        media_type="image/png",
    )


@app.get("/nba-playoff-bracket/", response_class=HTMLResponse)
async def playoff_bracket_page():
    with open("src/web/nba-playoff-bracket.html", "r") as f:
        return f.read()


# =============================================================================
# PAGE ROUTES
# =============================================================================

@app.get("/", response_class=HTMLResponse)
async def root():
    with open("src/web/index.html", "r") as f:
        return f.read()


@app.get("/nba-standings/", response_class=HTMLResponse)
async def nba_standings():
    with open("src/web/nba-standings.html", "r") as f:
        return f.read()


@app.get("/nba-head-to-head/", response_class=HTMLResponse)
async def nba_head_to_head():
    with open("src/web/nba-head-to-head.html", "r") as f:
        return f.read()


@app.get("/nba-east-vs-west/", response_class=HTMLResponse)
async def nba_east_vs_west():
    with open("src/web/nba-east-vs-west.html", "r") as f:
        return f.read()


@app.get("/nba-power-rankings/", response_class=HTMLResponse)
async def nba_power_rankings():
    with open("src/web/nba-power-rankings.html", "r") as f:
        return f.read()


@app.get("/nba-teams/", response_class=HTMLResponse)
async def nba_teams():
    with open("src/web/nba-teams.html", "r") as f:
        return f.read()


@app.get("/nba-teams/{team_slug}/", response_class=HTMLResponse)
async def nba_team(team_slug: str):
    # Only the 30 generated pages; the slug never touches the filesystem path unchecked.
    if team_slug not in TEAM_SLUGS:
        return HTMLResponse("Not found", status_code=404)
    with open(f"src/web/teams/{team_slug}.html", "r") as f:
        return f.read()


@app.get("/nba-standings/2025-26/", response_class=HTMLResponse)
async def nba_standings_2025_26():
    with open("src/web/nba-standings-2025-26.html", "r") as f:
        return f.read()


@app.get("/nba-head-to-head/2025-26/", response_class=HTMLResponse)
async def nba_head_to_head_2025_26():
    with open("src/web/nba-head-to-head-2025-26.html", "r") as f:
        return f.read()


@app.get("/nba-east-vs-west/2025-26/", response_class=HTMLResponse)
async def nba_east_vs_west_2025_26():
    with open("src/web/nba-east-vs-west-2025-26.html", "r") as f:
        return f.read()


@app.get("/image-license/", response_class=HTMLResponse)
async def image_license():
    with open("src/web/image-license.html", "r") as f:
        return f.read()


@app.get("/sitemap.xml")
async def sitemap():
    return FileResponse("src/web/sitemap.xml", media_type="application/xml")


@app.get("/robots.txt")
async def robots():
    return FileResponse("src/web/robots.txt", media_type="text/plain")


@app.get("/hello-world")
async def hello_world():
    return "hi"
