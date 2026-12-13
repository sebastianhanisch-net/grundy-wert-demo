"""Gemeinsame Fixtures: die Mini-Instanzen, an denen jede Einheit von Hand geprüft wird (DEMO-PLAYBOOK §1b)."""

import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
sys.setrecursionlimit(20000)

import gru_core as K  # noqa: E402


@pytest.fixture
def wahrheit():
    """Frische Rückwärtsinduktions-Tabelle (kein Zustand zwischen den Tests)."""
    return K.Wahrheit()


@pytest.fixture(scope="session")
def grundy():
    """Grundy-Werte der Kayles-Reihen 0..60 (mex und XOR, zweites Verfahren; die Wahrheit prüft sie in tests/test_oracle_grundy.py)."""
    return K.grundy_tabelle("K", 60)
