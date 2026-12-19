"""Stage 3: turn validated raw rows into typed Game, Team and Event records.

Field rules: specs/001-game-moment-scoreboard/data-model.md, section 2.
"""

from __future__ import annotations

import math
import re
from dataclasses import dataclass

import pandas as pd

from pipeline.ingest import RawData

CLOCK_PATTERN = re.compile(r"^PT(\d+)M(\d+(?:\.\d+)?)S$")
HOME_MARKER = " vs. "


@dataclass(frozen=True)
class Team:
    team_id: int
    abbreviation: str


@dataclass(frozen=True)
class Game:
    game_id: str
    date: str  # YYYY-MM-DD
    home: Team
    away: Team
    final_home_score: int
    final_away_score: int


@dataclass(frozen=True)
class Event:
    action_number: int
    period: int
    seconds_remaining: int
    home_score: int | None
    away_score: int | None
    kind: str  # "period_start", "period_end" or "other"


def parse_clock(clock: str) -> int:
    """Seconds remaining from an ISO-8601 clock such as PT08M42.00S, rounding up (research R5)."""
    match = CLOCK_PATTERN.match(clock)
    if not match:
        raise ValueError(f"unparseable clock {clock!r}")
    minutes = int(match[1])
    seconds = float(match[2])
    return minutes * 60 + math.ceil(seconds)


def _score(value: str) -> int | None:
    return int(value) if value != "" else None


def _kind(action_type: str, sub_type: str) -> str:
    if action_type == "period" and sub_type == "start":
        return "period_start"
    if action_type == "period" and sub_type == "end":
        return "period_end"
    return "other"


def _team(row: pd.Series) -> Team:
    return Team(team_id=int(row["TEAM_ID"]), abbreviation=row["TEAM_ABBREVIATION"])


def _game(game_id: str, rows: pd.DataFrame) -> Game:
    is_home = rows["MATCHUP"].str.contains(HOME_MARKER, regex=False)
    home = rows[is_home].iloc[0]
    away = rows[~is_home].iloc[0]
    return Game(
        game_id=game_id,
        date=home["GAME_DATE"],
        home=_team(home),
        away=_team(away),
        final_home_score=int(home["PTS"]),
        final_away_score=int(away["PTS"]),
    )


def _events(plays: pd.DataFrame) -> list[Event]:
    events = [
        Event(
            action_number=int(row.actionNumber),
            period=int(row.period),
            seconds_remaining=parse_clock(row.clock),
            home_score=_score(row.scoreHome),
            away_score=_score(row.scoreAway),
            kind=_kind(row.actionType, row.subType),
        )
        for row in plays.itertuples(index=False)
    ]
    return sorted(events, key=lambda e: (e.period, -e.seconds_remaining, e.action_number))


def standardise(raw: RawData) -> list[tuple[Game, list[Event]]]:
    """One (Game, ordered events) pair per game, in games.csv order."""
    result = []
    for game_id in dict.fromkeys(raw.games["GAME_ID"]):
        rows = raw.games[raw.games["GAME_ID"] == game_id]
        result.append((_game(game_id, rows), _events(raw.plays[game_id])))
    return result
