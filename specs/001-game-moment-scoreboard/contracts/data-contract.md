# Data Contract (design draft for `docs/data-contract.md`)

This is the planned content of `docs/data-contract.md`, the canonical contract required by
constitution Principle III. Implementation creates `docs/data-contract.md` from this draft; after
that, `docs/data-contract.md` is the source of truth.

**schema_version**: `1.0.0`

## Versioning

- Every output file has a top-level `schema_version` string (semantic version).
- MAJOR: a field is removed, renamed, or changes meaning or type.
- MINOR: a field or file is added.
- PATCH: documentation-only clarification.
- Any change to the output updates this document and `schema_version` in the same change.

## Files

Written by the pipeline to `app/public/data/` (generated, not committed) and served under the
site's base path.

### `games.json` — list of games

```json
{
  "schema_version": "1.0.0",
  "games": [
    {
      "game_id": "0022400061",
      "date": "2024-10-22",
      "home": { "team_id": 1610612738, "abbreviation": "BOS" },
      "away": { "team_id": 1610612752, "abbreviation": "NYK" }
    }
  ]
}
```

| Field | Type | Meaning |
|-------|------|---------|
| `games` | array | All games, ordered by `date` ascending, then `game_id` |
| `games[].game_id` | string | NBA game ID; also the file name in `games/` |
| `games[].date` | string | Game date, `YYYY-MM-DD` |
| `games[].home` / `away` | object | `team_id` (integer), `abbreviation` (3-letter string) |

### `games/<game_id>.json` — moments of one game

```json
{
  "schema_version": "1.0.0",
  "game_id": "0022400061",
  "snapshots": [
    { "period": 1, "clock": "12:00", "seconds_elapsed": 0,    "home_score": 0,   "away_score": 0 },
    { "period": 1, "clock": "11:41", "seconds_elapsed": 19,   "home_score": 0,   "away_score": 2 },
    { "period": 4, "clock": "00:00", "seconds_elapsed": 2880, "home_score": 132, "away_score": 109 }
  ]
}
```

Example values are illustrative.

| Field | Type | Meaning |
|-------|------|---------|
| `game_id` | string | Matches the entry in `games.json` |
| `snapshots` | array | Moments of the game in game order; `seconds_elapsed` never decreases (a period end and the next period start share a value) |
| `snapshots[].period` | integer | 1–4 quarters; 5 = first overtime, 6 = second, ... |
| `snapshots[].clock` | string | Time remaining in the period, `MM:SS`, fractional seconds rounded up |
| `snapshots[].seconds_elapsed` | integer | Game seconds elapsed since tip-off (quarters 720 s, overtimes 300 s) |
| `snapshots[].home_score` | integer | Home score at this moment (forward-filled) |
| `snapshots[].away_score` | integer | Away score at this moment (forward-filled) |

## Guarantees

- Snapshots exist for each period start, each score change, and each period end.
- No two snapshots of a game share the same `period` and `clock`; where several events share a
  clock, the snapshot holds the score after all of them.
- The first snapshot is period 1, `12:00`, 0–0; the last is the final period at `00:00` with the
  final score.

## Frontend display rules (presentation only)

- Game label: `"{away.abbreviation} @ {home.abbreviation}, {date}"`.
- Moment label: `"Q{period} {clock}"` for periods 1–4, `"OT{period - 4} {clock}"` for 5+.
