"""Jede Zahl der README wird hier nachgerechnet (DEMO-PLAYBOOK §4, 11a). Zähler, Nenner, Regel (Normalspiel oder Misère) und Zähleinheit stehen im Test wie im Text.

Die Wahrheit ist überall die vollständige Rückwärtsinduktion (Fixture `wahr`, `kayles_wahr`); XOR, Regeln und Formeln werden erst danach dagegen gelegt.
Alle Zahlen sind exakte Zählungen: kein Zufall, keine Zeiten. Die Nummern B1 bis B11 sind die der README-Tabelle."""

import importlib.util
import re
from math import comb
from pathlib import Path

import pytest

import mis_algorithm as A
import mis_constants as C
import mis_evaluation as E
from helpers import xor0_geordnet

WURZEL = Path(__file__).resolve().parent.parent
RASTER = [(k, m) for m in (7, 11) for k in range(1, 7)]


# ---------------------------------------------------------------------------------------- B1 bis B3: der Regelwechsel in Nim
@pytest.mark.parametrize("k,m", RASTER)
def test_b1_beide_regeln_stimmen_mit_der_wahrheit_ueberein(k, m, wahr):
    wn, wm = wahr(k, m)
    assert A.regelfehler(A.regel_normal_P, wn) == []
    assert A.regelfehler(A.regel_misere_P, wm) == []


@pytest.mark.parametrize("k,m", RASTER)
def test_b2_ausgang_weicht_genau_bei_allen_haufen_hoechstens_1_ab(k, m, wahr):
    wn, wm = wahr(k, m)
    abw = {p for p in wn if wn[p] != wm[p]}
    assert abw == {p for p in wn if A.groesse_g(p) == 0}
    assert len(abw) == k + 1


def test_b2_positionszahlen():
    zahlen = {(k, m): comb(m + k, k) for k, m in RASTER}
    assert [zahlen[(k, 7)] for k in (2, 3, 4, 5)] == [36, 120, 330, 792]
    assert [zahlen[(k, 11)] for k in (2, 3, 4, 5)] == [78, 364, 1365, 4368]
    assert [zahlen[(6, 7)], zahlen[(6, 11)]] == [1716, 12376]


@pytest.mark.parametrize("k,m", RASTER)
def test_b3_verlustpositionen_normal_minus_misere(k, m, wahr):
    wn, wm = wahr(k, m)
    pn, pm = sum(1 for w in wn.values() if not w), sum(1 for w in wm.values() if not w)
    assert pn - pm == (1 if k % 2 == 0 else 0)


@pytest.mark.parametrize("k", range(1, 7))
def test_b3_geordnet_gleich_viele_verlustpositionen_8_hoch_k_minus_1(k, wahr):
    """m = 7, geordnete Startstellungen: gewichtete Zählung der Multimengen (Gewicht = Zahl der Anordnungen)."""
    wn, wm = wahr(k, 7)
    pn = sum(A.gewicht(p, k) for p, w in wn.items() if not w)
    pm = sum(A.gewicht(p, k) for p, w in wm.items() if not w)
    assert pn == pm == 8 ** (k - 1)


# ---------------------------------------------------------------------------------------- B4, B5: der erste Zug
ERSTER_ZUG_ORDNET = {
    (1, 7): (6, 6, "100,0 %"), (2, 7): (24, 54, "44,4 %"), (3, 7): (72, 444, "16,2 %"), (4, 7): (192, 3576, "5,4 %"), (5, 7): (480, 28656, "1,7 %"),
    (6, 7): (1152, 229344, "0,5 %"), (1, 11): (10, 10, "100,0 %"), (2, 11): (40, 130, "30,8 %"), (3, 11): (120, 1612, "7,4 %"),
    (4, 11): (320, 19384, "1,7 %"), (5, 11): (800, 233200, "0,3 %"), (6, 11): (1920, 2798560, "0,1 %"),
}
ERSTER_ZUG_POSITIONEN = {(3, 7): "17,5 %", (4, 7): "8,6 %", (5, 7): "4,3 %", (6, 7): "2,4 %", (3, 11): "8,9 %", (5, 11): "1,2 %"}


