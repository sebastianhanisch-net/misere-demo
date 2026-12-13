"""Randfälle: kleinste und größte Reglerwerte, leere Positionen, Nenner 0, Kayles mit einem Pin, Partie ohne Steine."""

import pytest

import mis_algorithm as A
import mis_constants as C
import mis_evaluation as E


def test_k1_m1_kleinste_instanz(wahr):
    wn, wm = wahr(1, 1)
    assert wn == {(): False, (1,): True} and wm == {(): True, (1,): False}
    e = A.erster_zug(1, 1, wm)
    assert (e.nenner_positionen, e.nenner_ordnet, e.falsch_positionen, e.falsch_ordnet) == (0, 0, 0, 0)


def test_erster_zug_bei_nenner_null_hat_keinen_anteil(wahr):
    for k in range(1, 7):
        e = A.erster_zug(k, 1, wahr(k, 1)[1])
        assert e.nenner_positionen == 0 == e.nenner_ordnet
        kind, text = E.verdict_erster_zug(e, C.MASSE[0])
        assert "keine Misère-Gewinnstellung mit Nim-Summe ≠ 0" in text and "%" not in text.split("Prüf")[0]


def test_fmt_pct_ohne_nenner_stuerzt_nicht_ab():
    assert E.fmt_pct(0, 0)           # eine Darstellung, kein ZeroDivisionError
    assert E.fmt_pct(1, 3) == "33,3 %" and E.fmt_pct(1, 1) == "100,0 %" and E.fmt_pct(0, 5) == "0,0 %"


def test_fmt_int_mit_geschuetztem_leerzeichen_als_tausendertrenner():
    assert E.fmt_int(75582) == "75 582" and E.fmt_int(999) == "999" and E.fmt_int(1000) == "1 000"


def test_leere_und_einzelne_position_in_beiden_regeln():
    memos = A.neue_memos()
    assert A.ausgang("Nim", (), False, memos) is False and A.ausgang("Nim", (), True, memos) is True
    assert A.ausgang("Kayles", (), False, memos) is False and A.ausgang("Kayles", (), True, memos) is True
    assert A.ausgang("Kayles", (1,), False, memos) is True and A.ausgang("Kayles", (1,), True, memos) is False


def test_nim_und_kayles_teilen_keinen_zwischenspeicher():
    """Dieselbe Zahlenfolge (4) hat als Nim-Haufen und als Kayles-Reihe verschiedenen Misère-Ausgang; beide dürfen sich nicht beeinflussen (Fehler der ersten Fassung)."""
    memos = A.neue_memos()
    nim = A.ausgang("Nim", (4,), True, memos)
    kay = A.ausgang("Kayles", (4,), True, memos)
    memos2 = A.neue_memos()
    assert A.ausgang("Kayles", (4,), True, memos2) == kay and A.ausgang("Nim", (4,), True, memos2) == nim
    assert nim is True and kay is False


def test_kayles_t1_und_t2(kayles_wahr):
    wn, wm = kayles_wahr(1)
    assert set(wn) == {(), (1,)}
    wn, wm = kayles_wahr(2)
    assert set(wn) == {(), (1,), (2,), (1, 1)}
    assert wm[(2,)] is True and wm[(1, 1)] is True and wn[(1, 1)] is False


def test_kayles_obergrenze_t30_zaehlt_28629_positionen_mit_der_leeren(kayles_wahr):
    wn, wm = kayles_wahr(30)
    assert len(wn) == len(wm) == 28629


def test_partie_auf_leerem_brett_gewinnt_a():
    p = A.spiele_partie((), A.STRATEGIEN_A[0], A.GEGNER_B[0], 0)
    assert p.protokoll == () and p.sieger == "A" and p.start_gewinnt_a is True


def test_partie_ein_stein_a_muss_nehmen_und_verliert():
    p = A.spiele_partie((1,), A.STRATEGIEN_A[0], A.GEGNER_B[0], 0)
    assert p.sieger == "B" and len(p.protokoll) == 1 and p.start_gewinnt_a is False and p.protokoll[0].fehler is False


@pytest.mark.parametrize("start", [(1, 1, 1, 1), (1, 1), (2, 2), (1, 2, 3), (11, 11, 11, 11, 11)])
def test_partie_endet_und_hat_hoechstens_so_viele_zuege_wie_steine(start):
    for gegner in C.GEGNER_B:
        p = A.spiele_partie(start, C.STRATEGIEN_A[0], gegner, 3)
        assert 1 <= len(p.protokoll) <= sum(start)
        assert A.norm(p.protokoll[-1].nach) == () and p.sieger == ("B" if len(p.protokoll) % 2 == 1 else "A")


def test_zufaelliger_gegner_haengt_nur_am_zufalls_seed():
    a = A.spiele_partie((3, 4, 5, 6), C.STRATEGIEN_A[1], C.GEGNER_B[1], 7)
    assert a == A.spiele_partie((3, 4, 5, 6), C.STRATEGIEN_A[1], C.GEGNER_B[1], 7)
    verlaeufe = {tuple(z.nach for z in A.spiele_partie((3, 4, 5, 6), C.STRATEGIEN_A[1], C.GEGNER_B[1], s).protokoll) for s in range(20)}
    assert len(verlaeufe) > 1
    richtig = {tuple(z.nach for z in A.spiele_partie((3, 4, 5, 6), C.STRATEGIEN_A[1], C.GEGNER_B[0], s).protokoll) for s in range(20)}
    assert len(richtig) == 1          # der richtige Gegner kennt keinen Zufall


def test_alle_regler_extremwerte_der_bausteine_laufen_durch():
    wn, wm = A.loese_nim(C.K_MAX, 1)
    assert len(wn) == 9 and A.regelfehler(A.regel_misere_P, wm) == []
    wn, wm = A.loese_nim(1, C.M_MAX)
    assert len(wn) == 12 and A.regelfehler(A.regel_misere_P, wm) == []
    wn, wm = A.loese_nim(C.K_MAX, C.M_MAX)
    assert len(wn) == 75582 and A.regelfehler(A.regel_misere_P, wm) == [] and A.regelfehler(A.regel_normal_P, wn) == []
