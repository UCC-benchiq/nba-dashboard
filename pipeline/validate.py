"""Stage 2: check the raw data before anything is computed from it.

Rules are listed in specs/001-game-moment-scoreboard/data-model.md ("Validation rules").
Score decreases are allowed: real data contains score corrections (research R4).
"""

from __future__ import annotations

import re

import pandas as pd

from pipeline.ingest import RawData

REQUIRED_GAME_COLUMNS = ["GAME_ID", "GAME_DATE", "TEAM_ID", "TEAM_ABBREVIATION", "MATCHUP", "PTS"]
REQUIRED_PLAY_COLUMNS = [
    "gameId",
    "actionNumber",
    "clock",
    "period",
    "scoreHome",
    "scoreAway",
    "actionType",
    "subType",
]
CLOCK_PATTERN = re.compile(r"^PT(\d+)M(\d+(?:\.\d+)?)S$")
NON_NEGATIVE_INT = re.compile(r"^\d+$")
HOME_MARKER = " vs. "
AWAY_MARKER = " @ "


class ValidationError(Exception):
    """Raw data cannot be turned into a correct scoreboard."""


def _missing_columns(frame: pd.DataFrame, required: list[str]) -> list[str]:
    return [column for column in required if column not in frame.columns]


def _final_score(plays: pd.DataFrame, column: str) -> int | None:
    scored = plays[plays[column] != ""]
    if scored.empty:
        return None
    last = scored.loc[scored["actionNumber"].astype(int).idxmax()]
    return int(last[column])


def _validate_plays(game_id: str, plays: pd.DataFrame, home_points: int, away_points: int) -> None:
    where = f"game {game_id}"
    missing = _missing_columns(plays, REQUIRED_PLAY_COLUMNS)
    if missing:
        raise ValidationError(f"{where}: play-by-play is missing columns {missing}")
    if plays.empty:
        raise ValidationError(f"{where}: play-by-play file is empty")

    for value in plays["actionNumber"]:
        if not NON_NEGATIVE_INT.match(value):
            raise ValidationError(f"{where}: invalid actionNumber {value!r}")
    for value in plays["clock"]:
        if not CLOCK_PATTERN.match(value):
            raise ValidationError(f"{where}: clock {value!r} is not in PT<m>M<s>S format")
    for value in plays["period"]:
        if not NON_NEGATIVE_INT.match(value) or int(value) < 1:
            raise ValidationError(f"{where}: period {value!r} must be an integer of at least 1")
    for column in ("scoreHome", "scoreAway"):
        for value in plays[column]:
            if value != "" and not NON_NEGATIVE_INT.match(value):
                raise ValidationError(f"{where}: {column} score {value!r} must be a non-negative integer")

    final_home = _final_score(plays, "scoreHome")
    final_away = _final_score(plays, "scoreAway")
    if (final_home, final_away) != (home_points, away_points):
        raise ValidationError(
            f"{where}: final score in play-by-play ({final_home}-{final_away}, home-away) "
            f"does not match games.csv PTS ({home_points}-{away_points})"
        )


def validate(raw: RawData) -> None:
    games = raw.games
    missing = _missing_columns(games, REQUIRED_GAME_COLUMNS)
    if missing:
        raise ValidationError(f"games.csv is missing columns {missing}")

    game_ids = list(dict.fromkeys(games["GAME_ID"]))

    for game_id in raw.plays:
        if game_id not in game_ids:
            raise ValidationError(f"play-by-play file for game {game_id} but that game is not in games.csv")

    for game_id in game_ids:
        rows = games[games["GAME_ID"] == game_id]
        home = rows[rows["MATCHUP"].str.contains(HOME_MARKER, regex=False)]
        away = rows[rows["MATCHUP"].str.contains(AWAY_MARKER, regex=False)]
        if len(rows) != 2 or len(home) != 1 or len(away) != 1:
            raise ValidationError(f"game {game_id}: games.csv must have exactly one home and one away row")
        for value in rows["PTS"]:
            if not NON_NEGATIVE_INT.match(value):
                raise ValidationError(f"game {game_id}: PTS {value!r} must be a non-negative integer")

        if game_id not in raw.plays:
            raise ValidationError(f"game {game_id}: no play-by-play file found")

        _validate_plays(
            game_id,
            raw.plays[game_id],
            home_points=int(home["PTS"].iloc[0]),
            away_points=int(away["PTS"].iloc[0]),
        )
