"""Presets und Permalink: Werte begrenzen, unbekannte Werte verwerfen, Preset setzt jeden Regler."""

from pathlib import Path

import pytest
from streamlit.testing.v1 import AppTest

import mis_constants as C
import mis_presets as P

APP = str(Path(__file__).resolve().parent.parent / "app.py")


def _app(**query) -> AppTest:
    at = AppTest.from_file(APP, default_timeout=300)
    for k, v in query.items():
        at.query_params[k] = v
    at.run()
    assert not at.exception, [str(e) for e in at.exception]
    return at


def test_zulaessig_begrenzt_zahlen_und_verwirft_unbekannte_auswahlwerte():
    spec = P.SETTING_SPECS["k_slider"]
    assert P.zulaessig(spec, 0) == C.K_MIN and P.zulaessig(spec, 99) == C.K_MAX and P.zulaessig(spec, 5) == 5
    assert P.zulaessig(P.SETTING_SPECS["spiel_radio"], "Dame") is None and P.zulaessig(P.SETTING_SPECS["spiel_radio"], "Kayles") == "Kayles"
    assert len(P.zulaessig(P.SETTING_SPECS["stellung_text"], "1," * 100)) == C.TEXT_MAX


def test_jeder_regler_hat_einen_standardwert_innerhalb_seiner_grenzen():
    for key, spec in P.SETTING_SPECS.items():
        if spec.lo is not None:
            assert spec.lo <= spec.default <= spec.hi, key
        if spec.options is not None:
            assert spec.default in spec.options, key
    assert len({s.url_param for s in P.SETTING_SPECS.values()}) == len(P.SETTING_SPECS)    # keine Adresszeilen-Parameter doppelt


def test_permalink_uebernimmt_werte_und_begrenzt_sie():
    at = _app(k="5", m="99", seed="-4", g="Kayles", t="0", r=C.REGEL_NAMEN[3], z=C.MASSE[1])
    assert at.slider(key="k_slider").value == 5
    assert at.slider(key="m_slider").value == C.M_MAX
    assert at.number_input(key="seed_input").value == 0
    assert at.radio(key="spiel_radio").value == "Kayles"
    assert at.slider(key="kayles_t").value == C.T_MIN
    assert at.selectbox(key="regel_select").value == C.REGEL_NAMEN[3]
    assert at.radio(key="masz_radio").value == C.MASSE[1]


def test_permalink_mit_unbrauchbaren_werten_faellt_auf_den_standard_zurueck():
    at = _app(k="abc", g="Dame", r="gibt es nicht", q="", seed="x")
    assert at.slider(key="k_slider").value == C.DEFAULT_K and at.radio(key="spiel_radio").value == C.SPIELE[0]
    assert at.selectbox(key="regel_select").value == P.SETTING_SPECS["regel_select"].default
    assert at.number_input(key="seed_input").value == C.DEFAULT_SEED


def test_adresszeile_spiegelt_die_konfiguration():
    at = _app()
    assert at.query_params["k"] == [str(C.DEFAULT_K)] or at.query_params["k"] == str(C.DEFAULT_K)
    at.slider(key="k_slider").set_value(5).run()
    assert str(at.query_params["k"]).strip("[]'\"") == "5"


@pytest.mark.parametrize("name", list(C.PRESETS))
def test_preset_setzt_jeden_regler_auch_die_ohne_eintrag(name):
    at = _app()
    for key in ("regel_select", "masz_radio", "strat_a", "gegner_b", "sum_a"):      # erst verstellen, damit die Rückkehr zum Standard sichtbar wird
        spec = P.SETTING_SPECS[key]
        w = at.selectbox(key=key) if key in ("regel_select", "strat_a", "gegner_b") else at.radio(key=key) if key == "masz_radio" else at.text_input(key=key)
        w.set_value(spec.options[-1] if spec.options else "9").run()
    at.sidebar.button(key=f"preset_{name}").click().run()
    assert not at.exception
    preset = C.PRESETS[name]
    schluessel_von = {v: k for k, v in P.PRESET_KEYS.items()}
    for state_key, spec in P.SETTING_SPECS.items():
        assert at.session_state[state_key] == preset.get(schluessel_von[state_key], spec.default), (name, state_key)


def test_zufalls_seed_knopf_aendert_den_seed_innerhalb_der_grenzen():
    at = _app()
    vorher = at.number_input(key="seed_input").value
    knopf = next(b for b in at.sidebar.button if "würfeln" in b.label)
    knopf.click().run()
    nachher = at.number_input(key="seed_input").value
    assert 0 <= nachher <= C.SEED_MAX and not at.exception      # der Würfel darf denselben Wert treffen (1 : 10^6): geprüft werden Grenze und Fehlerfreiheit
    assert vorher == C.DEFAULT_SEED
