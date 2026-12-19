import json

import pytest

from pipeline import ingest
from pipeline.export import SCHEMA_VERSION, export, format_clock
from pipeline.game_state import build_snapshots
from pipeline.standardise import standardise
from tests.conftest import OVERTIME_GAME, REGULATION_GAME


@pytest.fixture
def out_dir(fixture_raw_dir, tmp_path):
    games = [(game, build_snapshots(events)) for game, events in standardise(ingest.load(fixture_raw_dir))]
    target = tmp_path / "out"
    export(games, target)
    return target


def read(path):
    return json.loads(path.read_text(encoding="utf-8"))


@pytest.mark.parametrize(
    ("seconds", "clock"), [(720, "12:00"), (522, "08:42"), (300, "05:00"), (6, "00:06"), (0, "00:00")]
)
def test_format_clock(seconds, clock):
    assert format_clock(seconds) == clock


def test_schema_version():
    assert SCHEMA_VERSION == "1.0.0"


def test_games_index(out_dir):
    index = read(out_dir / "games.json")

    assert index["schema_version"] == "1.0.0"
    # Ordered by date: the overtime game (2025-01-01) comes before the regulation game.
    assert index["games"] == [
        {
            "game_id": OVERTIME_GAME,
            "date": "2025-01-01",
            "home": {"team_id": 1610612755, "abbreviation": "PHI"},
            "away": {"team_id": 1610612743, "abbreviation": "DEN"},
        },
        {
            "game_id": REGULATION_GAME,
            "date": "2025-01-02",
            "home": {"team_id": 1610612748, "abbreviation": "MIA"},
            "away": {"team_id": 1610612741, "abbreviation": "CHI"},
        },
    ]


def test_game_file(out_dir):
    document = read(out_dir / "games" / f"{REGULATION_GAME}.json")

    assert set(document) == {"schema_version", "game_id", "snapshots"}
    assert document["schema_version"] == "1.0.0"
    assert document["game_id"] == REGULATION_GAME
    assert document["snapshots"][0] == {
        "period": 1,
        "clock": "12:00",
        "seconds_elapsed": 0,
        "home_score": 0,
        "away_score": 0,
    }
    assert document["snapshots"][3]["clock"] == "00:01"
    assert document["snapshots"][-1] == {
        "period": 4,
        "clock": "00:00",
        "seconds_elapsed": 2880,
        "home_score": 8,
        "away_score": 6,
    }


def test_snapshot_field_types(out_dir):
    document = read(out_dir / "games" / f"{OVERTIME_GAME}.json")

    for snapshot in document["snapshots"]:
        assert isinstance(snapshot["period"], int)
        assert isinstance(snapshot["clock"], str)
        assert isinstance(snapshot["seconds_elapsed"], int)
        assert isinstance(snapshot["home_score"], int)
        assert isinstance(snapshot["away_score"], int)


def test_stale_game_files_are_removed(fixture_raw_dir, tmp_path):
    target = tmp_path / "out"
    (target / "games").mkdir(parents=True)
    stale = target / "games" / "0000000000.json"
    stale.write_text("{}")

    games = [(game, build_snapshots(events)) for game, events in standardise(ingest.load(fixture_raw_dir))]
    export(games, target)

    assert not stale.exists()
    assert sorted(p.name for p in (target / "games").iterdir()) == sorted(
        [f"{OVERTIME_GAME}.json", f"{REGULATION_GAME}.json"]
    )
