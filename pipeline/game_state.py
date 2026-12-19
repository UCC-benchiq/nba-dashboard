"""Stage 4: replay a game's events through update(state, event) and record snapshots.

Rules: specs/001-game-moment-scoreboard/data-model.md, sections 3 and 4.
"""

from __future__ import annotations

from dataclasses import dataclass, replace

from pipeline.standardise import Event

REGULATION_PERIODS = 4
REGULATION_PERIOD_SECONDS = 720
OVERTIME_PERIOD_SECONDS = 300


def period_length(period: int) -> int:
    return REGULATION_PERIOD_SECONDS if period <= REGULATION_PERIODS else OVERTIME_PERIOD_SECONDS


def period_start_elapsed(period: int) -> int:
    return sum(period_length(p) for p in range(1, period))


@dataclass(frozen=True)
class GameState:
    period: int = 1
    seconds_remaining: int = REGULATION_PERIOD_SECONDS
    home_score: int = 0
    away_score: int = 0


@dataclass(frozen=True)
class Snapshot:
    period: int
    seconds_remaining: int
    seconds_elapsed: int
    home_score: int
    away_score: int


def update(state: GameState, event: Event) -> GameState:
    """Return the state after event. Missing scores keep their previous value (forward-fill)."""
    return GameState(
        period=event.period,
        seconds_remaining=event.seconds_remaining,
        home_score=state.home_score if event.home_score is None else event.home_score,
        away_score=state.away_score if event.away_score is None else event.away_score,
    )


def _snapshot(state: GameState) -> Snapshot:
    return Snapshot(
        period=state.period,
        seconds_remaining=state.seconds_remaining,
        seconds_elapsed=period_start_elapsed(state.period) + period_length(state.period) - state.seconds_remaining,
        home_score=state.home_score,
        away_score=state.away_score,
    )


def build_snapshots(events: list[Event]) -> list[Snapshot]:
    """Snapshots at each period start, each score change and each period end.

    Events must be ordered as standardise orders them. Snapshots at the same period and clock
    collapse to the last one, so several events at one clock show the score after all of them.
    """
    snapshots: list[Snapshot] = []

    def record(state: GameState) -> None:
        snapshot = _snapshot(state)
        previous = snapshots[-1] if snapshots else None
        if previous and (previous.period, previous.seconds_remaining) == (snapshot.period, snapshot.seconds_remaining):
            snapshots[-1] = snapshot
        else:
            snapshots.append(snapshot)

    state = GameState()
    current_period: int | None = None

    for event in events:
        if event.period != current_period:
            if current_period is not None:
                record(replace(state, seconds_remaining=0))  # end of the previous period
            current_period = event.period
            state = replace(state, period=event.period, seconds_remaining=period_length(event.period))
            record(state)  # start of the new period

        previous = state
        state = update(state, event)
        score_changed = (state.home_score, state.away_score) != (previous.home_score, previous.away_score)
        if score_changed or event.kind != "other":
            record(state)

    if current_period is not None:
        record(replace(state, seconds_remaining=0))  # end of the final period

    return snapshots