@pytest.mark.parametrize("zelle", sorted(ERSTER_ZUG_ORDNET))
def test_b4_anteil_falscher_erster_zuege_geordnet(zelle, wahr):
    k, m = zelle
    falsch, nenner, prozent = ERSTER_ZUG_ORDNET[zelle]
    e = A.erster_zug(k, m, wahr(k, m)[1])
    assert (e.falsch_ordnet, e.nenner_ordnet) == (falsch, nenner)
    assert E.fmt_pct(e.falsch_ordnet, e.nenner_ordnet) == prozent


@pytest.mark.parametrize("zelle", sorted(ERSTER_ZUG_POSITIONEN))
def test_b4_anteil_falscher_erster_zuege_positionen(zelle, wahr):
    k, m = zelle
    e = A.erster_zug(k, m, wahr(k, m)[1])
    assert E.fmt_pct(e.falsch_positionen, e.nenner_positionen) == ERSTER_ZUG_POSITIONEN[zelle]
    assert e.falsch_positionen == k * (m - 1)


def test_b4_der_anteil_faellt_mit_k_und_liegt_bei_m11_unter_m7(wahr):
    anteil = {z: ERSTER_ZUG_ORDNET[z][0] / ERSTER_ZUG_ORDNET[z][1] for z in ERSTER_ZUG_ORDNET}
    assert [round(100 * anteil[(k, 7)], 1) for k in range(1, 7)] == [100.0, 44.4, 16.2, 5.4, 1.7, 0.5]   # README Zeile „fällt mit k“
    assert all(anteil[(k, 7)] < 0.1 for k in (4, 5, 6)) and all(anteil[(k, 7)] > 0.15 for k in (1, 2, 3))   # „klein“ erst ab etwa k = 4
    assert all(anteil[(k, 7)] > anteil[(k + 1, 7)] for k in range(1, 6))
    assert all(anteil[(k, 11)] < anteil[(k, 7)] for k in range(2, 7))
    assert anteil[(1, 7)] == anteil[(1, 11)] == 1


@pytest.mark.parametrize("k,m", RASTER)
def test_b5_falsch_genau_dann_wenn_ein_grosser_haufen_ohne_gemischten_fall(k, m, wahr):
    e = A.erster_zug(k, m, wahr(k, m)[1])
    assert e.ausnahmen == 0 and e.gemischt == 0
    assert e.falsch_ordnet == k * (m - 1) * 2 ** (k - 1) and e.falsch_positionen == k * (m - 1)
    assert e.nenner_ordnet == (m + 1) ** k - xor0_geordnet(k, m) - 2 ** (k - 1)   # alle Tupel minus Misère-P (XOR 0) minus Misère-N mit XOR 0 (gerade Einserzahl)


@pytest.mark.parametrize("m", [1, 3, 7])
def test_b5_geschlossener_nenner_nur_wenn_m_plus_1_eine_zweierpotenz_ist(m, wahr):
    for k in range(1, 7):
        e = A.erster_zug(k, m, wahr(k, m)[1])
        assert e.nenner_ordnet == (m + 1) ** k - (m + 1) ** (k - 1) - 2 ** (k - 1)


@pytest.mark.parametrize("m", range(1, 12))
def test_b5_geschlossener_nenner_gilt_fuer_k_1_und_2_bei_jedem_m(m, wahr):
    for k in (1, 2):
        e = A.erster_zug(k, m, wahr(k, m)[1])
        assert e.nenner_ordnet == (m + 1) ** k - (m + 1) ** (k - 1) - 2 ** (k - 1)


def test_b5_bei_m_11_gilt_der_geschlossene_nenner_nicht(wahr):
    e = A.erster_zug(3, 11, wahr(3, 11)[1])
    assert 12 ** 3 - 12 ** 2 - 2 ** 2 == 1580 != e.nenner_ordnet == 1612


def test_b5_nim_summe_0_mit_grossem_haufen_verlangt_mindestens_zwei(wahr):
    for k, m in ((4, 7), (5, 11), (6, 7)):
        for p in wahr(k, m)[1]:
            if A.xor_alle(p) == 0 and A.groesse_g(p) >= 1:
                assert A.groesse_g(p) >= 2, p


# ---------------------------------------------------------------------------------------- B6: die ganze Partie
PARTIE_ZELLEN = [(2, 7), (3, 7), (4, 7), (5, 7), (6, 7), (3, 11), (5, 11)]


