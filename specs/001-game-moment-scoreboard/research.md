# Research: Game Moment Scoreboard (POC)

All Technical Context items were supplied by the user or checked locally; nothing is left as
NEEDS CLARIFICATION. This file records the decisions that the user input left open.

## R1. Python environment

- **Decision**: Use the existing conda env `nba` (`C:\Users\digha\anaconda3\envs\nba\python.exe`,
  Python 3.11.18). Verified: pandas 3.1.2 and nba_api 1.12.0 were already installed; pytest 9.2.0
  was installed during planning. CI uses `actions/setup-python` with 3.11 and installs from a
  root `requirements.txt` pinned to the local versions (pandas, pytest). nba_api is NOT in
  `requirements.txt` because only `scripts/fetch_sample_data.py` uses it and CI never runs it.
- **Rationale**: Local and CI runs use the same interpreter major/minor and the same library
  versions; CI stays free of network-dependent packages it does not need.
- **Alternatives considered**: An `environment.yml` for conda in CI (slower, adds a tool to CI);
  putting nba_api in `requirements.txt` (unneeded install in CI).
- **Note**: pandas 3 enables copy-on-write and the string dtype by default. Code must not rely on
  chained assignment, and score columns must be converted explicitly (`pd.to_numeric`,
  nullable `Int64`).

## R2. nba_api source data shape

Checked against the installed nba_api 1.12.0 (`expected_data`).

- **LeagueGameFinder** returns one row per team per game: `SEASON_ID, TEAM_ID,
  TEAM_ABBREVIATION, TEAM_NAME, GAME_ID, GAME_DATE, MATCHUP, WL, MIN, PTS, ...`.
  `MATCHUP` is `"BOS @ LAL"` on the away team's row and `"LAL vs. BOS"` on the home team's row,
  so home/away is derived from `@` vs `vs.`.
- **PlayByPlayV3** returns one row per action: `gameId, actionNumber, clock, period, teamId,
  teamTricode, ..., scoreHome, scoreAway, ..., description, actionType, subType, ...`.
  - `clock` is an ISO-8601 duration of time remaining, e.g. `PT08M42.00S`, `PT00M05.40S`.
  - `scoreHome` / `scoreAway` are filled only on scoring actions and empty otherwise, hence the
    forward-fill.
  - `actionType == "period"` with `subType` `start` / `end` marks period boundaries.
  - Periods 1–4 are 12 minutes; period 5 onward is overtime of 5 minutes each.
- **Decision**: Save raw responses unchanged as CSV:
  `data/raw/games.csv` (the LeagueGameFinder rows of the 5 chosen games, 2 rows per game) and
  `data/raw/playbyplay_<GAME_ID>.csv` (one per game). `GAME_ID` is kept as a string to preserve
  its leading zeros (`0022400061`).
- **Rationale**: Raw stays raw (Principle II); all interpretation happens in the pipeline where it
  is tested.

## R3. Which 5 games the fetch script picks

- **Decision**: `scripts/fetch_sample_data.py` queries LeagueGameFinder for the 2024-25 NBA
  regular season (`league_id_nullable="00"`, `season_nullable="2024-25"`,
  `season_type_nullable="Regular Season"`) and picks, deterministically, the 4 earliest games plus
  the earliest game that went to overtime (team `MIN` >= 265; regulation games show 239–241, so
  "> 240" would misfire). It sleeps about 1 second between
  requests and retries a failed request up to 3 times. Season and selection rule are constants
  at the top of the script.
- **Rationale**: Deterministic, so re-running produces the same files; guarantees at least one
  overtime game so the `OT1` edge case is exercised by real data.
- **Alternatives considered**: Hard-coding game IDs (opaque, and IDs could not be verified while
  planning); random selection (not reproducible).

## R4. From play-by-play to moments ("snapshots")

- **Decision**:
  1. **Order** events by `period`, then seconds remaining (descending), then `actionNumber`.
  2. **game_state.update(state, event)** is a pure function returning a new `GameState`
     (period, seconds_remaining, home_score, away_score). A missing score keeps the previous value
     (forward-fill); the initial state is 0–0.
  3. **Snapshots** are emitted for: the start of each period present in the data, every event
     where either score changes, and the end of each period. If the source lacks an explicit
     period start or end action, the snapshot is still produced at the full clock / `00:00`.
  4. **De-duplicate** by `(period, clock)` keeping the last state at that clock, so an and-one
     at `Q3 08:42` shows one moment with the score after the free throw (spec edge case).
