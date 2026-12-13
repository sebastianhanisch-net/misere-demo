"""End-to-end Smoke-Test via Streamlits offiziellem AppTest-Framework: laedt app.py mit den
Standardeinstellungen, klickt jeden Preset-Button und faehrt jeden Slider an seine Grenzen und prueft, dass
kein Python-Fehler auftritt - insbesondere `streamlit.errors.StreamlitDuplicateElementId` (mehrere
st.plotly_chart-Aufrufe ohne eindeutiges key= koennen zufaellig identischen Inhalt rendern und kollidieren)
und `StreamlitAPIException` bei Slidern mit berechneten Grenzen (min == max)."""

import os

from streamlit.testing.v1 import AppTest

APP_PATH = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "app.py")
TIMEOUT = int(os.environ.get("APPTEST_TIMEOUT", "300"))  # unter Last (parallele Läufe) reichen 180 s nicht immer; Umgebungsvariable zum Anpassen
AUTOPLAY_MARKER = "\u25b6"  # Auto-Play-Buttons (Animation mit sleep) im Smoke-Test auslassen


def _fresh_app() -> AppTest:
    at = AppTest.from_file(APP_PATH)
    at.run(timeout=TIMEOUT)
    assert not at.exception, [str(e) for e in at.exception]
    return at


def test_app_loads_without_exception():
    _fresh_app()


def test_every_button_click_does_not_raise():
    labels = [b.label for b in _fresh_app().button]
    assert labels, "keine Buttons gefunden"
    for index, label in enumerate(labels):
        if AUTOPLAY_MARKER in label:
            continue
        at = _fresh_app()
        at.button[index].click().run(timeout=TIMEOUT)
        assert not at.exception, (label, [str(e) for e in at.exception])


def test_every_slider_at_its_min_and_max_does_not_raise():
    labels = [s.label for s in _fresh_app().slider]
    assert labels, "keine Slider gefunden"
    for index, label in enumerate(labels):
        for edge in ("min", "max"):
            at = _fresh_app()
            slider = at.slider[index]
            value = slider.min if edge == "min" else slider.max
            if isinstance(slider.value, int):
                value = int(value)
            slider.set_value(value).run(timeout=TIMEOUT)
            assert not at.exception, (label, edge, [str(e) for e in at.exception])


# ======================================================================================= Zusatztests dieser Demo (unter der Vorlage)
import pytest  # noqa: E402

import mis_constants as C  # noqa: E402
import mis_presets as P  # noqa: E402

ARTEN = ("slider", "number_input", "selectbox", "radio", "text_input")


def _widget(at, key):
    for art in ARTEN:
        try:
            return getattr(at, art)(key=key)
        except KeyError:
            continue
    raise AssertionError(key)


def _texte(at):
    return " ".join(e.value for name in ("info", "success", "warning", "error", "markdown", "caption") for e in getattr(at, name))


def test_titel_und_keine_fehlermeldung_im_standard():
    at = _fresh_app()
    assert at.title[0].value.startswith("🧩 Misère") and not at.error
    assert all(len(df.value) > 0 for df in at.dataframe)


def test_standard_zeigt_die_zahlen_der_voreinstellung():
    texte = _texte(_fresh_app())
    assert "**4 von 120**" in texte                          # Experiment 1: k = 3, m = 7
    assert "**72 von 444**" in texte                         # Experiment 3, Startstellungen
    assert "18 von 103" in texte and "103 von 103" in texte  # Experiment 4: Negativbefund, Positionen
    assert "verliert in jeder Linie" in texte                # Experiment 4: (1,2,2)
    assert "nicht austauschbar" in texte                     # Experiment 5: (1) und (2,3) im Kontext (1)


def test_alle_slider_der_app_und_ihre_raender_einzeln():
    sliders = [(s.key, s.min, s.max) for s in _fresh_app().slider]
    assert {key for key, _, _ in sliders} == {"k_slider", "m_slider", "kayles_t"}
    for key, lo, hi in sliders:
        for edge in (lo, hi):
            at = _fresh_app()
            _widget(at, key).set_value(int(edge)).run(timeout=TIMEOUT)
            assert not at.exception, (key, edge, [str(e) for e in at.exception])


@pytest.mark.parametrize("seed", [0, 999999])
def test_zufalls_seed_an_den_raendern(seed):
    at = _fresh_app()
    _widget(at, "seed_input").set_value(seed).run(timeout=TIMEOUT)
    _widget(at, "stellung_quelle").set_value(C.QUELLEN_STELLUNG[1]).run(timeout=TIMEOUT)
    _widget(at, "gegner_b").set_value(C.GEGNER_B[1]).run(timeout=TIMEOUT)
    assert not at.exception, [str(e) for e in at.exception]


