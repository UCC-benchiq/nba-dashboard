---

description: "Task list for Game Moment Scoreboard (POC)"
---

# Tasks: Game Moment Scoreboard (POC)

**Input**: Design documents from `specs/001-game-moment-scoreboard/`

**Prerequisites**: plan.md, spec.md, research.md, data-model.md, contracts/data-contract.md,
quickstart.md

**Tests**: Included for the pipeline. Constitution Principle VI requires pytest tests for every
pipeline stage. No frontend test framework (research R8); the frontend is checked by type-check,
build, and the quickstart walkthrough.

**Organization**: The pipeline produces the data both stories need, so it is Foundational
(Phase 2). User Story 1 is the display of a chosen moment; User Story 2 is switching between
moments and games.

## Format: `[ID] [P?] [Story] Description`

- **[P]**: Can run in parallel (different files, no dependencies on incomplete tasks)
- **[Story]**: Which user story this task belongs to (US1, US2)
- Paths are relative to the repository root and follow the structure in plan.md

Python commands use the conda env `nba`: `C:\Users\digha\anaconda3\envs\nba\python.exe`.

---

## Phase 1: Setup (Shared Infrastructure)

**Purpose**: Project skeleton for the pipeline and the frontend

- [X] T001 Create the directories `scripts/`, `data/raw/`, `pipeline/`, `tests/fixtures/raw/`, `docs/` and an empty `pipeline/__init__.py` per plan.md Project Structure
- [X] T002 [P] Create `requirements.txt` pinning `pandas==3.1.2` and `pytest==9.2.0` (no nba_api; research R1)
- [X] T003 [P] Create `pyproject.toml` with `[tool.pytest.ini_options]` `testpaths = ["tests"]` and `pythonpath = ["."]`
- [X] T004 [P] Add `app/public/data/` to `.gitignore` (generated pipeline output; research R9)
- [X] T005 Scaffold the frontend with `npm create vite@latest app -- --template react-ts`, then delete the template demo content (`app/src/App.css`, `app/src/assets/`, demo markup in `app/src/App.tsx`, `app/public/vite.svg`)
- [X] T006 Install `tailwindcss` and `@tailwindcss/vite` in `app/` and configure `app/vite.config.ts` with `base: '/nba-dashboard/'` and the React and Tailwind plugins
- [X] T007 Replace `app/src/index.css` with `@import "tailwindcss";` and an `@theme` block holding the frontend-design styling (color palette, font family, scoreboard score size tokens); this is the only place styling choices are defined (Principle V, research R8)
- [X] T008 Install the Tremor Raw dependencies in `app/` (`clsx`, `tailwind-merge`, `tailwind-variants`, `@radix-ui/react-select`, `@remixicon/react`) and add the Tremor Raw helpers (`cx`, `focusInput`, `focusRing`, `hasErrorInput`) in `app/src/lib/utils.ts`
- [X] T009 [P] Add the Tremor Raw `Card` component in `app/src/components/Card.tsx`
- [X] T010 [P] Add the Tremor Raw `Select` component (Radix-based) in `app/src/components/Select.tsx`

---

## Phase 2: Foundational (Blocking Prerequisites)

**Purpose**: Contract, raw sample data, and the tested pipeline that writes the JSON both user
stories display

**⚠️ CRITICAL**: No user story work can begin until this phase is complete

### Contract and raw data

