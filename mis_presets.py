"""Permalink (Begrenzen), Presets und Zufalls-Seed-Button (Standardmuster aus dem Demo-Portfolio).

Jeder Regler der App steht in SETTING_SPECS (auch die Regler der Experimente im Hauptbereich): Nur dann hebt seine Änderung die Markierung
des aktiven Presets auf (tests/test_layout.py prüft das für jeden Regler einzeln)."""

import random
from dataclasses import dataclass

import streamlit as st

import mis_constants as C


@dataclass(frozen=True)
class SettingSpec:
    url_param: str
    caster: type
    default: object
    lo: float | None = None
    hi: float | None = None
    options: tuple | None = None   # Auswahlregler: nur diese Werte sind zugelassen (Permalink, Test)


SETTING_SPECS = {
    "k_slider": SettingSpec("k", int, C.DEFAULT_K, C.K_MIN, C.K_MAX),
    "m_slider": SettingSpec("m", int, C.DEFAULT_M, C.M_MIN, C.M_MAX),
    "seed_input": SettingSpec("seed", int, C.DEFAULT_SEED, 0, C.SEED_MAX),
    "stellung_quelle": SettingSpec("q", str, C.QUELLEN_STELLUNG[0], options=C.QUELLEN_STELLUNG),
    "stellung_text": SettingSpec("s", str, C.STELLUNG_STANDARD),
    "spiel_radio": SettingSpec("g", str, C.SPIELE[0], options=C.SPIELE),
    "kayles_t": SettingSpec("t", int, C.DEFAULT_T, C.T_MIN, C.T_MAX),
    "regel_select": SettingSpec("r", str, C.REGEL_NAMEN[1], options=C.REGEL_NAMEN),
    "masz_radio": SettingSpec("z", str, C.MASSE[0], options=C.MASSE),
    "strat_a": SettingSpec("sa", str, C.STRATEGIEN_A[0], options=C.STRATEGIEN_A),
    "gegner_b": SettingSpec("gb", str, C.GEGNER_B[0], options=C.GEGNER_B),
    "sum_spiel": SettingSpec("ss", str, C.SPIELE[0], options=C.SPIELE),
    "sum_a": SettingSpec("a", str, C.SUMME_STANDARD["a"]),
    "sum_b": SettingSpec("b", str, C.SUMME_STANDARD["b"]),
    "sum_x": SettingSpec("x", str, C.SUMME_STANDARD["x"]),
}
PRESET_KEYS = {
    "k": "k_slider", "m": "m_slider", "seed": "seed_input", "quelle": "stellung_quelle", "stellung": "stellung_text",
    "spiel": "spiel_radio", "t": "kayles_t", "regel": "regel_select", "masz": "masz_radio", "strat_a": "strat_a",
    "gegner": "gegner_b", "sum_spiel": "sum_spiel", "sum_a": "sum_a", "sum_b": "sum_b", "sum_x": "sum_x",
}


def init_session_state_defaults():
    for state_key, spec in SETTING_SPECS.items():
        if state_key not in st.session_state:
            st.session_state[state_key] = spec.default


def bounds(state_key):
    spec = SETTING_SPECS[state_key]
    return spec.lo, spec.hi


def zulaessig(spec: SettingSpec, value):
    """Wert auf die Grenzen des Reglers begrenzen; ein unbekannter Auswahlwert gibt None zurück."""
    if spec.options is not None:
        return value if value in spec.options else None
    if spec.caster is str:
        return value[: C.TEXT_MAX]
    if spec.lo is not None:
        value = max(spec.lo, value)
    if spec.hi is not None:
        value = min(spec.hi, value)
    return value


def load_permalink_settings():
    """Einmal je Sitzung: Werte aus der Adresszeile übernehmen, auf die Reglergrenzen begrenzt."""
    if "permalink_loaded" in st.session_state:
        return
    qp = st.query_params
    for state_key, spec in SETTING_SPECS.items():
        if spec.url_param in qp:
            try:
                value = zulaessig(spec, spec.caster(qp[spec.url_param]))
            except (ValueError, TypeError):
                continue
            if value is not None:
                st.session_state[state_key] = value
    st.session_state["permalink_loaded"] = True


def sync_query_params(values):
    """`values`: {state_key: aktueller Wert}; die Adresszeile spiegelt die Konfiguration."""
    try:
        for state_key, value in values.items():
            st.query_params[SETTING_SPECS[state_key].url_param] = str(value)
    except Exception:
        pass


def apply_preset(name):
    """Setzt JEDEN Regler: auch den, zu dem das Preset nichts sagt, auf seinen Standardwert (sonst passen Markierung und Anzeige nicht zusammen)."""
    preset_key_of = {state_key: key for key, state_key in PRESET_KEYS.items()}
    for state_key, spec in SETTING_SPECS.items():
        st.session_state[state_key] = C.PRESETS[name].get(preset_key_of[state_key], spec.default)


def aktives_preset():
    """Name des Presets, dessen Werte GENAU den aktuellen Einstellungen entsprechen, sonst None.

    Zustandslos: verglichen wird jeder Regler aus SETTING_SPECS (ein Preset ohne Eintrag für einen Regler meint dessen
    Standardwert) mit dem Session State. Ein später ergänzter Regler braucht nur seinen Eintrag in SETTING_SPECS,
    dann hebt auch seine Änderung die Markierung auf (tests/test_layout.py prüft das für jeden Regler)."""
    preset_key_of = {state_key: key for key, state_key in PRESET_KEYS.items()}
    for name, preset in C.PRESETS.items():
        if all(
            st.session_state.get(state_key, spec.default) == preset.get(preset_key_of.get(state_key), spec.default)
            for state_key, spec in SETTING_SPECS.items()
        ):
            return name
    return None


def sidebar_presets():
    """Schnellstart oben in der Seitenleiste; das aktive Preset ist hervorgehoben (`type="primary"`)."""
    if not C.PRESETS:
        return
    st.header("🎯 Schnellstart")
    st.caption("Eine Beispielstellung laden:")
    aktiv = aktives_preset()
    for name in C.PRESETS:
        st.button(
            name, width="stretch", on_click=apply_preset, args=(name,), help=C.PRESET_HELP.get(name, ""), key=f"preset_{name}",
            type="primary" if aktiv == name else "secondary",
        )


def randomize_seed():
    st.session_state["seed_input"] = random.randint(0, C.SEED_MAX)