@pytest.mark.parametrize("k,m", PARTIE_ZELLEN)
def test_b6_normalstrategie_verliert_in_jeder_linie_bei_g_mindestens_1(k, m, wahr):
    wm = wahr(k, m)[1]
    z0, z1, z2 = A.partie_klassen(wm)
    assert z0.anzahl == k // 2 + 1 and z0.a_gewinnt_jede_linie == z0.anzahl and z0.a_verliert_jede_linie == 0 and z0.gemischt == 0
    for z in (z1, z2):
        assert z.anzahl > 0 and z.a_verliert_jede_linie == z.anzahl and z.a_gewinnt_jede_linie == 0 and z.gemischt == 0
    assert z1.anzahl == k * (m - 1)


def test_b6_k5_m11_drei_fuenfzig_und_viertausendeinunddreissig(wahr):
    zeilen = A.partie_klassen(wahr(5, 11)[1])
    assert [z.anzahl for z in zeilen] == [3, 50, 4031]


@pytest.mark.parametrize("k", range(1, 7))
def test_b6_gegenlage_geordnet_2_hoch_k_minus_1_startstellungen_gerader_einserzahl(k, wahr):
    """Positionen mit allen Haufen ≤ 1 und gerader Einserzahl: ⌊k/2⌋ + 1 Multimengen, geordnet 2^(k−1) Startstellungen (die leere eingeschlossen)."""
    wm = wahr(k, 7)[1]
    g0 = [p for p, w in wm.items() if w and A.groesse_g(p) == 0]
    assert len(g0) == k // 2 + 1 and all(A.einser_c(p) % 2 == 0 for p in g0)
    assert sum(A.gewicht(p, k) for p in g0) == 2 ** (k - 1)


def test_b6_bei_k1_ist_der_normalzug_zu_100_prozent_falsch(wahr):
    e = A.erster_zug(1, 7, wahr(1, 7)[1])
    assert E.fmt_pct(e.falsch_ordnet, e.nenner_ordnet) == "100,0 %"


def test_b6_der_anteil_neben_der_verlustquote_in_derselben_zaehleinheit(wahr):
    """k = 3, m = 7, Positionen: Erster Zug in 18 von 103 falsch, ganze Partie in 103 von 103 verloren (derselbe Nenner)."""
    e = A.erster_zug(3, 7, wahr(3, 7)[1])
    zeilen = A.partie_klassen(wahr(3, 7)[1])
    assert (e.falsch_positionen, e.nenner_positionen) == (18, 103)
    assert sum(z.anzahl for z in zeilen[1:]) == sum(z.a_verliert_jede_linie for z in zeilen[1:]) == e.nenner_positionen == 103


def test_b6_voreinstellung_erster_zug_richtig_erster_fehlzug_im_dritten_zug():
    """(1,2,2), A mit Normalstrategie, B zieht richtig (Misère): der erste Zug auf (2,2) ist richtig, der erste Fehlzug von A ist Zug Nr. 3, B gewinnt."""
    f = E.partie_fakten((1, 2, 2), C.STRATEGIEN_A[0], C.GEGNER_B[0], 35)
    assert f.partie.protokoll[0].fehler is False and A.norm(f.partie.protokoll[0].nach) == (2, 2)
    fehl = E.erster_fehlzug(f.partie, "A")
    assert fehl.nr == 3 and A.norm(fehl.vor) == (1, 2) and A.norm(fehl.nach) == (1, 1) and A.norm(fehl.richtig) == (1,)
    assert f.partie.sieger == "B" and f.irgendwo is False and f.immer is False
    # in jeder Linie, nicht nur gegen den richtigen Gegner: auch gegen die anderen beiden Gegner und jeden Zufalls-Seed gewinnt B (A hat keinen Ausweg)
    for gegner in C.GEGNER_B:
        assert all(A.spiele_partie((1, 2, 2), C.STRATEGIEN_A[0], gegner, s).sieger == "B" for s in range(30)), gegner


def test_leeres_brett_vergessen_hat_in_jeder_zelle_genau_einen_fehler(wahr):
    for k, m in RASTER:
        assert A.regelfehler(A.REGELN[C.REGEL_NAMEN[2]], wahr(k, m)[1]) == [()]


