from pathlib import Path

import pytest

from pipeline import ingest
from pipeline.validate import ValidationError, validate
from tests.conftest import REGULATION_GAME


def play_file(raw_dir: Path, game_id: str = REGULATION_GAME) -> Path:
    return raw_dir / f"playbyplay_{game_id}.csv"


def replace_in(path: Path, old: str, new: str) -> None:
    text = path.read_text()
    assert old in text, f"fixture text not found: {old}"
    path.write_text(text.replace(old, new, 1))


def assert_invalid(raw_dir: Path, message: str) -> None:
    with pytest.raises(ValidationError, match=message):
        validate(ingest.load(raw_dir))


def test_valid_fixtures_pass(fixture_raw_dir):
    validate(ingest.load(fixture_raw_dir))


def test_score_decrease_is_allowed(fixture_raw_dir):
    # The fixture's Q2 instant-replay correction lowers MIA from 5 to 3 (research R4).
    validate(ingest.load(fixture_raw_dir))


def test_missing_games_column(raw_copy):
    replace_in(raw_copy / "games.csv", "MATCHUP", "MATCH")
    assert_invalid(raw_copy, "games.csv.*MATCHUP")


def test_missing_play_by_play_column(raw_copy):
    replace_in(play_file(raw_copy), "scoreHome", "homeScore")
    assert_invalid(raw_copy, f"{REGULATION_GAME}.*scoreHome")


def test_game_without_exactly_one_home_and_one_away_row(raw_copy):
    replace_in(raw_copy / "games.csv", "MIA vs. CHI", "MIA @ CHI")
    assert_invalid(raw_copy, f"{REGULATION_GAME}.*one home and one away")


def test_missing_play_by_play_file(raw_copy):
    play_file(raw_copy).unlink()
    assert_invalid(raw_copy, f"{REGULATION_GAME}.*no play-by-play")


def test_empty_play_by_play_file(raw_copy):
    path = play_file(raw_copy)
    header = path.read_text().splitlines()[0]
    path.write_text(header + "\n")
    assert_invalid(raw_copy, f"{REGULATION_GAME}.*empty")


def test_play_by_play_for_unknown_game(raw_copy):
    source = play_file(raw_copy)
    (raw_copy / "playbyplay_0029999999.csv").write_text(source.read_text())
    assert_invalid(raw_copy, "0029999999.*not in games.csv")


def test_unparseable_clock(raw_copy):
    replace_in(play_file(raw_copy), "PT11M30.00S", "11:30")
    assert_invalid(raw_copy, f"{REGULATION_GAME}.*clock.*11:30")


def test_period_below_one(raw_copy):
    replace_in(play_file(raw_copy), "PT11M30.00S,1,", "PT11M30.00S,0,")
    assert_invalid(raw_copy, f"{REGULATION_GAME}.*period")


def test_non_numeric_score(raw_copy):
    replace_in(play_file(raw_copy), "CHI,0,2,", "CHI,0,two,")
    assert_invalid(raw_copy, f"{REGULATION_GAME}.*score.*two")


def test_negative_score(raw_copy):
    replace_in(play_file(raw_copy), "CHI,0,2,", "CHI,0,-2,")
    assert_invalid(raw_copy, f"{REGULATION_GAME}.*score.*-2")


def test_final_score_must_match_points(raw_copy):
    replace_in(raw_copy / "games.csv", "MIA vs. CHI,W,240,8", "MIA vs. CHI,W,240,9")
    assert_invalid(raw_copy, f"{REGULATION_GAME}.*final score")