- [X] T011 [P] Create `docs/data-contract.md` from `specs/001-game-moment-scoreboard/contracts/data-contract.md` (remove the "design draft" preamble; `schema_version` `1.0.0`)
- [X] T012 [P] Write `scripts/fetch_sample_data.py`: query `LeagueGameFinder` for the 2024-25 regular season, pick the 4 earliest games plus the earliest overtime game (team `MIN` >= 265), fetch `PlayByPlayV3` for each, sleep ~1 s between requests with up to 3 retries, and save unchanged responses as `data/raw/games.csv` (the 10 team rows) and `data/raw/playbyplay_<GAME_ID>.csv`, keeping `GAME_ID` as a string (research R2, R3; raw columns per data-model.md section 1). Must not be imported by `pipeline/`
- [X] T013 Run `scripts/fetch_sample_data.py` locally with the `nba` env, confirm `data/raw/games.csv` has 10 rows and 5 play-by-play files exist with at least one game reaching period 5, and commit the CSVs in `data/raw/`
- [X] T014 [P] Hand-write test fixtures in `tests/fixtures/raw/`: `games.csv` with 2 games (4 rows, same columns as data-model.md section 1) and one `playbyplay_<GAME_ID>.csv` per game. Game A (regulation) includes an and-one (basket and free throw at the same clock), a score at `PT00M00.40S`, a period with no `period`/`end` action, and one score correction (score decreases). Game B reaches period 5 (overtime). Each game's last scores equal its `PTS` rows

### Tests (write first; they must fail before the matching implementation)

- [X] T015 [P] Write `tests/test_ingest.py`: reads `games.csv` and every `playbyplay_*.csv` from a given `raw_dir`; `GAME_ID`/`gameId` keep leading zeros; missing `raw_dir` raises a clear error
- [X] T016 [P] Write `tests/test_validate.py`: one test per rule in data-model.md "Validation rules", each built by copying the fixtures into `tmp_path` and breaking one thing; valid fixtures pass; a score decrease does NOT fail (research R4)
- [X] T017 [P] Write `tests/test_standardise.py`: home/away from `MATCHUP`; `game_id` leading zeros; `seconds_remaining` rounds up (`PT00M05.40S` → 6, `PT00M00.40S` → 1); empty scores become None; `kind` mapping; event ordering (period, seconds remaining desc, action number)
- [X] T018 [P] Write `tests/test_game_state.py`: initial state; `update` returns a new state and forward-fills missing scores; snapshots at period start, score changes and period end (including the period with no end action); same-clock events collapse to the last (and-one); overtime period length 300 s; `seconds_elapsed`; the per-game invariants listed in data-model.md section 4
- [X] T019 [P] Write `tests/test_export.py`: writes `games.json` and `games/<game_id>.json` into an output dir; both carry `schema_version` `"1.0.0"`; games ordered by date then game_id; `clock` formatted `MM:SS`; field names and types match `docs/data-contract.md`; stale files in `games/` are removed
- [X] T020 [P] Write `tests/test_run.py`: `pipeline.run` on `tests/fixtures/raw/` into `tmp_path` produces the expected files; running on the committed `data/raw/` produces exactly 5 games whose snapshots satisfy the data-model.md section 4 invariants (FR-009, SC-003); an invalid raw dir exits non-zero with the validation message

### Implementation

- [X] T021 Implement `pipeline/ingest.py`: `load(raw_dir: Path = Path("data/raw"))` returning the games DataFrame and a dict of play-by-play DataFrames keyed by game ID, reading ID columns as strings (research R7)
- [X] T022 Implement `pipeline/validate.py`: `ValidationError` and `validate(raw)` enforcing every rule in data-model.md "Validation rules", including the final-score cross-check against `Game.final_home_score` and `Game.final_away_score` (data-model.md); messages name the game and the problem
- [X] T023 Implement `pipeline/standardise.py`: dataclasses and conversion for data-model.md section 2 — `Team.team_id`, `Team.abbreviation`, `Game.game_id`, `Game.date`, `Game.home`, `Game.away`, `Game.final_home_score`, `Game.final_away_score`, `Event.action_number`, `Event.period`, `Event.seconds_remaining`, `Event.home_score`, `Event.away_score`, `Event.kind` — and the event ordering rule; convert scores explicitly (pandas 3, research R1)
- [X] T024 Implement `pipeline/game_state.py`: `GameState` with `GameState.period`, `GameState.seconds_remaining`, `GameState.home_score`, `GameState.away_score` (data-model.md section 3, initial values as listed), pure `update(state, event)`, period lengths, and `build_snapshots(events)` producing snapshots with `Exported Snapshot.period`, `Exported Snapshot.seconds_elapsed`, `Exported Snapshot.home_score`, `Exported Snapshot.away_score` (data-model.md section 4) plus seconds remaining, applying the emission and same-clock collapse rules
- [X] T025 Implement `pipeline/export.py`: `SCHEMA_VERSION = "1.0.0"`; format `Exported Snapshot.clock` (data-model.md section 4) from seconds remaining; write `games.json` and `games/<game_id>.json` exactly as in `docs/data-contract.md`, clearing old files in `games/` first
- [X] T026 Implement `pipeline/run.py`: `python -m pipeline.run [--raw-dir data/raw] [--out-dir app/public/data]` chaining ingest → validate → standardise → build_snapshots → export, printing a one-line summary per game and exiting non-zero on `ValidationError`
- [X] T027 Run `python -m pytest` (all green) and `python -m pipeline.run` with the `nba` env; confirm `app/public/data/games.json` lists 5 games and `app/public/data/games/` holds 5 files (quickstart steps 2–3)

