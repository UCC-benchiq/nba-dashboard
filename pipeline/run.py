"""Run the whole pipeline: ingest -> validate -> standardise -> game_state -> export.

    python -m pipeline.run [--raw-dir data/raw] [--out-dir app/public/data]
"""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

from pipeline import ingest
from pipeline.export import export
from pipeline.game_state import build_snapshots
from pipeline.standardise import standardise
from pipeline.validate import ValidationError, validate

DEFAULT_RAW_DIR = ingest.DEFAULT_RAW_DIR
DEFAULT_OUT_DIR = Path("app/public/data")


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Build BenchIQ dashboard data from raw CSVs.")
    parser.add_argument("--raw-dir", type=Path, default=DEFAULT_RAW_DIR)
    parser.add_argument("--out-dir", type=Path, default=DEFAULT_OUT_DIR)
    args = parser.parse_args(argv)

    try:
        raw = ingest.load(args.raw_dir)
        validate(raw)
    except (FileNotFoundError, ValidationError) as error:
        print(f"Pipeline failed: {error}", file=sys.stderr)
        return 1

    games = [(game, build_snapshots(events)) for game, events in standardise(raw)]
    export(games, args.out_dir)

    for game, snapshots in sorted(games, key=lambda pair: (pair[0].date, pair[0].game_id)):
        last = snapshots[-1]
        print(
            f"{game.game_id}  {game.away.abbreviation} @ {game.home.abbreviation}, {game.date}  "
            f"{len(snapshots)} moments, final {last.away_score}-{last.home_score}"
        )
    print(f"Wrote {len(games)} games to {args.out_dir}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
