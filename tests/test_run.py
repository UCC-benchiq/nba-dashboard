import json
from pathlib import Path

import pytest

from pipeline import run
from tests.conftest import OVERTIME_GAME, REGULATION_GAME

COMMITTED_RAW_DIR = Path(__file__).resolve().parent.parent / "data" / "raw"


def read(path):
    return json.loads(path.read_text(encoding="utf-8"))


def assert_snapshot_invariants(document):
    snaps = document["snapshots"]
    assert (snaps[0]["period"], snaps[0]["clock"], snaps[0]["home_score"], snaps[0]["away_score"]) == (
        1,
        "12:00",
        0,
        0,
    )
    assert snaps[-1]["clock"] == "00:00"
    elapsed = [s["seconds_elapsed"] for s in snaps]
    assert elapsed == sorted(elapsed)
    keys = [(s["period"], s["clock"]) for s in snaps]
    assert len(keys) == len(set(keys))


def test_defaults():
    assert run.DEFAULT_RAW_DIR == Path("data/raw")
    assert run.DEFAULT_OUT_DIR == Path("app/public/data")


def test_end_to_end_on_fixtures(fixture_raw_dir, tmp_path):
    out_dir = tmp_path / "out"

    exit_code = run.main(["--raw-dir", str(fixture_raw_dir), "--out-dir", str(out_dir)])

    assert exit_code == 0
    index = read(out_dir / "games.json")
    assert [g["game_id"] for g in index["games"]] == [OVERTIME_GAME, REGULATION_GAME]
    for game_id in (OVERTIME_GAME, REGULATION_GAME):
        assert_snapshot_invariants(read(out_dir / "games" / f"{game_id}.json"))


def test_invalid_raw_dir_exits_non_zero_with_message(raw_copy, tmp_path, capsys):
    games_csv = raw_copy / "games.csv"
    games_csv.write_text(games_csv.read_text().replace("MIA vs. CHI,W,240,8", "MIA vs. CHI,W,240,9"))

    exit_code = run.main(["--raw-dir", str(raw_copy), "--out-dir", str(tmp_path / "out")])

    assert exit_code == 1
    assert "final score" in capsys.readouterr().err
    assert not (tmp_path / "out" / "games.json").exists()


def test_missing_raw_dir_exits_non_zero(tmp_path, capsys):
    exit_code = run.main(["--raw-dir", str(tmp_path / "nope"), "--out-dir", str(tmp_path / "out")])

    assert exit_code == 1
    assert "raw data directory" in capsys.readouterr().err


def test_committed_raw_data_yields_five_valid_games(tmp_path):
    out_dir = tmp_path / "out"

    exit_code = run.main(["--raw-dir", str(COMMITTED_RAW_DIR), "--out-dir", str(out_dir)])

    assert exit_code == 0
    index = read(out_dir / "games.json")
    assert len(index["games"]) == 5
    dates = [g["date"] for g in index["games"]]
    assert dates == sorted(dates)
    periods = []
    for entry in index["games"]:
        document = read(out_dir / "games" / f"{entry['game_id']}.json")
        assert_snapshot_invariants(document)
        periods.append(max(s["period"] for s in document["snapshots"]))
    assert max(periods) >= 5, "expected at least one overtime game"