**Checkpoint**: Pipeline tested and generating contract-conformant JSON; frontend work can begin

---

## Phase 3: User Story 1 - See the score at a chosen moment of a game (Priority: P1) 🎯 MVP

**Goal**: The coach picks a game and a moment and sees both teams' scores at that moment on a
large scoreboard.

**Independent Test**: Open the dashboard, choose any game and moment, and compare the
scoreboard with that snapshot in `app/public/data/games/<id>.json` (quickstart step 4, checks
1–5, 7, 8).

- [X] T028 [P] [US1] Create `app/src/data.ts`: TypeScript types mirroring `docs/data-contract.md` (games index, game entry, team, game file, snapshot) and `fetchGames()` / `fetchGame(gameId)` building URLs from `import.meta.env.BASE_URL + "data/..."`, throwing on a non-OK response
- [X] T029 [P] [US1] Create `app/src/format.ts`: `gameLabel(game)` → `"AWAY @ HOME, YYYY-MM-DD"` and `momentLabel(snapshot)` → `"Q{n} MM:SS"` or `"OT{n-4} MM:SS"` per the display rules in `docs/data-contract.md` (FR-001, FR-002); formatting only, no calculations (Principle I)
- [X] T030 [P] [US1] Create `app/src/Scoreboard.tsx`: a Tremor `Card` showing away abbreviation and score on the left and home abbreviation and score on the right, with scores sized from the `@theme` tokens so they read from 3 m (FR-004, FR-006, SC-002)
- [X] T031 [US1] Implement `app/src/App.tsx`: on mount load games, select the first game, load its file and select its first snapshot (FR-008); render a game `Select` (FR-001) and a moment `Select` (FR-002) using Tremor Raw components, and the `Scoreboard`; show a short plain-language message if any fetch fails (spec edge case "Data unavailable"); render nothing else (FR-010)
- [X] T032 [US1] Update `app/src/main.tsx` to import `index.css` and render `App`, and set the page title to "BenchIQ" in `app/index.html`
- [X] T033 [US1] Run `npm run build` in `app/` (no type errors), then `npm run dev` and walk through quickstart step 4 checks 1–5, 7 and 8

**Checkpoint**: User Story 1 is fully functional and demoable

---

## Phase 4: User Story 2 - Move between moments and games (Priority: P2)

**Goal**: Changing the moment or the game always shows the right scores for the right game.

**Independent Test**: Select a game, pick several moments, then switch games; after each change
check the moment list and scoreboard (quickstart step 4, check 6).

- [X] T034 [US2] In `app/src/App.tsx`, on game change reset the moment to the new game's first snapshot (FR-007), clear the previous game's snapshots while the new file loads so the old score is never shown with the new teams, and ignore responses for a game that is no longer selected (rapid switching)
- [X] T035 [US2] Verify in `npm run dev` that moment changes update the scoreboard immediately without refetching (SC-004) and that quickstart step 4 check 6 passes, including rapid switching between games

**Checkpoint**: Both user stories work

---

## Phase 5: Polish & Cross-Cutting Concerns

**Purpose**: CI/CD gate and final validation

