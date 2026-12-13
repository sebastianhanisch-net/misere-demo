"""Kern gegen Handrechnung (DEMO-PLAYBOOK §1b): jede Einheit an einer Mini-Instanz, deren Ausgang von Hand begründet ist.
N = der Zugberechtigte gewinnt, P = er verliert; Normalspiel: wer nicht ziehen kann, verliert; Misère: wer nicht ziehen kann, gewinnt."""

from math import comb

import pytest

import mis_algorithm as A
from helpers import partitionen_zahl_euler

# (Position, Normalspiel, Misère), Begründung je Zeile
HAND = [
    ((), False, True),             # leer: Normal: nicht ziehen können = verlieren; Misère: = gewinnen (der Vorgänger nahm den letzten Stein)
    ((1,), True, False),           # ein Stein: Normal nehmen und gewinnen; Misère zwangsweise den letzten nehmen
    ((2,), True, True),            # Normal: beide nehmen; Misère: einen nehmen, der Gegner muss den letzten nehmen
    ((3,), True, True),
    ((1, 1), False, True),         # Normal: nach meinem Zug (1) nimmt der Gegner den letzten; Misère: ich nehme einen, (1) zwingt den Gegner
    ((1, 1, 1), True, False),      # alle ≤ 1: Normal gerade Zahl = P, Misère ungerade Zahl = P
    ((1, 2), True, True),          # Normal: auf (1,1); Misère: Haufen 2 ganz weg, (1) zwingt den Gegner
    ((2, 2), False, False),        # beide Regeln: jede Antwort des Gegners spiegelt (symmetrisch)
    ((2, 3), True, True),
    ((1, 1, 2), True, True),       # Normal: Haufen 2 weg -> (1,1) P; Misère: Haufen 2 auf 1 -> (1,1,1) P
    ((1, 2, 3), False, False),     # Nim-Summe 0 und ein Haufen ≥ 2: in beiden Regeln P
    ((1, 3, 5, 7), False, False),  # Marienbad: Nim-Summe 0, beide Regeln P
]


@pytest.mark.parametrize("pos,normal,misere", HAND)
def test_handwerte_beider_regeln(pos, normal, misere, wahr):
    wn, wm = wahr(max(len(pos), 1), 7)
    assert wn[pos] is normal and wm[pos] is misere


@pytest.mark.parametrize("pos,normal,misere", HAND)
def test_handwerte_auch_von_der_einzelposition_aus(pos, normal, misere):
    assert A.gewinnt(pos, False, A.optionen_nim, {}) is normal
    assert A.gewinnt(pos, True, A.optionen_nim, {}) is misere


def test_bausteine_nim():
    assert A.norm((3, 0, 1, 0)) == (1, 3)
    assert A.xor_alle((1, 2, 3)) == 0 and A.xor_alle((1, 3, 5, 7)) == 0 and A.xor_alle((2, 3)) == 1
    assert A.groesse_g((1, 2, 2, 0)) == 2 and A.einser_c((1, 2, 2, 1)) == 2
    assert A.groesse_g(()) == 0 and A.einser_c(()) == 0


def test_optionen_nim_von_hand():
    assert A.optionen_nim(()) == []
    assert A.optionen_nim((1, 1)) == [(1,)]          # beide Züge geben dieselbe Position
    assert A.optionen_nim((2, 2)) == [(1, 2), (2,)]  # (2,2) -> (1,2) oder (0,2) = (2)
    assert A.optionen_nim((3,)) == [(), (1,), (2,)]


def test_optionen_kayles_von_hand():
    assert A.kayles_optionen(()) == []
    assert A.kayles_optionen((1,)) == [()]
    assert A.kayles_optionen((2,)) == [(), (1,)]
    assert A.kayles_optionen((3,)) == [(1,), (1, 1), (2,)]          # 1 Pin: (0,2) oder (1,1); 2 Pins: (0,1)
    assert A.kayles_optionen((1, 1)) == [(1,)]                      # zwei getrennte Reihen: kein Zug über beide
    assert A.kayles_optionen((4,)) == [(1, 1), (1, 2), (2,), (3,)]  # 1 Pin: (0,3), (1,2); 2 Pins: n - 2 = 2 gibt (0,2) und (1,1)


