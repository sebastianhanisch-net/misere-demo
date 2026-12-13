"""Eingaben lesen: Haufenlisten, Zufallsstellung, Summengrenzen (Kanten und Fehlertexte)."""

import pytest

import mis_algorithm as A
import mis_constants as C
import mis_scenario as S


@pytest.mark.parametrize("text,erwartet", [
    ("1,2,2", (1, 2, 2)), ("(1 2 2)", (1, 2, 2)), ("1; 2; 2", (1, 2, 2)), ("  3 ", (3,)), ("0,0,4", (4,)), ("", ()), ("0", ()), ("11", (11,)),
])
def test_parse_gueltige_eingaben(text, erwartet):
    assert S.parse_liste(text) == (erwartet, None)


@pytest.mark.parametrize("text,stichwort", [
    ("a,2", "keine ganze Zahl"), ("-1", "keine ganze Zahl"), ("1.5", "keine ganze Zahl"), ("12", "höchstens 11"),
    ("1,1,1,1,1,1,1,1,1", "Höchstens 8"),
])
def test_parse_fehler_nennen_den_grund_und_liefern_nichts(text, stichwort):
    werte, fehler = S.parse_liste(text)
    assert werte == () and stichwort in fehler


def test_parse_acht_haufen_sind_die_obergrenze_und_nullen_zaehlen_nicht():
    assert S.parse_liste("1,1,1,1,1,1,1,1")[1] is None
    assert S.parse_liste("1,1,1,1,1,1,1,1,0,0,0")[1] is None


def test_lese_stellung_eingabe_und_rueckfall():
    assert S.lese_stellung(C.QUELLEN_STELLUNG[0], "2,1,1", 3, 7, 1) == ((2, 1, 1), None)
    haufen, hinweis = S.lese_stellung(C.QUELLEN_STELLUNG[0], "x", 3, 7, 1)
    assert haufen == (1, 2, 2) and "Standardstellung" in hinweis and "1,2,2" in hinweis


def test_lese_stellung_zufall_haengt_nur_am_zufalls_seed_und_bleibt_in_den_grenzen():
    a = S.lese_stellung(C.QUELLEN_STELLUNG[1], "egal", 5, 7, 12)
    assert a == S.lese_stellung(C.QUELLEN_STELLUNG[1], "anderer Text", 5, 7, 12)
    assert a[1] is None and all(1 <= h <= 7 for h in a[0]) and len(a[0]) <= 5
    gesehen = {S.lese_stellung(C.QUELLEN_STELLUNG[1], "", 4, 11, s)[0] for s in range(40)}
    assert len(gesehen) > 10
    assert A.zufallsstellung(6, 1, 3) == A.zufallsstellung(6, 1, 3) and set(A.zufallsstellung(30, 1, 9)) == {0, 1}


def test_teilspiel_nim_und_kayles():
    assert S.lese_teilspiel("Nim", "3,1") == ((1, 3), None)
    assert S.lese_teilspiel("Kayles", "30") == ((30,), None)
    assert S.lese_teilspiel("Kayles", "31")[1] is not None
    assert S.lese_teilspiel("Nim", "12")[1] is not None
    assert S.lese_teilspiel("Kayles", "")[0] == ()


def test_summengrenze_nim_acht_haufen_und_kayles_dreissig_pins():
    assert S.summen_grenze("Nim", (1,) * 4, (1,) * 4, ()) is None
    assert "höchstens 8" in S.summen_grenze("Nim", (1,) * 5, (1,) * 4, ())
    assert S.summen_grenze("Kayles", (15,), (15,), ()) is None
    assert "30 Pins" in S.summen_grenze("Kayles", (16,), (15,), ())
    assert "30 Pins" in S.summen_grenze("Kayles", (10,), (10,), (21,))
