"""Shared fixtures for pipeline tests.

tests/fixtures/raw/ holds two hand-written games:
  0029900001  CHI @ MIA, 2025-01-02, regulation. Includes an and-one at Q1 10:05, a basket with
              0.4 s left in Q1, a 2nd period with no end action, and a score correction in Q2.
              Final MIA 8, CHI 6.
  0029900002  DEN @ PHI, 2025-01-01, one overtime. Final PHI 4, DEN 7.
"""

import shutil
from pathlib import Path

import pytest

FIXTURE_RAW_DIR = Path(__file__).parent / "fixtures" / "raw"
REGULATION_GAME = "0029900001"
OVERTIME_GAME = "0029900002"


@pytest.fixture
def fixture_raw_dir() -> Path:
    return FIXTURE_RAW_DIR


@pytest.fixture
def raw_copy(tmp_path: Path) -> Path:
    """A writable copy of the fixture raw dir, for tests that break one thing."""
    target = tmp_path / "raw"
    shutil.copytree(FIXTURE_RAW_DIR, target)
    return target