# ---------------------------------------------------------------------------------------- B7, B8: Summierbarkeit in Nim
def test_b7_nim_raster_30_von_504():
    z = A.raster_zaehlen("Nim", A.neue_memos())
    assert (z.paare, z.gleiche_paare, z.tripel) == (210, 24, 504)
    assert z.normal_abweichungen == 0 and z.misere_abweichungen == 30
    assert z.tripel - z.misere_abweichungen == 474
    assert z.misere_abw_alle_nichtleer == 12


def test_b7_nim_normalwert_plus_bit_genuegt_im_raster():
    z = A.raster_zaehlen("Nim", A.neue_memos())
    assert z.paare_gleiches_bit == 14 and z.abw_bei_gleichem_bit == 0
    assert z.gleiche_paare - z.paare_gleiches_bit == 10     # nur diese 10 Paare enthalten die 30 Abweichungen


def test_b7_kleinstes_beispiel_von_hand():
    memos = A.neue_memos()
    f = A.summen_fall("Nim", (1,), (2, 3), (1,), memos)
    assert f.gleicher_normalwert and f.bit_a and not f.bit_b
    assert (f.normal_ax, f.normal_bx) == (False, False)     # Normal: (1,1) und (1,2,3) beide P
    assert (f.misere_ax, f.misere_bx) == (True, False)       # Misère: (1,1) ist N, (1,2,3) ist P


def test_b8_zwei_zwei_ist_in_misere_nicht_gleich_null_und_nicht_gleich_eins():
    memos = A.neue_memos()
    assert A.ausgang("Nim", (2, 2), False, memos) is False                              # Normal gleich 0
    assert A.ausgang("Nim", (1, 2, 2), True, memos) is True and A.ausgang("Nim", (1,), True, memos) is False   # (2,2)+(1) N, aber 0+(1) P
    assert all(A.ausgang("Nim", (2, 2), True, memos) != A.ausgang("Nim", (n,) if n else (), True, memos) for n in (0, 2, 3, 4, 5, 6, 7))
    assert A.ausgang("Nim", (1, 2, 2), True, memos) is True and A.ausgang("Nim", (2, 2, 2, 2), True, memos) is False   # Kontext (2,2) trennt von (1)


# ---------------------------------------------------------------------------------------- B9, B10: Kayles
def test_b9_kayles_raster_38_von_490():
    z = A.raster_zaehlen("Kayles", A.neue_memos())
    assert (z.paare, z.gleiche_paare, z.tripel) == (66, 10, 490)
    assert z.normal_abweichungen == 0 and z.misere_abweichungen == 38 and z.tripel - z.misere_abweichungen == 452


def test_b9_kayles_das_bit_genuegt_nicht():
    z = A.raster_zaehlen("Kayles", A.neue_memos())
    assert z.paare_gleiches_bit == 8 and z.abw_bei_gleichem_bit == 30
    memos = A.neue_memos()
    f = A.summen_fall("Kayles", (4,), (8,), (), memos)       # Reihe 4 und 8: gleicher Normalwert, beide „nicht alle ≤ 1“, schon ohne Kontext verschieden
    assert f.gleicher_normalwert and not f.bit_a and not f.bit_b and f.misere_ax is False and f.misere_bx is True


def test_b10_kayles_einzelreihen(kayles_wahr):
    wn, wm = kayles_wahr(30)
    assert [n for n in range(1, 31) if not wm[(n,)]] == [1, 4, 9, 12, 20]
    assert all(wn[(n,)] for n in range(1, 31))
    ref = E.lade_referenz()["einzelreihen"]
    assert [n for n in range(1, 41) if ref["misere"][n] == "P"] == [1, 4, 9, 12, 20] and "P" not in ref["normal"][1:]


@pytest.mark.parametrize("pins,positionen,abweichend", [(10, 138, 26), (26, 11731, 289), (30, 28628, 451)])
def test_b10_kayles_abweichung_nach_pinzahl(pins, positionen, abweichend, kayles_wahr):
    wn, wm = kayles_wahr(pins)
    v = E.vergleiche("Kayles", wn, wm, ohne_leer=True)
    assert (v.positionen, v.abweichend) == (positionen, abweichend)


