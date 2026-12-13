"""Urteilssätze (DEMO-PLAYBOOK §3, 11): jeder Satz muss an jeder Reglerstellung wahr sein, auch an den Rändern.
Die Urteile sind reine Funktionen, die ``(kind, text)`` liefern; hier wird jeder Zweig an einer Stellung getroffen und der Satz gegen die Wahrheit gelesen."""

import pytest

import mis_algorithm as A
import mis_constants as C
import mis_evaluation as E

KINDS = {"info", "success", "warning", "error"}


def _stellung(haufen):
    return E.verdict_stellung(E.stellung_fakten(haufen, A.neue_memos()))


def test_alle_urteile_liefern_ein_gueltiges_kind_und_einen_text():
    ergebnisse = [_stellung(h) for h in ((), (1,), (2,), (1, 2, 2), (1, 1), (2, 2), (3, 5, 6), (1, 3, 5, 7))]
    for kind, text in ergebnisse:
        assert kind in KINDS and isinstance(text, str) and text


def test_stellung_leer_weicht_ab_mit_begruendung():
    kind, text = _stellung(())
    assert kind == "warning" and "Normalspiel **P**" in text and "Misère **N**" in text and "letzten Stein" in text


def test_stellung_ein_stein_weicht_ab():
    kind, text = _stellung((1,))
    assert kind == "warning" and "weichen" in text and "Normalspiel **N**" in text and "Misère **P**" in text


def test_stellung_normalzug_richtig_und_falsch():
    kind, text = _stellung((1, 2, 2))
    assert kind == "info" and "stimmen" in text and "(2,2)" in text and "**richtig**" in text
    kind, text = _stellung((2, 3, 4))      # g = 3, Nim-Summe 5: der Normalzug führt auf Nim-Summe 0 mit g ≥ 2, in Misère richtig
    assert "**richtig**" in text
    kind, text = _stellung((2,))           # ein großer Haufen: der Normalzug leert ihn, in Misère falsch
    assert "**falsch**" in text and "Gewinnstellung" in text


def test_stellung_nim_summe_0_hat_keinen_normalzug_satz():
    kind, text = _stellung((1, 2, 3))
    assert "Nim-Summe 0" in text and "beliebig" in text and "richtig**" not in text and "falsch**" not in text


def test_stellung_verluststellung_in_misere():
    kind, text = _stellung((2, 2))
    assert kind == "info" and "Normalspiel **P**" in text and "Misère **P**" in text and "stimmen" in text and "Normalspiel **N**" not in text


def test_stellung_satz_stimmt_ueber_alle_positionen_mit_der_wahrheit(wahr):
    """Der Satz „Die Regeln stimmen überein“ steht genau dann da, wenn beide Ausgänge gleich sind (alle Positionen von k = 3, m = 7)."""
    wn, wm = wahr(3, 7)
    memos = A.neue_memos()
    for p in wn:
        if not p:
            continue
        f = E.stellung_fakten(p, memos)
        kind, text = E.verdict_stellung(f)
        assert ("stimmen in dieser Stellung überein" in text) == (wn[p] == wm[p]), p
        assert kind == ("info" if wn[p] == wm[p] else "warning")
        if f.normalzug is not None and wm[p]:
            assert ("**richtig**" in text) == (not wm[f.normalzug]), p


def test_regelwechsel_nim_und_kayles(wahr, kayles_wahr):
    wn, wm = wahr(3, 7)
    kind, text = E.verdict_regelwechsel(E.vergleiche("Nim", wn, wm), k=3, m=7)
    assert "**4 von 120**" in text and "k + 1 = 4" in text
    wn, wm = kayles_wahr(10)
    kind, text = E.verdict_regelwechsel(E.vergleiche("Kayles", wn, wm, ohne_leer=True), pins_max=10)
    assert "**26 von 138**" in text and "10 davon mit allen Reihen ≤ 1, 16 mit mindestens einer Reihe ≥ 2" in text and "Anders als bei Nim" in text
    assert "k + 1" not in text


def test_regelwechsel_kayles_t1_ohne_abweichung_sagt_nicht_anders_als_bei_nim(kayles_wahr):
    wn, wm = kayles_wahr(1)
    v = E.vergleiche("Kayles", wn, wm, ohne_leer=True)
    kind, text = E.verdict_regelwechsel(v, pins_max=1)
    assert (v.positionen, v.abweichend) == (1, 1) and "Anders als bei Nim" not in text    # eine Reihe mit 1 Pin: P in Misère, N im Normalspiel