@pytest.mark.parametrize("key", [k for k, s in P.SETTING_SPECS.items() if s.options])
def test_jede_option_jedes_auswahlreglers(key):
    for option in P.SETTING_SPECS[key].options:
        at = _fresh_app()
        _widget(at, key).set_value(option).run(timeout=TIMEOUT)
        assert not at.exception, (key, option, [str(e) for e in at.exception])


@pytest.mark.parametrize("name", list(C.PRESETS))
def test_jedes_preset_laeuft_und_zeigt_seine_aussage(name):
    at = _fresh_app()
    at.sidebar.button(key=f"preset_{name}").click().run(timeout=TIMEOUT)
    assert not at.exception, [str(e) for e in at.exception]
    texte = _texte(at)
    if name.startswith("Kayles"):
        assert "**26 von 138**" in texte and "Kayles, 1 bis 10 Pins" in texte
    elif name.startswith(("Nur Einser", "Marienbad")):
        assert "**5 von 330**" in texte            # k = 4, m = 7: k + 1 = 5 von C(11, 4) = 330
    else:
        assert "**4 von 120**" in texte
    if name.startswith("Zwei große"):
        assert "verliert in jeder Linie" in texte
    if name.startswith("Ein großer"):
        assert "**falsch**" in texte and "(1,1,1)" in texte
    if name.startswith("Nur Einser"):
        assert "Normalspiel **P**, Misère **N**" in texte and "weichen in dieser Stellung ab" in texte
    if name.startswith("Marienbad"):
        assert "Normalspiel **P**" in texte and "Misère **P**" in texte and "stimmen" in texte


def test_kayles_t_an_den_raendern_zeigt_die_erwarteten_zahlen():
    at = _fresh_app()
    _widget(at, "spiel_radio").set_value("Kayles").run(timeout=TIMEOUT)
    for t, erwartet in ((10, "**26 von 138**"), (1, "**1 von 1**"), (30, "**451 von 28"), (26, "**289 von 11")):
        _widget(at, "kayles_t").set_value(t).run(timeout=TIMEOUT)
        assert not at.exception, [str(e) for e in at.exception]
        assert erwartet in _texte(at).replace(" ", ""), (t, erwartet)


def test_groesste_kombination_k8_m11_und_alle_experimente_laufen():
    at = _fresh_app()
    _widget(at, "k_slider").set_value(C.K_MAX).run(timeout=TIMEOUT)
    _widget(at, "m_slider").set_value(C.M_MAX).run(timeout=TIMEOUT)
    assert not at.exception, [str(e) for e in at.exception]
    assert "75582" in _texte(at).replace(" ", "")
    for regel in C.REGEL_NAMEN:
        _widget(at, "regel_select").set_value(regel).run(timeout=TIMEOUT)
        assert not at.exception, (regel, [str(e) for e in at.exception])
    _widget(at, "masz_radio").set_value(C.MASSE[1]).run(timeout=TIMEOUT)
    assert not at.exception


def test_kleinste_kombination_k1_m1():
    at = _fresh_app()
    _widget(at, "k_slider").set_value(1).run(timeout=TIMEOUT)
    _widget(at, "m_slider").set_value(1).run(timeout=TIMEOUT)
    assert not at.exception, [str(e) for e in at.exception]
    assert "keine Misère-Gewinnstellung mit Nim-Summe ≠ 0" in _texte(at)
    _widget(at, "regel_select").set_value(C.REGEL_NAMEN[3]).run(timeout=TIMEOUT)
    assert "nicht zu unterscheiden" in _texte(at)


def test_stellung_eingabe_leer_fehlerhaft_und_zufall():
    at = _fresh_app()
    _widget(at, "stellung_text").set_value("").run(timeout=TIMEOUT)
    assert not at.exception and "Die Regeln weichen ab" in _texte(at) and "Leeres Brett" in _texte(at)
    _widget(at, "stellung_text").set_value("1,x").run(timeout=TIMEOUT)
    assert any("keine ganze Zahl" in w.value for w in at.warning) and "Standardstellung" in _texte(at)
    _widget(at, "stellung_text").set_value("9,9,9,9,9,9,9,9,9").run(timeout=TIMEOUT)
    assert any("Höchstens 8" in w.value for w in at.warning)
    _widget(at, "stellung_quelle").set_value(C.QUELLEN_STELLUNG[1]).run(timeout=TIMEOUT)
    assert not at.exception and "Zufallsstellung (erfundene Daten)" in _texte(at)
    assert not [w for w in at.warning if "keine ganze Zahl" in w.value]


