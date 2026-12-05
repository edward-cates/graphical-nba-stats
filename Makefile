.PHONY: lint up scrape scrape-all standings-east standings-west head-to-head east-vs-west playoff-bracket power-rankings

PYTHON := $(shell conda run -n nba which python)

lint:
	uvx ty check --python $(PYTHON) src/

up:
	@python -m uvicorn src.main:app --host 0.0.0.0 --port 5555 --reload &
	@echo "Waiting for server to start..."
	@until curl -s http://localhost:5555 > /dev/null 2>&1; do sleep 0.2; done
	@echo "Server is up! Opening browser..."
	@open -a "Google Chrome" http://localhost:5555

scrape:
ifndef TEAM
	$(error Usage: make scrape TEAM=<abbrev>  (e.g., make scrape TEAM=bos))
endif
	@python -c "from src.scrape.team_wins_losses import get_team_wins_losses_cached; get_team_wins_losses_cached('$(TEAM)')"
	@echo "\033[32m✓ success\033[0m"

scrape-all:
	@python -m src.scrape.teams

standings-east:
	@python -m src.scripts.standings_plot east

standings-west:
	@python -m src.scripts.standings_plot west

head-to-head:
	@python -m src.scripts.head_to_head_plot

east-vs-west:
	@python -m src.scripts.conference_battle_plot

playoff-bracket:
	@python -m src.scripts.playoff_bracket_plot
	@mkdir -p img/playoff-bracket
	@cp .bracket/playoff_bracket.png img/playoff-bracket/latest.png
	@echo "\033[32m✓ wrote img/playoff-bracket/latest.png\033[0m"


power-rankings:
	@python -m src.scripts.power_rankings_plot
