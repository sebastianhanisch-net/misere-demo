"""Layout (DEMO-PLAYBOOK §2): fester Kopf, Schnellstart oben in der Seitenleiste, aktives Preset hervorgehoben.

Die Hervorhebung ist zustandslos (`aktives_preset` vergleicht jeden Regler aus SETTING_SPECS mit dem Preset). Die Experimente dieser Demo haben ihre
Regler im Hauptbereich; der Test unten stellt sicher, dass JEDER Regler mit Schlüssel (Seitenleiste und Hauptbereich) in SETTING_SPECS steht:
sonst bliebe das Preset trotz Änderung markiert."""

from pathlib import Path

import pytest
from streamlit.testing.v1 import AppTest

import mis_constants as C
import mis_presets as P

APP = str(Path(__file__).resolve().parent.parent / "app.py")
REGLER_ARTEN = ("slider", "number_input", "select_slider", "selectbox", "radio", "toggle", "checkbox", "text_input")
# Ein anderer, zugelassener Wert je nicht-numerischem Regler (der Wert eines Presets darf nicht getroffen werden)
ANDERER_WERT = {
    "stellung_quelle": C.QUELLEN_STELLUNG[1], "stellung_text": "3,3", "spiel_radio": "Kayles", "regel_select": C.REGEL_NAMEN[3],
    "masz_radio": C.MASSE[1], "strat_a": C.STRATEGIEN_A[1], "gegner_b": C.GEGNER_B[2], "sum_spiel": "Kayles", "sum_a": "2", "sum_b": "3", "sum_x": "",
}


def _app() -> AppTest:
    at = AppTest.from_file(APP, default_timeout=300)
    at.run()
    assert not at.exception, [str(e) for e in at.exception]
    return at


def _typen(at) -> dict:
    """Button-Typ je Preset-Name (die Preset-Buttons der Seitenleiste)."""
    return {b.label: b.proto.type for b in at.sidebar.button if b.label in C.PRESETS}


def _regler(at, key):
    for art in REGLER_ARTEN:
        try:
            return getattr(at, art)(key=key)
        except KeyError:
            continue
    raise AssertionError(f"Regler {key} steht nicht in der App")


def _alle_regler(at):
    return {w.key for art in REGLER_ARTEN for w in getattr(at, art) if w.key}


def test_presets_stehen_in_der_seitenleiste_und_nicht_im_hauptbereich():
    at = _app()
    assert [b.label for b in at.sidebar.button][: len(C.PRESETS)] == list(C.PRESETS)  # die ersten Buttons der Seitenleiste
    assert not [b for b in at.main.button if b.label in C.PRESETS]


def test_titel_steht_im_festen_kopf():
    at = _app()
    assert "st-key-kopf" in " ".join(h.proto.body for h in at.get("html"))  # das Stylesheet setzt an der Klasse des Containers an
    assert at.title[0].value


def test_beim_start_ist_genau_das_standard_preset_hervorgehoben():
    typen = _typen(_app())
    assert [name for name, typ in typen.items() if typ == "primary"] == [next(iter(C.PRESETS))]


@pytest.mark.parametrize("name", list(C.PRESETS))
def test_angeklicktes_preset_ist_hervorgehoben_und_bleibt_es_im_naechsten_lauf(name):
    at = _app()
    at.sidebar.button(key=f"preset_{name}").click().run()
    assert [n for n, typ in _typen(at).items() if typ == "primary"] == [name]
    at.run()
    assert [n for n, typ in _typen(at).items() if typ == "primary"] == [name]


def test_jeder_regler_der_app_steht_in_setting_specs_und_umgekehrt():
    at = _app()
    schluessel = _alle_regler(at)
    assert not schluessel - set(P.SETTING_SPECS), f"Regler {sorted(schluessel - set(P.SETTING_SPECS))} fehlen in SETTING_SPECS: ihre Änderung hebt das aktive Preset nicht auf"
    assert set(P.SETTING_SPECS) - schluessel == set(), "ein Eintrag in SETTING_SPECS ohne Regler in der App"


def test_kein_regler_steht_zweimal_und_jedes_preset_wirkt_auf_bekannte_regler():
    assert set(P.PRESET_KEYS.values()) == set(P.SETTING_SPECS)
    for preset in C.PRESETS.values():
        assert set(preset) <= set(P.PRESET_KEYS)


@pytest.mark.parametrize("state_key", list(P.SETTING_SPECS))
def test_jede_aenderung_eines_reglers_hebt_die_hervorhebung_auf(state_key):
    at = _app()
    spec = P.SETTING_SPECS[state_key]
    regler = _regler(at, state_key)
    if state_key in ANDERER_WERT:
        neu = ANDERER_WERT[state_key]
    else:
        neu = int(spec.hi if regler.value != spec.hi else spec.lo)
    assert neu != regler.value
    regler.set_value(neu).run()
    assert not at.exception, [str(e) for e in at.exception]
    # erwartet: genau das Preset, dessen Werte jetzt alle zutreffen (der Wert „Kayles“ allein trifft das Preset „Kayles 10 Pins“, das ist richtig), sonst keines
    schluessel_von = {v: k for k, v in P.PRESET_KEYS.items()}
    erwartet = [n for n, preset in C.PRESETS.items()
                if all(at.session_state[sk] == preset.get(schluessel_von[sk], P.SETTING_SPECS[sk].default) for sk in P.SETTING_SPECS)]
    assert [n for n, typ in _typen(at).items() if typ == "primary"] == erwartet
    if state_key != "spiel_radio":
        assert erwartet == []
    name = next(iter(C.PRESETS))      # erneutes Anklicken markiert wieder
    at.sidebar.button(key=f"preset_{name}").click().run()
    assert _typen(at)[name] == "primary"