def test_stellung_mit_elf_in_acht_haufen_ist_die_obergrenze():
    at = _fresh_app()
    _widget(at, "stellung_text").set_value("11,11,11,11,11,11,11,11").run(timeout=TIMEOUT)
    assert not at.exception, [str(e) for e in at.exception]


def test_experiment_4_alle_strategien_und_gegner():
    for strat in C.STRATEGIEN_A:
        for gegner in C.GEGNER_B:
            at = _fresh_app()
            _widget(at, "strat_a").set_value(strat).run(timeout=TIMEOUT)
            _widget(at, "gegner_b").set_value(gegner).run(timeout=TIMEOUT)
            assert not at.exception, (strat, gegner, [str(e) for e in at.exception])
            if strat == C.STRATEGIEN_A[1]:
                assert "gewinnt damit jede Partie" in _texte(at)


def test_experiment_5_eingaben_und_grenzen():
    at = _fresh_app()
    _widget(at, "sum_x").set_value("").run(timeout=TIMEOUT)
    assert not at.exception and "nicht austauschbar" in _texte(at)      # (1) ist in Misère P, (2,3) ist N: schon ohne Kontext verschieden
    _widget(at, "sum_a").set_value("1,2").run(timeout=TIMEOUT)
    _widget(at, "sum_b").set_value("3").run(timeout=TIMEOUT)
    assert "kein Unterschied" in _texte(at)                              # (1,2) + (3) = (1,2,3) ist P; beide sind in Misère N
    _widget(at, "sum_a").set_value("1,1,1,1,1").run(timeout=TIMEOUT)
    _widget(at, "sum_b").set_value("1,1,1,1").run(timeout=TIMEOUT)
    assert any("höchstens 8" in w.value for w in at.warning)
    _widget(at, "sum_a").set_value("x").run(timeout=TIMEOUT)
    assert any("A:" in w.value and "keine ganze Zahl" in w.value for w in at.warning)
    _widget(at, "sum_spiel").set_value("Kayles").run(timeout=TIMEOUT)
    _widget(at, "sum_a").set_value("4").run(timeout=TIMEOUT)
    _widget(at, "sum_b").set_value("8").run(timeout=TIMEOUT)
    _widget(at, "sum_x").set_value("").run(timeout=TIMEOUT)
    assert not at.exception and "Auch das Bit trennt A und B nicht." in _texte(at)
    _widget(at, "sum_b").set_value("31").run(timeout=TIMEOUT)
    assert any("B:" in w.value and "höchstens 30" in w.value for w in at.warning)      # eine einzelne Reihe über 30 Pins
    _widget(at, "sum_a").set_value("16").run(timeout=TIMEOUT)
    _widget(at, "sum_b").set_value("15").run(timeout=TIMEOUT)
    assert any("höchstens 30 Pins" in w.value for w in at.warning)                      # A + B = 31 Pins


def test_raster_knopf_zeigt_die_gezaehlten_tabellen():
    at = _fresh_app()
    knopf = next(b for b in at.button if b.label == "Raster zählen")
    knopf.click().run(timeout=TIMEOUT)
    assert not at.exception, [str(e) for e in at.exception]
    zeilen = [df.value for df in at.dataframe if "Tripel (A, B, X)" in list(df.value.columns)]
    assert len(zeilen) == 1
    df = zeilen[0]
    assert list(df["Tripel (A, B, X)"]) == [504, 490] and list(df["Misère verschieden"]) == [30, 38] and list(df["Normalspiel verschieden"]) == [0, 0]
    at.run(timeout=TIMEOUT)      # der Zustand bleibt beim nächsten Lauf erhalten
    assert any("Tripel (A, B, X)" in list(df.value.columns) for df in at.dataframe)


def test_k2_zeigt_das_gitter_und_andere_k_nicht():
    at = _fresh_app()
    _widget(at, "k_slider").set_value(2).run(timeout=TIMEOUT)
    assert not at.exception
    assert any("Jede Zelle" in c.value for c in at.caption)
    _widget(at, "k_slider").set_value(3).run(timeout=TIMEOUT)
    assert not any("Jede Zelle" in c.value for c in at.caption)


def test_die_urteile_aendern_sich_mit_dem_regler_k():
    at = _fresh_app()
    texte = {}
    for k in (1, 4, 8):
        _widget(at, "k_slider").set_value(k).run(timeout=TIMEOUT)
        texte[k] = _texte(at)
    assert "**2 von" in texte[1] and "**5 von" in texte[4] and "**9 von" in texte[8]