def test_gewicht_zaehlt_die_geordneten_tupel():
    assert A.gewicht((1, 2), 3) == 6        # {0,1,2}: 3! Anordnungen
    assert A.gewicht((2, 2), 3) == 3        # {0,2,2}: 3 Anordnungen
    assert A.gewicht((), 4) == 1
    assert A.gewicht((1, 1, 1), 3) == 1
    for k, m in ((2, 3), (3, 4), (4, 2)):
        assert sum(A.gewicht(p, k) for p in A.positionen_nim(k, m)) == (m + 1) ** k


@pytest.mark.parametrize("k,m", [(1, 1), (1, 7), (2, 7), (3, 7), (4, 7), (5, 11), (6, 7)])
def test_positionszahl_ist_ein_binomialkoeffizient(k, m, wahr):
    wn, wm = wahr(k, m)
    assert len(wn) == len(wm) == comb(m + k, k)


def test_zerlegungszahlen():
    assert [len(list(A.partitionen(n))) for n in range(0, 8)] == [1, 1, 2, 3, 5, 7, 11, 15]
    p = partitionen_zahl_euler(30)
    assert p[10] == 42 and p[26] == 2436 and p[30] == 5604
    assert len(A.positionen_kayles(30)) == sum(p[: 31]) == 28629


def test_kayles_einzelreihen_misere_p_nur_bei_1_4_9_12_20(kayles_wahr):
    wn, wm = kayles_wahr(20)
    assert [n for n in range(1, 21) if not wm[(n,)]] == [1, 4, 9, 12, 20]
    assert all(wn[(n,)] for n in range(1, 21))   # Normalspiel: jede Einzelreihe ist N (Symmetrie)


def test_kayles_reihe_acht_von_hand(kayles_wahr):
    wn, wm = kayles_wahr(8)
    assert sorted(q for q in A.kayles_optionen((8,)) if not wm[q]) == [(1, 5), (3, 3)]
    assert sorted(q for q in A.kayles_optionen((8,)) if not wn[q]) == [(3, 3)]
    assert all(wm[q] for q in A.kayles_optionen((4,))) and wm[(4,)] is False   # Reihe 4 ist Misère-P, jede Option N


def test_erster_zug_k3_m7_von_hand(wahr):
    e = A.erster_zug(3, 7, wahr(3, 7)[1])
    assert (e.falsch_ordnet, e.nenner_ordnet) == (3 * 6 * 2 ** 2, 8 ** 3 - 8 ** 2 - 2 ** 2) == (72, 444)
    assert (e.falsch_positionen, e.nenner_positionen) == (18, 103)
    assert e.ausnahmen == 0 and e.gemischt == 0


def test_erster_zug_gegenfall_k1_immer_falsch(wahr):
    e = A.erster_zug(1, 7, wahr(1, 7)[1])
    assert e.falsch_ordnet == e.nenner_ordnet == 6   # (2) bis (7): der Normalzug leert den Haufen, das ist in Misère falsch


def test_erster_zug_ohne_nenner_bei_m1(wahr):
    e = A.erster_zug(4, 1, wahr(4, 1)[1])
    assert e.nenner_positionen == e.nenner_ordnet == 0 and e.falsch_positionen == 0   # bei lauter Einsern gibt es kein Nim-Summe ≠ 0 mit Misère-Gewinn


def test_partie_klassen_k3_m7(wahr):
    zeilen = A.partie_klassen(wahr(3, 7)[1])
    assert [(z.anzahl, z.a_verliert_jede_linie, z.a_gewinnt_jede_linie, z.gemischt) for z in zeilen] == [(2, 0, 2, 0), (18, 18, 0, 0), (85, 85, 0, 0)]


def test_partie_klassen_k5_m11_drei_vier_tausend(wahr):
    zeilen = A.partie_klassen(wahr(5, 11)[1])
    assert [z.anzahl for z in zeilen] == [3, 50, 4031]


def test_normalzuege_von_hand():
    assert A.normalzuege((1, 2, 2)) == [(2, 2)]              # einziger Normalzug von (1,2,2)
    assert A.normalzuege((2, 2)) == [(1, 2), (2,)]            # Nim-Summe 0: jeder Zug ist erlaubt
    assert A.normalzuege((1, 2)) == [(1, 1)]
    assert A.normalzuege((3,)) == [()]
