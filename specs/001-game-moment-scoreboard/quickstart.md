# Quickstart: Game Moment Scoreboard (POC)

How to run and check the feature end to end. Field definitions are in
[contracts/data-contract.md](./contracts/data-contract.md); pipeline rules are in
[data-model.md](./data-model.md).

## Prerequisites

- Conda env `nba` with Python 3.11, pandas, pytest (and nba_api, only for refreshing sample
  data). Path: `C:\Users\digha\anaconda3\envs\nba\python.exe`.
- Node.js 20+ and npm.

All commands run from the repository root unless stated.

## 1. (Optional) Refresh the raw sample data

Only needed to regenerate `data/raw/`; the CSVs are committed. Needs internet access.

```powershell
C:\Users\digha\anaconda3\envs\nba\python.exe scripts/fetch_sample_data.py
```

**Expect**: `data/raw/games.csv` with 10 rows (5 games × 2 teams) and 5
`data/raw/playbyplay_<GAME_ID>.csv` files, at least one game with overtime.

## 2. Run the pipeline tests

```powershell
C:\Users\digha\anaconda3\envs\nba\python.exe -m pytest
```

**Expect**: all tests pass, including one test file per stage (ingest, validate, standardise,
game_state, export, run) and the check that the committed raw data yields 5 games.

## 3. Run the pipeline

```powershell
C:\Users\digha\anaconda3\envs\nba\python.exe -m pipeline.run
```

**Expect**: `app/public/data/games.json` listing 5 games by date, and 5 files in
`app/public/data/games/`. Each file's first snapshot is period 1 `12:00` 0–0 and its last
snapshot is `00:00` with the game's final score.

## 4. Run the dashboard locally

```powershell
cd app
npm ci
npm run dev
```

Open the URL Vite prints (it includes `/nba-dashboard/`).

**Check against the spec**:

1. The page shows only a game dropdown, a moment dropdown, and a large scoreboard (FR-010).
2. The earliest game is selected, its first moment `Q1 12:00` is selected, and the scoreboard
   shows 0–0 (FR-008).
3. The game dropdown lists 5 games labelled like `BOS @ LAL, 2025-01-15`, oldest first (FR-001).
4. Pick a moment such as `Q3 08:42`: the scoreboard shows away team and score on the left, home
   on the right, matching that snapshot in `app/public/data/games/<id>.json` (FR-004, FR-005).
5. Pick the overtime game: moments after `Q4 00:00` are labelled `OT1 ...` (edge case).
6. Switch games: the moment resets to `Q1 12:00` and the scoreboard shows the new teams at 0–0
   (FR-007).
7. Stand about 3 m from the laptop screen: both scores are readable (SC-002).
8. Temporarily rename `app/public/data/games.json` and reload: a plain error message appears
   instead of a blank page (edge case). Restore the file afterwards.

## 5. Production build

```powershell
cd app
npm run build
npm run preview
```

**Expect**: the build succeeds with no type errors, and the preview at `/nba-dashboard/` behaves
as in step 4.

## 6. CI and deployment

- Open a pull request: the workflow runs tests and the build only; nothing is deployed.
- Merge or push to `main`: tests, pipeline, build, then deployment to GitHub Pages at
  `https://<github-user>.github.io/nba-dashboard/`.
- One-time setup: repo Settings → Pages → Source = "GitHub Actions".