@pytest.mark.parametrize("regel", C.REGEL_NAMEN)
@pytest.mark.parametrize("k,m", [(1, 1), (1, 11), (2, 2), (3, 7), (8, 1), (4, 11)])
def test_regelurteil_nennt_die_fehlerzahl_der_wahrheit(regel, k, m, wahr):
    wm = wahr(k, m)[1]
    r = E.pruefe_regel(regel, k, m, wm)
    kind, text = E.verdict_regel(r)
    fehler = len(A.regelfehler(A.REGELN[regel], wm))
    if fehler == 0:
        assert "0 Fehler" in text and kind in ("success", "info")
        assert (kind == "success") == (regel == C.REGEL_NAMEN[0])
    else:
        assert f"**{fehler} von" in text and kind == "warning"
    if regel == C.REGEL_NAMEN[3]:
        assert fehler == (m - 1) * (k // 2)
        assert (f"(m − 1)·⌊k/2⌋ = {fehler}" in text) == (fehler > 0)
    if regel == C.REGEL_NAMEN[1] and fehler:
        assert fehler == k + 1 and "k + 1" in text
    if regel == C.REGEL_NAMEN[2]:
        assert fehler == 1 and "genau die leere Position" in text and "k + 1" not in text


def test_regelurteil_zu_frueh_ohne_wirkung_sagt_nicht_aeusserlich_gleich():
    """Bei k = 1 oder m = 1 ist die zu frühe Umschaltung nicht von der richtigen zu unterscheiden; das Urteil sagt es und nennt die Zellen nicht allgemein."""
    wm = A.loese_nim(1, 5)[1]
    kind, text = E.verdict_regel(E.pruefe_regel(C.REGEL_NAMEN[3], 1, 5, wm))
    assert kind == "info" and "nicht zu unterscheiden" in text and "Bei dieser Wahl" in text


@pytest.mark.parametrize("k,m,masz", [(1, 7, 0), (3, 7, 0), (3, 7, 1), (8, 1, 0), (2, 1, 1), (6, 11, 0)])
def test_erster_zug_urteil(k, m, masz, wahr):
    e = A.erster_zug(k, m, wahr(k, m)[1])
    kind, text = E.verdict_erster_zug(e, C.MASSE[masz])
    nenner = e.nenner_ordnet if masz == 0 else e.nenner_positionen
    falsch = e.falsch_ordnet if masz == 0 else e.falsch_positionen
    if nenner == 0:
        assert "keine Misère-Gewinnstellung mit Nim-Summe ≠ 0" in text and "von" not in text.split(":")[1][:20]
    else:
        assert E.fmt_int(falsch) in text and E.fmt_int(nenner) in text and E.fmt_pct(falsch, nenner) in text
        assert ("Hier ist er in allen diesen Stellungen falsch." in text) == (falsch == nenner)
        assert ("geordneten Startstellungen" in text) == (masz == 0)


@pytest.mark.parametrize("start,strategie,gegner", [
    ((), 0, 0), ((1, 2, 2), 0, 0), ((1, 2, 2), 1, 1), ((2, 2), 0, 2), ((1, 1), 0, 0), ((2, 1, 1), 0, 1), ((1, 1, 1, 1), 0, 0), ((1,), 0, 0),
])
def test_partieurteil_sagt_genau_was_aufgezaehlt_ist(start, strategie, gegner):
    f = E.partie_fakten(start, C.STRATEGIEN_A[strategie], C.GEGNER_B[gegner], 5)
    kind, text = E.verdict_partie(f)
    assert kind in KINDS and text
    if not start:
        assert "Leeres Brett" in text
        return
    if f.start_gewinnt_a is False:
        assert "Verluststellung" in text
    elif strategie == 1:
        assert "gewinnt damit jede Partie" in text and kind == "success" and f.partie.sieger == "A"
    elif f.g == 0:
        assert "g = 0" in text and ("**jeder** Linie" in text) == f.immer
    else:
        assert ("verliert in jeder Linie" in text) == (not f.irgendwo)
        assert f"g = {f.g}" in text


def test_partieurteil_gespielte_partie_stimmt_mit_dem_protokoll():
    f = E.partie_fakten((1, 2, 2), C.STRATEGIEN_A[0], C.GEGNER_B[0], 1)
    assert f.partie.sieger == "B" and f.immer is False and f.irgendwo is False
    assert "gewinnt **B**" in E.verdict_partie(f)[1]


def test_negativbefund_nennt_beide_zahlen_in_derselben_zaehleinheit(wahr):
    wm = wahr(3, 7)[1]
    e = A.erster_zug(3, 7, wm)
    kind, text = E.verdict_negativbefund(e, A.partie_klassen(wm))
    assert "18 von 103" in text and "103 von 103" in text and "Positionen (Multimengen)" in text and "100,0 %" in text and "17,5 %" in text


def test_negativbefund_ohne_grossen_haufen_entfaellt(wahr):
    wm = wahr(2, 1)[1]
    kind, text = E.verdict_negativbefund(A.erster_zug(2, 1, wm), A.partie_klassen(wm))
    assert "entfällt" in text and "100" not in text


def test_summenurteil_alle_zweige():
    memos = A.neue_memos()
    kind, text = E.verdict_summe(A.summen_fall("Nim", (1,), (2, 3), (1,), memos))
    assert kind == "warning" and "nicht austauschbar" in text and "Das Bit trennt A und B." in text
    kind, text = E.verdict_summe(A.summen_fall("Nim", (1,), (2,), (1,), memos))
    assert kind == "info" and "verschiedenen Normalwert" in text
    kind, text = E.verdict_summe(A.summen_fall("Nim", (1, 2), (3,), (), memos))      # (1,2) + (3) = (1,2,3) ist P; beide sind in Misère N
    assert kind == "info" and "kein Unterschied" in text and "zeigt keine Gleichheit" in text
    kind, text = E.verdict_summe(A.summen_fall("Kayles", (4,), (8,), (), memos))
    assert kind == "warning" and "Auch das Bit trennt A und B nicht." in text


def test_summenurteil_stimmt_fuer_jedes_tripel_des_nim_rasters_mit_der_zaehlung():
    """Das Urteil sagt „nicht austauschbar“ genau bei den gezählten abweichenden Tripeln."""
    memos = A.neue_memos()
    z = A.raster_zaehlen("Nim", memos)
    teile, kontexte = A.raster_teile("Nim")
    warn = 0
    for a in teile:
        for b in teile:
            if a >= b:
                continue
            for x in kontexte:
                f = A.summen_fall("Nim", a, b, x, memos)
                if f.gleicher_normalwert:
                    kind, text = E.verdict_summe(f)
                    assert (kind == "warning") == (not f.misere_gleich)
                    warn += kind == "warning"
    assert warn == z.misere_abweichungen
