"""mis_rng.py ist eine eigene, unveränderte Kopie der Vorlage SplitMix64 (Zufalls-Seed-Politik, DEMO-PLAYBOOK §3).
Drei Prüfungen: gespeicherter Hash der Datei, Gleichheit mit der Vorlage im Website-Repo (nur wenn dort vorhanden), bekannte Referenzwerte."""

import hashlib
from pathlib import Path

import pytest

import mis_rng

WURZEL = Path(__file__).resolve().parent.parent
HASH_QUELLE = "d69b2b2fd67c1234cc0d79249676a662a2189d02803eea7d2edfb04b7a505a3f"
VORLAGE = WURZEL.parent / "sebastianhanisch-website" / "tools" / "templates" / "rng_splitmix64_exact.py"


def test_kopie_ist_unveraendert_gegen_gespeicherten_hash():
    assert hashlib.sha256((WURZEL / "mis_rng.py").read_bytes()).hexdigest() == HASH_QUELLE


@pytest.mark.skipif(not VORLAGE.exists(), reason="Vorlage liegt nur im Projektordner, nicht im einzelnen Repo (CI)")
def test_kopie_gleich_der_vorlage():
    assert (WURZEL / "mis_rng.py").read_bytes() == VORLAGE.read_bytes()


def test_erste_werte_sind_festgelegt_und_vom_seed_abhaengig():
    a = [mis_rng.SplitMix64(35).next_u64() for _ in range(1)]
    r1, r2 = mis_rng.SplitMix64(35), mis_rng.SplitMix64(35)
    assert [r1.next_u64() for _ in range(5)] == [r2.next_u64() for _ in range(5)]
    assert a[0] != mis_rng.SplitMix64(36).next_u64()
    assert mis_rng.SplitMix64(0).next_u64() == 0xE220A8397B1DCDAF    # veröffentlichter Referenzwert von SplitMix64 mit Seed 0
