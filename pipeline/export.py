"""Stage 5: write the JSON files described in docs/data-contract.md."""

from __future__ import annotations

import json
from pathlib import Path

from pipeline.game_state import Snapshot
from pipeline.standardise import Game, Team

SCHEMA_VERSION = "1.0.0"
INDEX_FILE = "games.json"
GAMES_DIR = "games"


def format_clock(seconds_remaining: int) -> str:
    minutes, seconds = divmod(seconds_remaining, 60)
    return f"{minutes:02d}:{seconds:02d}"


def _team(team: Team) -> dict:
    return {"team_id": team.team_id, "abbreviation": team.abbreviation}


def _game_entry(game: Game) -> dict:
    return {"game_id": game.game_id, "date": game.date, "home": _team(game.home), "away": _team(game.away)}


def _snapshot(snapshot: Snapshot) -> dict:
    return {
        "period": snapshot.period,
        "clock": format_clock(snapshot.seconds_remaining),
        "seconds_elapsed": snapshot.seconds_elapsed,
        "home_score": snapshot.home_score,
        "away_score": snapshot.away_score,
    }


def _write_json(path: Path, document: dict) -> None:
    path.write_text(json.dumps(document, indent=2) + "\n", encoding="utf-8")


def export(games: list[tuple[Game, list[Snapshot]]], out_dir: Path) -> None:
    out_dir = Path(out_dir)
    games_dir = out_dir / GAMES_DIR
    games_dir.mkdir(parents=True, exist_ok=True)
    for stale in games_dir.glob("*.json"):
        stale.unlink()

    ordered = sorted(games, key=lambda pair: (pair[0].date, pair[0].game_id))

    for game, snapshots in ordered:
        _write_json(
            games_dir / f"{game.game_id}.json",
            {
                "schema_version": SCHEMA_VERSION,
                "game_id": game.game_id,
                "snapshots": [_snapshot(s) for s in snapshots],
            },
        )

    _write_json(
        out_dir / INDEX_FILE,
        {"schema_version": SCHEMA_VERSION, "games": [_game_entry(game) for game, _ in ordered]},
    )