- [X] T036 Create `.github/workflows/ci.yml` per research R9: `test` job (Python 3.11, `pip install -r requirements.txt`, `pytest`); `build` job needing `test` (run `python -m pipeline.run`, Node 26, `npm ci`, `npm run lint` and `npm run build` in `app/`, upload `app/dist` as the Pages artifact on push to `main`); `deploy` job needing `build`, only on push to `main`, with `pages: write`, `id-token: write`, `environment: github-pages` and a `pages` concurrency group; pull requests run `test` and `build` only
- [X] T037 Confirm no leftover Vite template files or unused code remain under `app/src/` and `app/public/`, and that `pipeline/` does not import anything from `scripts/` (Principles II, VII)
- [X] T038 Run the full quickstart.md validation, including step 5 (`npm run build` and `npm run preview` at `/nba-dashboard/`)
- [ ] T039 After setting repo Settings → Pages → Source to "GitHub Actions", open a pull request to confirm only `test` and `build` run, then merge to `main` and confirm the site deploys and works at `https://<github-user>.github.io/nba-dashboard/` (quickstart step 6)

---

## Dependencies & Execution Order

### Phase Dependencies

- **Setup (Phase 1)**: No dependencies. T006–T008 depend on T005; T009–T010 depend on T008.
- **Foundational (Phase 2)**: Depends on T001–T003. T013 depends on T012. Tests T015–T019
  depend on T014; T020 also depends on T013. Implementation T021–T026 runs in order, each after
  its test (T015 → T021, T016 → T022, T017 → T023, T018 → T024, T019 → T025, T020 → T026).
  T027 depends on T021–T026.
- **User Story 1 (Phase 3)**: Depends on Phase 1 (T005–T010) and T027 (generated data) and
  T011 (contract).
- **User Story 2 (Phase 4)**: Depends on T031 (same file, `app/src/App.tsx`).
- **Polish (Phase 5)**: T036 can be written any time after T026 and T005; T037–T039 depend on
  both stories.

### User Story Dependencies

- **US1 (P1)**: Independent once Foundational is done.
- **US2 (P2)**: Builds on the selection logic in US1's `app/src/App.tsx`; it is still tested
  separately (quickstart check 6).

### Within the Foundational phase

- Tests are written first and must fail, then the matching stage is implemented.
- Stage order follows the data flow: ingest → validate → standardise → game_state → export → run.

### Parallel Opportunities

- Setup: T002, T003, T004 together; T009 and T010 together.
- Foundational: T011, T012, T014 together; then T015–T019 together (T020 once T013 is done).
- Python work (Phase 2) and frontend setup (T005–T010) can proceed in parallel.
- US1: T028, T029, T030 together, then T031.

---

## Parallel Example: Foundational tests

```text
Task: "Write tests/test_ingest.py"
Task: "Write tests/test_validate.py"
Task: "Write tests/test_standardise.py"
Task: "Write tests/test_game_state.py"
Task: "Write tests/test_export.py"
```

## Parallel Example: User Story 1

```text
Task: "Create app/src/data.ts"
Task: "Create app/src/format.ts"
Task: "Create app/src/Scoreboard.tsx"
```

---

## Implementation Strategy

### MVP First (User Story 1 Only)

1. Complete Phase 1: Setup
2. Complete Phase 2: Foundational (contract, raw data, tested pipeline)
3. Complete Phase 3: User Story 1
4. **STOP and VALIDATE**: quickstart step 4 checks 1–5, 7, 8
5. Optionally add T036 to deploy the MVP

### Incremental Delivery

1. Setup + Foundational → pipeline generates correct JSON
2. User Story 1 → demoable scoreboard (MVP)
3. User Story 2 → reliable switching
4. Polish → CI gate, deployment, full quickstart pass

---

## Notes

- [P] tasks touch different files and have no dependencies on incomplete tasks
- Each pipeline stage keeps its tests green before the next stage starts
- Commit after each task or logical group; `data/raw/` CSVs are committed, `app/public/data/` is not
- Avoid adding anything not in the spec (Principle VII)
