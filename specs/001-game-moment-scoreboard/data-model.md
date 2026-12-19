# Data Model: Game Moment Scoreboard (POC)

Data moves through four shapes: raw CSV → standardised records → game state → exported
snapshots. Only the exported shape is a contract with the frontend
([contracts/data-contract.md](./contracts/data-contract.md)); the others are internal to the
pipeline.

## 1. Raw (files in `data/raw/`, written by `scripts/fetch_sample_data.py`)

| File | Rows | Columns used by the pipeline |
|------|------|------------------------------|
| `games.csv` | 2 per game (one per team) | `GAME_ID` (string), `GAME_DATE` (`YYYY-MM-DD`), `TEAM_ID`, `TEAM_ABBREVIATION`, `MATCHUP`, `PTS` |
| `playbyplay_<GAME_ID>.csv` | 1 per action | `gameId`, `actionNumber`, `clock` (`PT08M42.00S`), `period`, `scoreHome`, `scoreAway`, `actionType`, `subType` |

All other columns are kept in the raw files but ignored.

## 2. Standardised (output of `standardise`)

### Team

| Field | Type | Rule |
|-------|------|------|
| `team_id` | int | From `TEAM_ID` |
| `abbreviation` | str | From `TEAM_ABBREVIATION`, 3 uppercase letters |

### Game

| Field | Type | Rule |
|-------|------|------|
| `game_id` | str | `GAME_ID`, leading zeros preserved |
| `date` | str | `GAME_DATE` as `YYYY-MM-DD` |
| `home` | Team | Row whose `MATCHUP` contains `vs.` |
| `away` | Team | Row whose `MATCHUP` contains `@` |
| `final_home_score` | int | Home row `PTS` (used by validation) |
| `final_away_score` | int | Away row `PTS` (used by validation) |

### Event

| Field | Type | Rule |
|-------|------|------|
| `action_number` | int | `actionNumber` |
| `period` | int | ≥ 1; 1–4 quarters, ≥ 5 overtime |
| `seconds_remaining` | int | `clock` parsed, fractional seconds rounded **up** |
| `home_score` | int or None | `scoreHome`; None when empty |
| `away_score` | int or None | `scoreAway`; None when empty |
| `kind` | str | `period_start`, `period_end`, or `other` (from `actionType` / `subType`) |

Events of a game are ordered by `period`, `seconds_remaining` descending, then `action_number`.

## 3. GameState (used by `game_state`)

| Field | Type | Initial value |
|-------|------|---------------|
| `period` | int | 1 |
| `seconds_remaining` | int | 720 |
| `home_score` | int | 0 |
| `away_score` | int | 0 |

**Transition** — `update(state, event) -> GameState` (pure; returns a new state):

- `period` and `seconds_remaining` take the event's values.
- `home_score` / `away_score` take the event's value when present, otherwise keep the previous
  value (forward-fill).

**Snapshot emission** (looping `update` over a game's events):

- A snapshot is recorded at the start of each period (full clock), after every event where either
  score changed, and at the end of each period (`00:00`).
- Snapshots with the same `(period, seconds_remaining)` collapse to the **last** one.

**Period length**: 720 s for periods 1–4, 300 s for period ≥ 5.

## 4. Exported Snapshot (per moment; see contract)

| Field | Type | Rule |
|-------|------|------|
| `period` | int | ≥ 1 |
| `clock` | str | `MM:SS` of `seconds_remaining` |
| `seconds_elapsed` | int | Sum of earlier period lengths + (period length − `seconds_remaining`) |
| `home_score` | int | ≥ 0, forward-filled |
| `away_score` | int | ≥ 0, forward-filled |

Invariants per game (tested):

- Snapshots are in game order: `seconds_elapsed` never decreases (a period end and the next
  period start share the same value).
- The first snapshot is `period 1`, `12:00`, `0`–`0`.
- The last snapshot is the final period at `00:00`, and its scores equal the game's final scores.
- No two snapshots share `(period, clock)`.

## Validation rules (stage `validate`, from research R6)

Run fails with a message naming the game and the problem when:

- Required columns are missing from `games.csv` or a play-by-play file.
- A game does not have exactly one home row and one away row.
- A game's play-by-play file is missing or empty.
- A `clock` value does not match `PT<m>M<s>S`, or a `period` is < 1.
- A score is non-numeric or negative.
- A game's last known score differs from its `PTS` in `games.csv`.

## Mapping to spec entities

| Spec entity | Model |
|-------------|-------|
| Game | Game (+ exported game entry) |
| Team | Team |
| Moment | Exported Snapshot |
