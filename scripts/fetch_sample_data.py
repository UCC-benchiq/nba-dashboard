"""Fetch raw sample data for the BenchIQ proof of concept.

Saves unchanged nba_api responses for 5 games into data/raw/:
  - games.csv                    LeagueGameFinder rows (2 per game, one per team)
  - playbyplay_<GAME_ID>.csv     PlayByPlayV3 actions, one file per game

Selection (deterministic): the 4 earliest games of the season, plus the earliest game that went
to overtime. If that overtime game is already among the 4, the 5th earliest game is added.

Runs locally only (needs internet access). It is not part of the pipeline: the pipeline must
never import this module. Usage:

    python scripts/fetch_sample_data.py
"""

from __future__ import annotations

import time
from pathlib import Path

import pandas as pd
from nba_api.stats.endpoints import leaguegamefinder, playbyplayv3

SEASON = "2024-25"
SEASON_TYPE = "Regular Season"
LEAGUE_ID = "00"  # NBA
REGULATION_GAMES = 4
# Team minutes in LeagueGameFinder: 240 for regulation (5 players x 48), 265 after one overtime.
OVERTIME_MIN_THRESHOLD = 265

RAW_DIR = Path(__file__).resolve().parent.parent / "data" / "raw"
REQUEST_PAUSE_SECONDS = 1.0
MAX_ATTEMPTS = 3


def with_retries(fetch):
    """Call fetch() up to MAX_ATTEMPTS times, pausing between attempts."""
    for attempt in range(1, MAX_ATTEMPTS + 1):
        try:
            result = fetch()
            time.sleep(REQUEST_PAUSE_SECONDS)
            return result
        except Exception as error:  # nba_api raises plain requests/JSON errors
            if attempt == MAX_ATTEMPTS:
                raise
            wait = REQUEST_PAUSE_SECONDS * attempt * 2
            print(f"  attempt {attempt} failed ({error}); retrying in {wait:.0f}s")
            time.sleep(wait)


def fetch_season_games() -> pd.DataFrame:
    print(f"Fetching {SEASON} {SEASON_TYPE} games...")
    finder = with_retries(
        lambda: leaguegamefinder.LeagueGameFinder(
            player_or_team_abbreviation="T",
            season_nullable=SEASON,
            season_type_nullable=SEASON_TYPE,
            league_id_nullable=LEAGUE_ID,
        )
    )
    games = finder.league_game_finder_results.get_data_frame()
    games["GAME_ID"] = games["GAME_ID"].astype(str)
    return games


def choose_game_ids(games: pd.DataFrame) -> list[str]:
    # Only games with both team rows present.
    complete = games.groupby("GAME_ID").filter(lambda rows: len(rows) == 2)
    per_game = (
        complete.groupby("GAME_ID")
        .agg(GAME_DATE=("GAME_DATE", "first"), MIN=("MIN", "max"))
        .reset_index()
        .sort_values(["GAME_DATE", "GAME_ID"])
    )
    ordered = per_game["GAME_ID"].tolist()
    overtime = per_game[per_game["MIN"] >= OVERTIME_MIN_THRESHOLD]["GAME_ID"].tolist()
    if not overtime:
        raise RuntimeError("No overtime game found in the season data.")

    chosen = ordered[:REGULATION_GAMES]
    first_overtime = overtime[0]
    if first_overtime in chosen:
        chosen.append(ordered[REGULATION_GAMES])
    else:
        chosen.append(first_overtime)
    return chosen


def fetch_play_by_play(game_id: str) -> pd.DataFrame:
    endpoint = with_retries(lambda: playbyplayv3.PlayByPlayV3(game_id=game_id))
    return endpoint.play_by_play.get_data_frame()


def main() -> None:
    RAW_DIR.mkdir(parents=True, exist_ok=True)
    games = fetch_season_games()
    game_ids = choose_game_ids(games)

    selected = games[games["GAME_ID"].isin(game_ids)].sort_values(["GAME_DATE", "GAME_ID"])
    selected.to_csv(RAW_DIR / "games.csv", index=False)
    print(f"Saved {len(selected)} team rows for {len(game_ids)} games to {RAW_DIR / 'games.csv'}")

    for game_id in game_ids:
        matchup = selected[selected["GAME_ID"] == game_id]["MATCHUP"].iloc[0]
        print(f"Fetching play-by-play for {game_id} ({matchup})...")
        actions = fetch_play_by_play(game_id)
        path = RAW_DIR / f"playbyplay_{game_id}.csv"
        actions.to_csv(path, index=False)
        print(f"  saved {len(actions)} actions to {path.name}")


if __name__ == "__main__":
    main()
