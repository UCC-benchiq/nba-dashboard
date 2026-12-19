"""Stage 1: read raw CSVs from the raw data directory (constitution Principle II).

Every column is read as a string and empty cells stay empty strings; interpretation happens in
later stages.
"""

from __future__ import annotations

import re
from dataclasses import dataclass
from pathlib import Path

import pandas as pd

DEFAULT_RAW_DIR = Path("data/raw")
GAMES_FILE = "games.csv"
PLAY_FILE_PATTERN = re.compile(r"^playbyplay_(?P<game_id>.+)\.csv$")


@dataclass(frozen=True)
class RawData:
    games: pd.DataFrame
    plays: dict[str, pd.DataFrame]  # keyed by the game ID in the file name


def _read_csv(path: Path) -> pd.DataFrame:
    return pd.read_csv(path, dtype=str, keep_default_na=False)


def load(raw_dir: Path = DEFAULT_RAW_DIR) -> RawData:
    raw_dir = Path(raw_dir)
    if not raw_dir.is_dir():
        raise FileNotFoundError(f"raw data directory not found: {raw_dir}")

    games_path = raw_dir / GAMES_FILE
    if not games_path.is_file():
        raise FileNotFoundError(f"{GAMES_FILE} not found in {raw_dir}")

    plays: dict[str, pd.DataFrame] = {}
    for path in sorted(raw_dir.glob("playbyplay_*.csv")):
        match = PLAY_FILE_PATTERN.match(path.name)
        if match:
            plays[match["game_id"]] = _read_csv(path)

    return RawData(games=_read_csv(games_path), plays=plays)
