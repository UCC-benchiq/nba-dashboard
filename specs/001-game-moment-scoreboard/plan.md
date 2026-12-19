# Implementation Plan: Game Moment Scoreboard (POC)

**Branch**: `001-game-moment-scoreboard` (spec directory; work is currently on `main`) | **Date**: 2026-12-19 | **Spec**: [spec.md](./spec.md)

**Note**: This template is filled in by the `/speckit-plan` command; its definition describes the execution workflow.

## Summary

A coach picks one of 5 sample NBA games and a moment in it, and sees a large scoreboard with both
scores at that moment. A local-only script fetches raw play-by-play for 5 games with nba_api and
commits it as CSV in `data/raw/`. A tested Python 3.11 pipeline (ingest → validate → standardise
→ game_state → export) turns it into per-game snapshot JSON that follows a versioned data
contract. A static React + Vite + Tremor dashboard only displays that JSON, and GitHub Actions
tests, builds, and deploys it to GitHub Pages.

## Technical Context

**Language/Version**: Python 3.11 (conda env `nba`, 3.11.18) for scripts and pipeline;
TypeScript for the frontend.

**Primary Dependencies**: pandas 3.1.2 (pipeline); nba_api 1.12.0 (fetch script only); React,
Vite, Tailwind CSS v4, Tremor Raw (`Card`, `Select`) with Radix Select, clsx, tailwind-merge,
tailwind-variants (frontend).

**Storage**: Files only. Raw CSV in `data/raw/` (committed); generated JSON in
`app/public/data/` (gitignored).

**Testing**: pytest 9.2.0 (installed into the `nba` env during planning), one test module per
pipeline stage plus an end-to-end pipeline test; frontend checked by type-check + build.

**Target Platform**: Static site on GitHub Pages under `/nba-dashboard/`; modern desktop browsers.

**Project Type**: Data pipeline + static web app (no backend).

**Performance Goals**: Scoreboard updates in under 1 second after a selection (SC-004); each
game file is small (about 100–250 snapshots).

**Constraints**: No server code, no secrets, no network access in the pipeline, frontend does no
calculations; fetches built from `import.meta.env.BASE_URL`; Vite `base: '/nba-dashboard/'`.

**Scale/Scope**: 5 games, 1 page, 3 UI elements (2 dropdowns + scoreboard) plus an error message.

## Constitution Check

*GATE: Must pass before Phase 0 research. Re-check after Phase 1 design.*

| Principle | Check | Status |
|-----------|-------|--------|
| I. Pipeline Owns All Computation | Forward-fill, clock parsing, snapshot selection, `seconds_elapsed`, and ordering all happen in the pipeline. The frontend only formats labels (`Q3 08:42`, `BOS @ LAL, date`) from contract fields. | PASS |
| II. Raw Data Isolation | Pipeline reads only `data/raw/` by default; `scripts/fetch_sample_data.py` is separate and is never imported by `pipeline/`. Tests inject fixture paths via the `raw_dir` argument (research R7). | PASS |
| III. Versioned Data Contract | `docs/data-contract.md` created from [contracts/data-contract.md](./contracts/data-contract.md); every output file has `schema_version` `1.0.0`. | PASS |
| IV. Static Frontend, No Server, No Secrets | React + Vite static build to GitHub Pages via Actions; no server code; nba_api needs no keys. | PASS |
| V. Tremor for Structure, frontend-design for Styling | Tremor Raw `Card` and `Select`; styling only through the Tailwind v4 `@theme` block in `app/src/index.css` and Tremor classes. | PASS |
| VI. Tested Pipeline, Gated Deploys | pytest module per stage; CI `deploy` needs `build`, which needs `test`. | PASS |
| VII. Build Only What the Spec Asks | No player data, charts, search, or frontend test framework; only the elements in FR-010. | PASS |

**Post-design re-check (after Phase 1)**: PASS. The data model, contract, and quickstart
introduce no server, no frontend computation, and no features beyond the spec.

## Project Structure

### Documentation (this feature)

```text
specs/001-game-moment-scoreboard/
├── plan.md              # This file
├── research.md          # Phase 0 output
├── data-model.md        # Phase 1 output
├── quickstart.md        # Phase 1 output
├── contracts/
│   └── data-contract.md # Draft of docs/data-contract.md
├── checklists/
│   └── requirements.md  # Spec quality checklist (from /speckit-specify)
└── tasks.md             # Phase 2 output (/speckit-tasks, not created here)
```

### Source Code (repository root)

```text
scripts/
└── fetch_sample_data.py      # Local only: nba_api LeagueGameFinder + PlayByPlayV3 → data/raw/

data/
└── raw/                      # Committed raw CSVs
    ├── games.csv
    └── playbyplay_<GAME_ID>.csv   (× 5)

pipeline/
├── __init__.py
├── ingest.py                 # Read games.csv + playbyplay_*.csv from raw_dir
├── validate.py               # Raw checks (research R6); raises ValidationError
├── standardise.py            # Raw → Game / Team / Event records
├── game_state.py             # GameState, update(state, event), build_snapshots(events)
├── export.py                 # Write games.json + games/<id>.json with schema_version
└── run.py                    # `python -m pipeline.run [--raw-dir] [--out-dir]`

tests/
├── fixtures/                 # Small hand-written raw CSVs (OT, and-one, missing period events)
├── test_ingest.py
├── test_validate.py
├── test_standardise.py
├── test_game_state.py
├── test_export.py
└── test_run.py               # End-to-end on fixtures + committed data/raw yields 5 games

docs/
└── data-contract.md          # Canonical contract (Principle III)

app/
├── index.html
├── package.json
├── vite.config.ts            # base: '/nba-dashboard/', React + @tailwindcss/vite plugins
├── tsconfig.json
├── public/
│   └── data/                 # Generated by the pipeline; gitignored
└── src/
    ├── main.tsx
    ├── App.tsx               # Selection state, loading and error handling
    ├── index.css             # Tailwind import + @theme (frontend-design styling)
    ├── data.ts               # Contract types + fetch helpers using import.meta.env.BASE_URL
    ├── format.ts             # Game and moment label formatting
    ├── Scoreboard.tsx        # Large away/home score display inside a Tremor Card
    ├── components/           # Tremor Raw: Card.tsx, Select.tsx
    └── lib/utils.ts          # Tremor Raw helpers (cx, focusRing, ...)

.github/workflows/ci.yml      # test → build → deploy (deploy on push to main only)
requirements.txt              # pandas, pytest (pinned)
pyproject.toml                # pytest config (testpaths, pythonpath)
.gitignore                    # + app/public/data/
```

**Structure Decision**: Two top-level code areas with a file contract between them: `pipeline/`
(Python, tested with `tests/`) produces JSON, and `app/` (static frontend) consumes it. `scripts/`
holds the standalone fetch script outside the pipeline, as Principle II requires. There is no
backend directory because the constitution forbids server code.

## Complexity Tracking

No constitution violations; nothing to justify.
