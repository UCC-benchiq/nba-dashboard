import pytest

from pipeline import ingest
from pipeline.game_state import (
    GameState,
    Snapshot,
    build_snapshots,
    period_length,
    period_start_elapsed,
    update,
)
from pipeline.standardise import Event, standardise
from tests.conftest import OVERTIME_GAME, REGULATION_GAME


def event(period=1, seconds=600, home=None, away=None, kind="other", number=1) -> Event:
    return Event(
        action_number=number,
        period=period,
        seconds_remaining=seconds,
        home_score=home,
        away_score=away,
        kind=kind,
    )


@pytest.fixture
def snapshots(fixture_raw_dir):
    return {game.game_id: build_snapshots(events) for game, events in standardise(ingest.load(fixture_raw_dir))}


def summary(snaps: list[Snapshot]) -> list[tuple[int, int, int, int, int]]:
    return [(s.period, s.seconds_remaining, s.seconds_elapsed, s.home_score, s.away_score) for s in snaps]


# --- GameState and update -------------------------------------------------------------------


def test_initial_state():
    assert GameState() == GameState(period=1, seconds_remaining=720, home_score=0, away_score=0)


def test_update_takes_event_period_clock_and_scores():
    state = update(GameState(), event(period=2, seconds=300, home=10, away=12))

    assert state == GameState(period=2, seconds_remaining=300, home_score=10, away_score=12)


def test_update_forward_fills_missing_scores():
    before = GameState(period=1, seconds_remaining=500, home_score=10, away_score=12)

    after = update(before, event(seconds=480))

    assert after == GameState(period=1, seconds_remaining=480, home_score=10, away_score=12)


def test_update_forward_fills_each_score_independently():
    before = GameState(home_score=10, away_score=12)

    after = update(before, event(home=13))

    assert (after.home_score, after.away_score) == (13, 12)


def test_update_does_not_modify_the_input_state():
    before = GameState()

    update(before, event(home=2, away=0))

    assert before == GameState()


# --- period arithmetic ----------------------------------------------------------------------


def test_period_lengths():
    assert [period_length(p) for p in (1, 4, 5, 6)] == [720, 720, 300, 300]


def test_period_start_elapsed():
    assert [period_start_elapsed(p) for p in (1, 2, 5, 6)] == [0, 720, 2880, 3180]


# --- snapshots ------------------------------------------------------------------------------


def test_regulation_game_snapshots(snapshots):
    assert summary(snapshots[REGULATION_GAME]) == [
        # period, remaining, elapsed, home, away
        (1, 720, 0, 0, 0),  # period start
        (1, 690, 30, 0, 2),
        (1, 605, 115, 3, 2),  # and-one collapsed to the score after the free throw
        (1, 1, 719, 3, 4),  # 0.4 s rounds up to 1 s, kept apart from the buzzer
        (1, 0, 720, 3, 4),  # period end
        (2, 720, 720, 3, 4),  # period start carries the score forward
        (2, 301, 1139, 5, 4),
        (2, 240, 1200, 5, 6),
        (2, 180, 1260, 3, 6),  # score correction shown as-is
        (2, 0, 1440, 3, 6),  # period end produced although the source has no end action
        (3, 720, 1440, 3, 6),
        (3, 360, 1800, 5, 6),
        (3, 0, 2160, 5, 6),
        (4, 720, 2160, 5, 6),
        (4, 60, 2820, 8, 6),
        (4, 0, 2880, 8, 6),
    ]


def test_overtime_game_snapshots(snapshots):
    assert summary(snapshots[OVERTIME_GAME])[-4:] == [
        (4, 0, 2880, 4, 4),
        (5, 300, 2880, 4, 4),  # overtime starts with 5:00 on the clock
        (5, 150, 3030, 4, 7),
        (5, 0, 3180, 4, 7),
    ]


def test_period_without_scoring_still_has_start_and_end(snapshots):
    third = [s for s in snapshots[OVERTIME_GAME] if s.period == 3]

    assert [(s.seconds_remaining, s.home_score, s.away_score) for s in third] == [(720, 2, 2), (0, 2, 2)]


def test_snapshot_from_events_without_period_actions():
    snaps = build_snapshots([event(period=1, seconds=600, home=2, away=0, number=1)])

    assert summary(snaps) == [(1, 720, 0, 0, 0), (1, 600, 120, 2, 0), (1, 0, 720, 2, 0)]


@pytest.mark.parametrize("game_id", [REGULATION_GAME, OVERTIME_GAME])
def test_invariants(snapshots, game_id):
    snaps = snapshots[game_id]

    assert (snaps[0].period, snaps[0].seconds_remaining, snaps[0].home_score, snaps[0].away_score) == (1, 720, 0, 0)
    assert snaps[-1].seconds_remaining == 0
    elapsed = [s.seconds_elapsed for s in snaps]
    assert elapsed == sorted(elapsed)
    keys = [(s.period, s.seconds_remaining) for s in snaps]
    assert len(keys) == len(set(keys))