- **Score corrections**: Real data occasionally lowers a score (an overturned basket). Snapshots
  show the source score as-is (FR-005); validation does NOT require scores to be non-decreasing.

## R5. Clock formatting and seconds_elapsed

- **Decision**: `clock` is `"MM:SS"` of time remaining, rounding fractional seconds **up**
  (`PT00M05.40S` → `00:06`, `PT00M00.40S` → `00:01`). `seconds_elapsed` is an integer:
  the sum of lengths of earlier periods plus (period length − rounded-up seconds remaining).
- **Rationale**: Rounding up reserves `00:00` for the true end of a period, so a basket with 0.4
  seconds left is not merged into the period-end moment, and `seconds_elapsed` stays consistent
  with the displayed clock and strictly ordered.
- **Alternatives considered**: Rounding down (merges late scores into the buzzer moment);
  showing tenths (`00:05.4`, contradicts the `MM:SS` format in the spec and user input).

## R6. Validation rules

- **Decision**: The validate stage fails the run with a clear message if: required columns are
  missing; a game in `games.csv` does not have exactly one home and one away row; a game has no
  play-by-play file or an empty one; a clock value does not parse; a period is < 1; a score is
  negative or non-numeric; or the last known score of a game differs from that team's `PTS` in
  `games.csv`.
- **Rationale**: The final-score cross-check ties the two raw sources together and catches
  ingest or forward-fill errors that would otherwise produce a wrong scoreboard silently.

## R7. Pipeline input path vs. tests

- **Decision**: `ingest` takes a `raw_dir` argument defaulting to `data/raw/`, and `run` takes
  `--raw-dir` / `--out-dir` with defaults `data/raw/` and `app/public/data/`. Unit and integration
  tests pass small hand-written fixture CSVs from `tests/fixtures/`. One test runs the pipeline on
  the committed `data/raw/` and checks it yields 5 games (FR-009).
- **Rationale**: Production runs read only `data/raw/` (Principle II); injecting the path is what
  makes each stage testable with controlled edge cases (Principle VI).

## R8. Frontend stack details

- **Decision**: Vite + React + TypeScript, Tailwind CSS v4 via `@tailwindcss/vite`, and **Tremor
  Raw** (copy-paste components in `app/src/components/`: `Card`, `Select`, with their
  `clsx` / `tailwind-merge` / `tailwind-variants` / Radix Select dependencies).
  With Tailwind v4 the "Tailwind config" is the `@theme` block in `app/src/index.css`; that is
  where frontend-design styling (colors, fonts, sizes) is applied (Principle V).
- **Rationale**: The tremor-design-system skill recommends Tremor Raw for new projects; Tremor
  Raw targets Tailwind v4. TypeScript catches contract mismatches at build time, which CI runs.
- **Alternatives considered**: `@tremor/react` NPM (Tailwind v3 only, less actively developed);
  plain JavaScript (no compile-time check against the data contract).
- **Data fetching**: URLs are built as `import.meta.env.BASE_URL + "data/games.json"` and
  `import.meta.env.BASE_URL + "data/games/<id>.json"`; Vite `base: '/nba-dashboard/'`. Labels such as
  `BOS @ LAL, 2025-01-15` and `Q3 08:42` are formatted in the frontend from contract fields; this
  is presentation logic, not computation (Principle I).
- **Frontend tests**: None in this feature. The constitution requires pytest for pipeline stages
  only; the frontend is checked by type-checking and building in CI (Principle VII).

## R9. GitHub Actions and Pages

- **Decision**: One workflow `.github/workflows/ci.yml`:
  - `test` job: setup-python 3.11, `pip install -r requirements.txt`, `pytest`.
  - `build` job (needs `test`): run the pipeline (`python -m pipeline.run`), setup-node, `npm ci`
    and `npm run build` in `app/`; on push to `main` it uploads `app/dist` with
    `actions/upload-pages-artifact`.
  - `deploy` job (needs `build`, only on push to `main`): `actions/deploy-pages`, with
    `permissions: pages: write, id-token: write`, `environment: github-pages`, and a `pages`
    concurrency group.
  - Pull requests run `test` and `build` only.
- **Manual one-time step**: In the GitHub repo, Settings → Pages → Source must be set to
  "GitHub Actions". The repo must be named `nba-dashboard` for the `/nba-dashboard/` base path.
- **Generated data**: `app/public/data/` is added to `.gitignore`; CI regenerates it from the
  committed `data/raw/` on every build.
