"""Gemeinsame Fixtures: die Wahrheitstabellen (Rückwärtsinduktion), einmal je Testlauf gerechnet (DEMO-PLAYBOOK §1b)."""

import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

import mis_algorithm as A  # noqa: E402


@pytest.fixture(scope="session")
def wahr():
    """``wahr(k, m)`` gibt (Normalspiel, Misère) der Nim-Instanz zurück: Wörterbuch Position -> Zugberechtigter gewinnt."""
    cache = {}

    def holen(k, m):
        if (k, m) not in cache:
            cache[(k, m)] = A.loese_nim(k, m)
        return cache[(k, m)]

    return holen


@pytest.fixture(scope="session")
def kayles_wahr():
    """``kayles_wahr(T)`` gibt (Normalspiel, Misère) aller Kayles-Positionen mit höchstens T Pins zurück."""
    cache = {}

    def holen(pins_max):
        if pins_max not in cache:
            cache[pins_max] = A.loese_kayles(pins_max)
        return cache[pins_max]

    return holen
