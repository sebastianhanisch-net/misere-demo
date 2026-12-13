"""Zweigtest (DEMO-PLAYBOOK §4): jede absichtlich falsche Variante weicht irgendwo ab, und die richtige nirgends.
Gilt für die Regeln, die Strategien von A, die Gegner von B und die Zähleinheiten."""

import pytest

import mis_algorithm as A
import mis_constants as C
from helpers import loese_retro


def test_jede_falsche_regel_weicht_ab_die_richtige_nicht(wahr):
    wm = wahr(4, 7)[1]
    fehler = {name: len(A.regelfehler(A.REGELN[name], wm)) for name in C.REGEL_NAMEN}
    assert fehler[C.REGEL_NAMEN[0]] == 0
    assert all(fehler[name] > 0 for name in C.REGEL_NAMEN[1:])
    assert fehler[C.REGEL_NAMEN[1]] == 5 and fehler[C.REGEL_NAMEN[2]] == 1 and fehler[C.REGEL_NAMEN[3]] == 6 * 2


def test_regelnamen_der_app_sind_die_schluessel_des_kerns():
    assert set(C.REGEL_NAMEN) == set(A.REGELN)


def test_die_drei_falschen_regeln_weichen_an_verschiedenen_positionen_ab(wahr):
    wm = wahr(4, 7)[1]
    mengen = [set(A.regelfehler(A.REGELN[n], wm)) for n in C.REGEL_NAMEN[1:]]
    assert mengen[0] != mengen[1] and mengen[0] != mengen[2] and mengen[1] != mengen[2]
    assert mengen[1] == {()} and (1, 1) in mengen[0] and (2, 2, 3, 3) not in mengen[0]


def test_die_im_plan_genannte_gespiegelte_paritaet_ist_dieselbe_funktion_wie_die_normalregel(wahr):
    """Grund für den Ersatz durch „Leeres Brett vergessen“: Bei g = 0 ist die Nim-Summe c mod 2, also fällt „(g = 0 und c gerade) oder (g ≥ 1 und Nim-Summe 0)“
    mit der Normalregel zusammen (aufgezählt für alle Positionen von k = 1 bis 5, m = 7)."""
    def gespiegelt(p):
        return A.einser_c(p) % 2 == 0 if A.groesse_g(p) == 0 else A.xor_alle(p) == 0

    for k in range(1, 6):
        assert all(gespiegelt(p) == A.regel_normal_P(p) for p in wahr(k, 7)[0])


@pytest.mark.parametrize("k,m", [(1, 3), (1, 7), (2, 1), (8, 1)])
def test_die_zu_fruehe_umschaltung_ist_ohne_wirkung_bei_k1_oder_m1_und_sonst_nicht(k, m, wahr):
    wm = wahr(k, m)[1]
    n = len(A.regelfehler(A.REGELN[C.REGEL_NAMEN[3]], wm))
    assert n == (m - 1) * (k // 2)
    assert (n == 0) == (k == 1 or m == 1)


def test_strategien_und_gegner_geben_verschiedene_partien():
    start = (2, 3, 4)
    protokolle = {(sa, gb): tuple(z.nach for z in A.spiele_partie(start, sa, gb, 4).protokoll) for sa in C.STRATEGIEN_A for gb in C.GEGNER_B}
    assert len(set(protokolle.values())) >= 4


def test_normalstrategie_und_richtige_strategie_weichen_beim_ersten_zug_ab_wo_der_normalzug_falsch_ist():
    """(2,1,1): der Normalzug leert den großen Haufen; der richtige Zug führt auf (1,1,1)."""
    n = A.spiele_partie((2, 1, 1), C.STRATEGIEN_A[0], C.GEGNER_B[0], 0)
    r = A.spiele_partie((2, 1, 1), C.STRATEGIEN_A[1], C.GEGNER_B[0], 0)
    assert A.norm(n.protokoll[0].nach) == (1, 1) and n.protokoll[0].fehler and n.sieger == "B"
    assert A.norm(r.protokoll[0].nach) == (1, 1, 1) and not r.protokoll[0].fehler and r.sieger == "A"


def test_gegner_immer_groesster_haufen_wird_von_der_normalstrategie_nicht_geschlagen_wo_a_verliert(wahr):
    """Auch ein dummer Gegner ändert das Linienergebnis nicht: in (1,2,2) gewinnt B, wenn B richtig zieht; der Gegner „größter Haufen“ ist kein richtiger Gegner (er kann A gewinnen lassen)."""
    siegerliste = {gb: A.spiele_partie((1, 2, 2), C.STRATEGIEN_A[0], gb, 2).sieger for gb in C.GEGNER_B}
    assert siegerliste[C.GEGNER_B[0]] == "B"
    assert set(siegerliste.values()) <= {"A", "B"}


def test_linienaufzaehlung_unterscheidet_die_drei_klassen_ohne_gemischten_fall():
    """A mit Normalstrategie, B beliebig: g = 0 gewinnt A in jeder Linie, g ≥ 1 verliert A in jeder Linie (aufgezählt, jeweils ein Vertreter)."""
    assert A.a_ergebnis((1, 1), True, {}) == (True, True)        # g = 0, c gerade
    assert A.a_ergebnis((1, 2, 2), True, {}) == (False, False)   # g = 2
    assert A.a_ergebnis((2, 1, 1), True, {}) == (False, False)   # g = 1


def test_beide_zaehleinheiten_unterscheiden_sich(wahr):
    e = A.erster_zug(3, 7, wahr(3, 7)[1])
    assert (e.falsch_ordnet, e.nenner_ordnet) != (e.falsch_positionen, e.nenner_positionen)
    assert e.falsch_ordnet / e.nenner_ordnet != e.falsch_positionen / e.nenner_positionen


def test_wahrheit_hat_keinen_stillen_zweig_ohne_wirkung(wahr):
    """Würde die Misère-Regel gar nicht umschalten, wären beide Tabellen gleich; sie unterscheiden sich in genau k + 1 Positionen."""
    wn, wm = wahr(3, 7)
    assert sum(1 for p in wn if wn[p] != wm[p]) == 4
    assert loese_retro(3, 7, True) != loese_retro(3, 7, False)