def test_b10_bis_10_pins_10_mit_allen_reihen_hoechstens_1_und_16_mit_reihe_ab_2(kayles_wahr):
    wn, wm = kayles_wahr(10)
    v = E.vergleiche("Kayles", wn, wm, ohne_leer=True)
    assert (v.alle_le1, v.ge2) == (10, 16)
    assert sorted({max(p) for p in v.abweichende if max(p) >= 2}) == [4, 5, 9]


def test_b10_kayles_nach_pins_summe_stimmt(kayles_wahr):
    wn, wm = kayles_wahr(12)
    zeilen = E.kayles_nach_pins(wn, wm, 12)
    v = E.vergleiche("Kayles", wn, wm, ohne_leer=True)
    assert sum(z["Positionen"] for z in zeilen) == v.positionen and sum(z["weichen ab"] for z in zeilen) == v.abweichend
    assert sum(z["davon alle Reihen ≤ 1"] for z in zeilen) == v.alle_le1


# ---------------------------------------------------------------------------------------- B11: Größen der Live-Rechnung (Zählungen, keine Zeiten)
def test_b11_live_obergrenzen_in_positionen():
    assert [comb(11 + k, k) for k in (8, 7, 6)] == [75582, 31824, 12376]
    assert len(A.positionen_kayles(30)) == 28629
    assert (C.K_MAX, C.M_MAX, C.T_MAX) == (8, 11, 30)


# ---------------------------------------------------------------------------------------- Eingefrorene Raster und Anzeigetexte
def _tabellen_modul():
    spec = importlib.util.spec_from_file_location("mis_make_tables", WURZEL / "tools" / "mis_make_tables.py")
    modul = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(modul)
    return modul


def test_eingefrorene_raster_stimmen_mit_der_neuberechnung_ueberein():
    modul = _tabellen_modul()
    assert (WURZEL / "mis_reference.json").read_text(encoding="utf-8") == modul.text(modul.erzeuge())


def test_eingefrorenes_raster_enthaelt_die_zahlen_der_readme_tabelle():
    ref = E.lade_referenz()["erster_zug"]
    for (k, m), (falsch, nenner, _) in ERSTER_ZUG_ORDNET.items():
        z = next(c for c in ref if c["k"] == k and c["m"] == m)
        assert (z["falsch_ordnet"], z["nenner_ordnet"]) == (falsch, nenner)


def test_voreinstellung_des_ersten_experiments_4_von_120(wahr):
    wn, wm = wahr(3, 7)
    v = E.vergleiche("Nim", wn, wm)
    kind, text = E.verdict_regelwechsel(v, k=3, m=7)
    assert (v.abweichend, v.positionen, v.alle_le1, v.ge2) == (4, 120, 4, 0)
    assert "**4 von 120**" in text and "4 davon mit allen Haufen ≤ 1, 0 mit mindestens einem Haufen ≥ 2" in text


def test_voreinstellung_des_ersten_zuges_72_von_444(wahr):
    e = A.erster_zug(3, 7, wahr(3, 7)[1])
    kind, text = E.verdict_erster_zug(e, C.MASSE[0])
    assert "**72 von 444**" in text and "(16,2 %)" in text and "0 Ausnahmen" in text


def test_readme_nennt_die_gemessenen_zahlen():
    """Die Zahlen der README-Tabelle „Befunde“ stehen dort genau so, wie die Tests sie rechnen (ein Satz Zählungen, kein Abschreiben von Hand)."""
    readme = (WURZEL / "README.md").read_text(encoding="utf-8")
    for (k, m), (falsch, nenner, prozent) in ERSTER_ZUG_ORDNET.items():
        assert f"{E.fmt_int(falsch)} von {E.fmt_int(nenner)} ({prozent})".replace(" ", " ") in readme, (k, m)
    for (k, m), prozent in ERSTER_ZUG_POSITIONEN.items():
        assert prozent in readme, (k, m)
    for zahl in (210, 24, 504, 30, 474, 66, 490, 38, 452, 138, 289, 11731, 451, 28628, 75582, 28629, 4031):
        assert re.search(rf"(?<![\d]){E.fmt_int(zahl).replace(chr(0xa0), ' ')}(?![\d])", readme), zahl
