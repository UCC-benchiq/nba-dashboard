import pytest

from pipeline import ingest
from pipeline.standardise import Event, Team, parse_clock, standardise
from tests.conftest import OVERTIME_GAME, REGULATION_GAME


@pytest.fixture
def games(fixture_raw_dir):
    return {game.game_id: (game, events) for game, events in standardise(ingest.load(fixture_raw_dir))}


def test_home_and_away_come_from_matchup(games):
    game, _ = games[REGULATION_GAME]

    assert game.home == Team(team_id=1610612748, abbreviation="MIA")
    assert game.away == Team(team_id=1610612741, abbreviation="CHI")


def test_game_fields(games):
    game, _ = games[OVERTIME_GAME]

    assert game.game_id == "0029900002"
    assert game.date == "2025-01-01"
    assert game.final_home_score == 4
    assert game.final_away_score == 7


@pytest.mark.parametrize(
    ("clock", "seconds"),
    [
        ("PT12M00.00S", 720),
        ("PT08M42.00S", 522),
        ("PT00M05.40S", 6),
        ("PT00M00.40S", 1),
        ("PT00M00.00S", 0),
        ("PT05M00.50S", 301),
    ],
)
def test_parse_clock_rounds_fractional_seconds_up(clock, seconds):
    assert parse_clock(clock) == seconds


def test_empty_scores_become_none(games):
    _, events = games[REGULATION_GAME]
    jump_ball = next(event for event in events if event.action_number == 2)

    assert jump_ball.home_score is None
    assert jump_ball.away_score is None


def test_event_fields_and_kind(games):
    _, events = games[REGULATION_GAME]
    by_number = {event.action_number: event for event in events}

    assert by_number[1] == Event(
        action_number=1, period=1, seconds_remaining=720, home_score=0, away_score=0, kind="period_start"
    )
    assert by_number[9].kind == "period_end"
    assert by_number[3] == Event(
        action_number=3, period=1, seconds_remaining=690, home_score=0, away_score=2, kind="other"
    )


def test_events_ordered_by_period_then_clock_then_action_number(games):
    _, events = games[REGULATION_GAME]
    keys = [(event.period, -event.seconds_remaining, event.action_number) for event in events]

    assert keys == sorted(keys)
    assert len(events) == 19


def test_overtime_period_is_kept(games):
    _, events = games[OVERTIME_GAME]

    assert max(event.period for event in events) == 5
    overtime_start = next(event for event in events if event.period == 5)
    assert overtime_start.seconds_remaining == 300
