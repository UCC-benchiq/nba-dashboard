from pathlib import Path

import pytest

from pipeline import ingest
from tests.conftest import OVERTIME_GAME, REGULATION_GAME


def test_default_raw_dir_is_data_raw():
    assert ingest.DEFAULT_RAW_DIR == Path("data/raw")


def test_loads_games_and_every_play_by_play_file(fixture_raw_dir):
    raw = ingest.load(fixture_raw_dir)

    assert len(raw.games) == 4
    assert set(raw.plays) == {REGULATION_GAME, OVERTIME_GAME}
    assert len(raw.plays[REGULATION_GAME]) == 19
    assert len(raw.plays[OVERTIME_GAME]) == 15


def test_game_ids_keep_leading_zeros(fixture_raw_dir):
    raw = ingest.load(fixture_raw_dir)

    assert set(raw.games["GAME_ID"]) == {REGULATION_GAME, OVERTIME_GAME}
    assert set(raw.plays[REGULATION_GAME]["gameId"]) == {REGULATION_GAME}


def test_empty_cells_stay_empty_strings(fixture_raw_dir):
    raw = ingest.load(fixture_raw_dir)
    plays = raw.plays[REGULATION_GAME]

    jump_ball = plays[plays["actionNumber"] == "2"].iloc[0]
    assert jump_ball["scoreHome"] == ""
    assert jump_ball["scoreAway"] == ""


def test_missing_raw_dir_raises_clear_error(tmp_path):
    with pytest.raises(FileNotFoundError, match="raw data directory"):
        ingest.load(tmp_path / "does-not-exist")


def test_missing_games_csv_raises_clear_error(raw_copy):
    (raw_copy / "games.csv").unlink()

    with pytest.raises(FileNotFoundError, match="games.csv"):
        ingest.load(raw_copy)
