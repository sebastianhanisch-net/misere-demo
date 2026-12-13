"""Misère: wenn der letzte Zug verliert - interaktive Konzept-Demo
Sebastian Hanisch - Operations Research und Machine Learning

Nim und Kayles im Normalspiel und in Misère, gelöst durch vollständige Rückwärtsinduktion; fünf Experimente (Regelwechsel, Regel und Prüfer,
erster Zug, ganze Partie, Summierbarkeit). Aufbau nach DEMO-PLAYBOOK §2.

Lauffähig mit: streamlit run app.py
"""

# ruff: noqa: E402  (die Hilfsimporte stehen absichtlich hinter dem ersten Aufruf von modul_frisch)
import modul_frisch

modul_frisch.aktualisieren(__file__)      # vor den Hilfsimporten: nach einem Update neu laden, bevor einzelne Namen importiert werden

from math import comb

import streamlit as st

import mis_algorithm as A
import mis_constants as C
import mis_evaluation as E
import mis_scenario as S
from mis_layout import dunkles_design, kopf_css
from mis_presets import (
    SETTING_SPECS,
    bounds,
    init_session_state_defaults,
    load_permalink_settings,
    randomize_seed,
    sidebar_presets,
    sync_query_params,
)
from mis_visualization import build_anteil, build_einzelreihen, build_gitter, build_partie

modul_frisch.aktualisieren(__file__)      # zweiter Aufruf: Stand der eben erst geladenen Hilfsmodule merken

st.set_page_config(page_title="Misère – Sebastian Hanisch", layout="wide")


# --- gemeinsame Rechnungen (deterministisch, Schlüssel = alle Eingaben) -----------------------------------------------------------------------------
@st.cache_resource(show_spinner=False, max_entries=3)
def _wahrheit_nim(k, m):
    return A.loese_nim(k, m)


@st.cache_resource(show_spinner=False, max_entries=2)
def _wahrheit_kayles(pins_max):
    return A.loese_kayles(pins_max)


@st.cache_resource(show_spinner=False)
def _memos():
    return A.neue_memos()


@st.cache_data(show_spinner=False, max_entries=8)
def _erster_zug(k, m):
    return A.erster_zug(k, m, _wahrheit_nim(k, m)[1])


@st.cache_data(show_spinner=False, max_entries=8)
def _klassen(k, m):
    return A.partie_klassen(_wahrheit_nim(k, m)[1])


@st.cache_data(show_spinner=False, max_entries=16)
def _stellung(haufen):
    return E.stellung_fakten(haufen, _memos())


@st.cache_data(show_spinner=False, max_entries=32)
def _partie(start, strategie_a, gegner, seed):
    return E.partie_fakten(start, strategie_a, gegner, seed)


@st.cache_data(show_spinner=False)
def _raster():
    memos = A.neue_memos()  # eigener Zwischenspeicher: der Lauf hängt nur an den Eingaben, nicht an früheren Aufrufen
    return [A.raster_zaehlen(spiel, memos) for spiel in C.SPIELE]


def wahrheit_nim(k, m):
    n = comb(m + k, k)
    if n > C.SPINNER_AB_POSITIONEN:
        with st.spinner(f"Rechne alle {E.fmt_int(n)} Positionen (k = {k}, m = {m}) in beiden Regeln durch; das dauert bei dieser Größe einige Sekunden …"):
            return _wahrheit_nim(k, m)
    return _wahrheit_nim(k, m)


def zeige(verdikt):
    kind, text = verdikt
    getattr(st, kind)(text)


# --- Kopf ------------------------------------------------------------------------------------------------------------------------------------------
# Fester Kopf: nur der Titel bleibt beim Scrollen oben (Stylesheet in mis_layout.py).
st.html(kopf_css(dunkles_design()))
with st.container(key="kopf"):
    st.title("🧩 Misère: wenn der letzte Zug verliert")
st.markdown(
    """
Im **Normalspiel** verliert, wer nicht mehr ziehen kann; in der **Misère-Variante** gewinnt er. Bei Nim heißt das: Wer den letzten Stein nimmt, verliert. Diese Demo rechnet beide Regeln
durch **vollständige Rückwärtsinduktion** über alle Positionen (ohne Nim-Summe, ohne Formel) und prüft erst danach, wo die bekannte Nim-Summen-Regel noch gilt, wo sie kippt und warum die
**Normalstrategie ganze Partien verliert**, obwohl in Nim nur k + 1 Positionen abweichen (bei k = 3, m = 7: 4 von 120). Die Spiele sind hier selbst das Vehikel; Zufallsstellungen sind erfunden (Zufalls-Seed), und die Demo gibt keine Beratung.

Zum Einstieg gibt es den Expander **💬 In einfachen Worten** (ohne Fachwörter). Weiter unten: die **🔬 Experimente 1 bis 5**, **🚧 Wo die Annahmen enden** und der Expander **📐 Mathematische Formulierung**.
"""
)

# erklaerseite:einfach:start (erzeugt von tools/set_demo_explainer.py (Website-Repo) aus tools/content/explainers/misere-erklaert.json, nicht von Hand ändern)
with st.expander("💬 In einfachen Worten"):
    st.markdown(
        """
Bei Nim liegen mehrere Haufen Steine, und zwei Spieler nehmen abwechselnd mindestens einen Stein aus genau einem Haufen. Im Normalspiel verliert, wer nicht mehr ziehen kann. In der Misère-Variante gewinnt er, es verliert also, wer den letzten Stein nimmt. Die Demo rechnet beide Regeln für alle Stellungen vollständig durch und prüft erst danach, wo die bekannte Nim-Summen-Regel noch gilt und wo sie kippt. Sie zählt, wie oft der erste Zug nach der Normalstrategie falsch ist, und spielt ganze Partien in allen Varianten durch. Außerdem zeigt sie an Beispielen, dass gleichwertige Teile in Misère nicht mehr austauschbar sind. Alle Stellungen sind erfunden.

[Ausführlich und verständlich erklärt, mit Fachteil](https://sebastianhanisch.net/misere-erklaert.html)
        """
    )
# erklaerseite:einfach:end

with st.expander("So funktioniert Misère", expanded=True):
    st.markdown(
        """
1. **Das Spiel.** Nim hat k Haufen; wer am Zug ist, nimmt mindestens einen Stein aus **einem** Haufen. Im **Normalspiel** verliert, wer nicht ziehen kann (wer den letzten Stein nimmt, gewinnt).
   In **Misère** ist es umgekehrt: Wer nicht ziehen kann, gewinnt. Die leere Position ist deshalb im Normalspiel **P** (der Zugberechtigte verliert) und in Misère **N** (er gewinnt).
   **N** heißt: Der Zugberechtigte gewinnt bei richtigem Spiel; **P**: Er verliert.
2. **Die Wahrheit.** Die **Rückwärtsinduktion** bestimmt jede Position aus ihren Folgepositionen: Sie ist N, wenn ein Zug auf eine P-Position führt, sonst P; eine Position ohne Zug ist im Normalspiel P und in Misère N.
   Das geschieht für beide Regeln getrennt, ohne Nim-Summe und ohne Formel.
3. **Die Normalregel.** Im Normalspiel ist eine Position genau dann P, wenn die **Nim-Summe** (das XOR aller Haufengrößen, nach Bouton 1901/02) 0 ist. Die **Normalstrategie** zieht deshalb auf Nim-Summe 0, wo das möglich ist (bei Nim-Summe 0 ist jeder Zug beliebig).
4. **Die Misère-Regel.** Sei g die Zahl der Haufen mit mindestens 2 Steinen und c die Zahl der Haufen mit genau 1 Stein. In Misère ist eine Position genau dann P, wenn (g = 0 und c ungerade) oder (g ≥ 1 und Nim-Summe 0).
   Die Regel steht in der Literatur (Wikipedia „Nim“, Zusammenfassung gelesen, vor Veröffentlichung am Original prüfen); hier wird sie gegen die Rückwärtsinduktion gemessen (Experiment 2).
5. **Kayles** (Experimente 1 und 5): Eine Reihe von Pins; ein Zug nimmt 1 oder 2 benachbarte Pins einer Reihe und kann sie so in zwei Reihen teilen. Dasselbe Verfahren, andere Züge.
        """
    )

st.caption("🔗 Die Adresszeile oben spiegelt Ihre aktuelle Konfiguration wider – einfach kopieren, um ein Szenario zu teilen.")

load_permalink_settings()
init_session_state_defaults()

with st.sidebar:
    sidebar_presets()  # Schnellstart oben, das aktive Preset ist hervorgehoben
    st.header("⚙️ Einstellungen")
    st.markdown("**Nim-Instanz** (Experimente 1 bis 4)")
    k = st.slider("Haufen k", *bounds("k_slider"), key="k_slider", help="Zahl der Haufen; die Positionen sind die Multimengen der Haufengrößen 0 bis m (C(m + k, k) Stück).")
    m = st.slider("Größter Haufen m", *bounds("m_slider"), key="m_slider", help="Größte Haufengröße der Tabellen und Zählungen.")
    st.markdown("**Zufall**")
    seed = st.number_input("Zufalls-Seed", *bounds("seed_input"), key="seed_input", step=1,
                           help="Betrifft nur die Zufallsstellung und den zufälligen Gegner in Experiment 4; alle Zählungen sind exakt und hängen nicht am Zufalls-Seed.")
    st.button("🎲 Neuen Zufalls-Seed würfeln", width="stretch", on_click=randomize_seed)

k, m, seed = int(k), int(m), int(seed)
wn_nim, wm_nim = wahrheit_nim(k, m)  # die Experimente 1 bis 4 brauchen die Wahrheit der Nim-Instanz (k, m); gleiche Eingaben, gleicher Zwischenspeicher

# --- Die gewählte Stellung ---------------------------------------------------------------------------------------------------------------------------
st.markdown("## 🎯 Die gewählte Stellung in beiden Regeln")
q1, q2 = st.columns([1, 2])
with q1:
    quelle = st.radio("Stellung", C.QUELLEN_STELLUNG, key="stellung_quelle", help="Eingabe: Sie nennen die Haufengrößen. Zufall: k Haufen, jeder unabhängig gleichverteilt in 0 bis m (erfundene Stellung).")
with q2:
    st.text_input("Haufengrößen, durch Komma getrennt (höchstens 8 Haufen, jeder höchstens 11)", key="stellung_text", max_chars=C.TEXT_MAX,
                  disabled=quelle == C.QUELLEN_STELLUNG[1], help="Zum Beispiel „1,2,2“. Leere Haufen (0) entfallen.")
stellung_text = st.session_state["stellung_text"]
haufen, hinweis = S.lese_stellung(quelle, stellung_text, k, m, seed)
if hinweis:
    st.warning(hinweis)
if quelle == C.QUELLEN_STELLUNG[1]:
    st.caption(f"Zufallsstellung (erfundene Daten): {k} Haufen aus 0 bis {m}, Zufalls-Seed {seed}.")

def _stellung_gross(haufen):
    """Obergrenze der Positionen, die von der Stellung aus erreichbar sind (Multimengen mit höchstens so vielen Haufen und Größen)."""
    return comb(max(haufen, default=0) + len(haufen), len(haufen))


if _stellung_gross(haufen) > C.SPINNER_AB_POSITIONEN:
    with st.spinner(f"Rechne die Stellung durch (bis zu {E.fmt_int(_stellung_gross(haufen))} Positionen, beide Regeln und alle Linien); das dauert bei dieser Größe einige Sekunden …"):
        fakten = _stellung(haufen)
        _partie(haufen, st.session_state["strat_a"], st.session_state["gegner_b"], seed)
else:
    fakten = _stellung(haufen)
c1, c2, c3, c4 = st.columns(4)
c1.metric("Normalspiel", "N (gewinnt)" if fakten.normal_gewinnt else "P (verliert)", help="N: Der Zugberechtigte gewinnt bei richtigem Spiel. P: Er verliert.")
c2.metric("Misère", "N (gewinnt)" if fakten.misere_gewinnt else "P (verliert)", help="N: Der Zugberechtigte gewinnt bei richtigem Spiel. P: Er verliert.")
c3.metric("Nim-Summe", fakten.nim_summe)
c4.metric("g und c", f"g = {fakten.g}, c = {fakten.c}", help="g: Haufen mit mindestens 2 Steinen; c: Haufen mit genau 1 Stein.")

st.markdown("## ❓ Kernfrage: Wann ist der Zug aus dem Normalspiel in Misère falsch?")
zeige(E.verdict_stellung(fakten))

st.markdown("---")

# --- Experiment 1 --------------------------------------------------------------------------------------------------------------------------------------
st.subheader("🔬 Experiment 1: Dieselbe Stellung, zwei Regeln")
st.markdown(
    "Wie viele Positionen haben in Misère einen anderen Ausgang als im Normalspiel? Gezählt werden **Positionen** (Multimengen der Haufen- bzw. Reihenlängen), keine Partien. "
    "Bei Nim gelten k und m aus der Seitenleiste, bei Kayles die Pinzahl hier."
)
e1a, e1b = st.columns([1, 2])
with e1a:
    spiel = st.radio("Spiel", C.SPIELE, key="spiel_radio", horizontal=True)
with e1b:
    t_pins = st.slider("Kayles: höchstens so viele Pins insgesamt", *bounds("kayles_t"), key="kayles_t",
                       help="Gilt nur für Kayles (bei Nim ohne Wirkung): alle Positionen mit 1 bis T Pins werden durchgerechnet (T = 30: 28 629 Positionen mit der leeren).")
t_pins = int(t_pins)

if spiel == "Nim":
    wn, wm = wn_nim, wm_nim
    v = E.vergleiche("Nim", wn, wm)
    zeige(E.verdict_regelwechsel(v, k=k, m=m))
else:
    wn, wm = _wahrheit_kayles(t_pins)
    v = E.vergleiche("Kayles", wn, wm, ohne_leer=True)
    zeige(E.verdict_regelwechsel(v, pins_max=t_pins))
m1, m2, m3, m4 = st.columns(4)
m1.metric("in beiden Regeln P", E.fmt_int(v.beide_p))
m2.metric("in beiden Regeln N", E.fmt_int(v.beide_n))
m3.metric("nur Normalspiel P", E.fmt_int(v.nur_normal_p), help="Der Zugberechtigte verliert im Normalspiel und gewinnt in Misère.")
m4.metric("nur Misère P", E.fmt_int(v.nur_misere_p), help="Der Zugberechtigte gewinnt im Normalspiel und verliert in Misère.")
if spiel == "Nim":
    if k == 2:
        st.plotly_chart(build_gitter(m, wn, wm), width="stretch", key="gitter_chart")
        st.caption("Jede Zelle: Ausgang im Normalspiel / in Misère (N: Zugberechtigter gewinnt, P: verliert). Orange und Grün sind die abweichenden Positionen.")
    st.dataframe(E.tabellenzeilen("Nim", wn, wm, v.abweichende), hide_index=True, width="stretch")
    st.caption("Die abweichenden Positionen. N: der Zugberechtigte gewinnt, P: er verliert. g: Haufen mit mindestens 2 Steinen.")
    with st.expander("Alle Positionen anzeigen (höchstens die ersten 200)"):
        alle = sorted(wn, key=lambda p: (sum(p), p))[:200]
        st.dataframe(E.tabellenzeilen("Nim", wn, wm, alle), hide_index=True, width="stretch")
else:
    st.dataframe(E.kayles_nach_pins(wn, wm, t_pins), hide_index=True, width="stretch")
    st.caption("Je Pinzahl: Positionen mit genau so vielen Pins und davon die mit anderem Ausgang in den beiden Regeln (die leere Position fehlt hier).")
    ref = E.einzelreihen_aus_referenz()
    st.markdown("**Einzelne Reihen (eingefroren, bis n = 40):**")
    st.plotly_chart(build_einzelreihen(ref), width="stretch", key="einzelreihen_chart")
    st.caption(f"N: der Zugberechtigte gewinnt, P: er verliert. Im Normalspiel ist jede Einzelreihe mit n ≥ 1 N (der Beginner gewinnt durch Symmetrie); "
               f"in Misère sind die Einzelreihen n = {', '.join(str(n) for n in E.misere_p_einzelreihen(ref))} (bis n = {ref['n_max']}) P.")

st.markdown("---")

# --- Experiment 2 --------------------------------------------------------------------------------------------------------------------------------------
st.subheader("🔬 Experiment 2: Die Regel und ihr Prüfer")
st.markdown(
    "Eine Regel ist nur so gut wie ihr Prüfer. Die Wahrheit liefert die Rückwärtsinduktion; jede Regel wird Position für Position dagegen gelegt (Nim mit k und m aus der Seitenleiste, Ausgang in Misère). "
    "Drei absichtlich falsche Regeln zeigen, dass der Prüfer sie findet."
)
st.markdown(
    """
| Regel | Aussage: P genau bei … |
|---|---|
| Richtige Misère-Regel | (g = 0 und c ungerade) oder (g ≥ 1 und Nim-Summe 0) |
| Normalregel in Misère | Nim-Summe 0 |
| Leeres Brett vergessen | wie die richtige Regel, aber auch die leere Position gilt als P |
| Zu frühe Umschaltung | (g ≤ 1 und c ungerade) oder (g ≥ 2 und Nim-Summe 0) |
"""
)
regel = st.selectbox("Regel", C.REGEL_NAMEN, key="regel_select")
pr = E.pruefe_regel(regel, k, m, wm_nim)
zeige(E.verdict_regel(pr))

st.markdown("---")

# --- Experiment 3 --------------------------------------------------------------------------------------------------------------------------------------
st.subheader("🔬 Experiment 3: Der erste Zug")
st.markdown(
    "Wie oft verliert die Normalstrategie schon mit dem **ersten** Zug eine Misère-Gewinnstellung? Der Nenner ist immer die Menge der Misère-Gewinnstellungen mit Nim-Summe ≠ 0; "
    "ein Normalzug heißt falsch, wenn er dem Gegner in Misère eine Gewinnstellung gibt. Zwei Zähleinheiten: **Startstellungen** (geordnete k-Tupel, jeder Haufen unabhängig gleichverteilt in 0 bis m) und **Positionen** (Multimengen)."
)
masz = st.radio("Zähleinheit", C.MASSE, key="masz_radio", horizontal=True)
ez = _erster_zug(k, m)
zeige(E.verdict_erster_zug(ez, masz))
ref = E.lade_referenz()
st.markdown("**Das Raster k = 1 bis 6, m = 7 und m = 11 (eingefroren, Erzeuger `tools/mis_make_tables.py`):**")
st.dataframe(E.anteil_tabelle(ref, masz == C.MASSE[0]), hide_index=True, width="stretch")
st.plotly_chart(build_anteil(ref), width="stretch", key="anteil_chart")
st.caption("Anteil falscher erster Normalzüge in geordneten Startstellungen (Zähler und Nenner in der Tabelle darüber, Nenner: Misère-Gewinnstellungen mit Nim-Summe ≠ 0). "
           "Die Zahl gilt für die gewählte Verteilung (jeder Haufen unabhängig gleichverteilt); andere Startverteilungen sind nicht gemessen.")

st.markdown("---")

# --- Experiment 4 --------------------------------------------------------------------------------------------------------------------------------------
st.subheader("🔬 Experiment 4: Die ganze Partie (die benannte Falle)")
st.markdown(
    "Der Anteil falscher erster Züge fällt mit k und ist erst ab etwa k = 4 klein (Experiment 3), die Verlustquote der ganzen Partie ist es auch dann nicht: **A** beginnt in der gewählten Stellung oben und zieht nur auf Nim-Summe 0 (Normalstrategie, bei Nim-Summe 0 beliebig) oder immer richtig; "
    "**B** spielt, wie unten gewählt. Das Brett zeigt die gespielte Partie; die Tabelle darunter zählt **alle Linien** (jede Wahl von B, jede erlaubte Wahl von A)."
)
p1, p2 = st.columns(2)
with p1:
    strat_a = st.selectbox("Strategie von A", C.STRATEGIEN_A, key="strat_a")
with p2:
    gegner = st.selectbox("Gegner B", C.GEGNER_B, key="gegner_b")
pf = _partie(haufen, strat_a, gegner, seed)
zeige(E.verdict_partie(pf))
if haufen:
    st.plotly_chart(build_partie(pf.partie), width="stretch", key="partie_chart")
    st.dataframe(
        [{"Zug": z.nr, "Spieler": z.wer, "von": E.fmt_pos(A.norm(z.vor)), "nach": E.fmt_pos(A.norm(z.nach)), "Fehlzug": "ja" if z.fehler else "",
          "richtig wäre": E.fmt_pos(z.richtig) if z.fehler else ""} for z in pf.partie.protokoll],
        hide_index=True, width="stretch",
    )
    st.caption("Fehlzug: Der Ziehende hatte eine Misère-Gewinnstellung und gab sie dem Gegner weiter. Wer beim leeren Brett am Zug ist, gewinnt (Misère).")
st.markdown(f"**Alle Linien für k = {k}, m = {m}** (Positionen = Multimengen; A beginnt und zieht nur Normalzüge, B beliebig; nur Misère-Gewinnstellungen für A):")
klassen = _klassen(k, m)
st.dataframe(E.klassen_tabelle(klassen), hide_index=True, width="stretch")
zeige(E.verdict_negativbefund(ez, klassen))

st.markdown("---")

# --- Experiment 5 --------------------------------------------------------------------------------------------------------------------------------------
st.subheader("🔬 Experiment 5: Summierbarkeit")
st.markdown(
    "Zwei Spiele A und B haben **gleichen Normalwert**, wenn A + B im Normalspiel P ist (hier ohne XOR gemessen). Im Normalspiel sind sie dann in jeder Summe austauschbar. "
    "In Misère muss das nicht gelten: Der Kontext X kann sie trennen. Dazu das **Bit „alle Haufen ≤ 1“** (bei Kayles: alle Reihen ≤ 1). Eine Summe A + X heißt: nebeneinander gelegt, gezogen wird in genau einer Komponente."
)
spiel5 = st.radio("Spiel", C.SPIELE, key="sum_spiel", horizontal=True)
s1, s2, s3 = st.columns(3)
with s1:
    st.text_input("A (Größen, durch Komma getrennt)", key="sum_a", max_chars=C.TEXT_MAX)
with s2:
    st.text_input("B", key="sum_b", max_chars=C.TEXT_MAX)
with s3:
    st.text_input("Kontext X (leer erlaubt)", key="sum_x", max_chars=C.TEXT_MAX)
teile = {}
fehler5 = None
for name, key in (("A", "sum_a"), ("B", "sum_b"), ("X", "sum_x")):
    teile[name], f = S.lese_teilspiel(spiel5, st.session_state[key])
    fehler5 = fehler5 or (f and f"{name}: {f}")
fehler5 = fehler5 or S.summen_grenze(spiel5, teile["A"], teile["B"], teile["X"])
if fehler5:
    st.warning(fehler5)
else:
    zeige(E.verdict_summe(A.summen_fall(spiel5, teile["A"], teile["B"], teile["X"], _memos())))
    if spiel5 == "Kayles":
        st.caption("Kayles: Die Zahlen sind Reihenlängen; (4,8) heißt zwei Reihen.")

st.markdown("**Das gemessene Raster:**")
if st.button("Raster zählen", key="raster_knopf",
             help="Zählt alle Tripel (A, B, X) des Rasters durch: Nim 21 Teilspiele (höchstens zwei Haufen der Größen 1 bis 5), Kayles Reihen 1 bis 12 mit 49 Kontexten."):
    st.session_state["raster_gezeigt"] = True
if st.session_state.get("raster_gezeigt"):
    zaehlungen = _raster()
    st.dataframe(E.raster_tabelle(zaehlungen), hide_index=True, width="stretch")
    nim, kay = zaehlungen
    st.caption(f"Raster-Zählung, keine Häufigkeit: In Nim weichen {nim.misere_abweichungen} von {nim.tripel} Tripeln in Misère ab (Normalspiel: {nim.normal_abweichungen}); "
               f"{nim.tripel - nim.misere_abweichungen} stimmen überein, und bei gleichem Normalwert **und** gleichem Bit sind es {nim.abw_bei_gleichem_bit}. "
               f"In Kayles weichen {kay.misere_abweichungen} von {kay.tripel} ab (Normalspiel: {kay.normal_abweichungen}); dort genügt das Bit nicht ({kay.abw_bei_gleichem_bit} Tripel bei gleichem Bit). "
               "Ein einziger trennender Kontext genügt als Gegenbeispiel; die übrigen Tripel zeigen keine Gleichheit.")

st.markdown("---")

# --- Grenzen -------------------------------------------------------------------------------------------------------------------------------------------
st.subheader("🚧 Wo die Annahmen enden")
st.markdown(
    """
| Annahme | Was passiert, wenn sie verletzt ist | Wer setzt an |
|---|---|---|
| **Nim und Kayles, endlich viele Haufen, vollständige Rückwärtsinduktion** | Andere Misère-Spiele sind nicht gemessen. Für sie gibt es in der Literatur Misère-Quotienten (Plambeck und Siegel 2008, Lesestufe: Kurzfassung; hier nicht gerechnet). | `grundy-wert-demo`, `oktale-spiele-demo` (Normalspiel) |
| **Raster bis k = 8 Haufen, m = 11, Kayles bis 30 Pins** | Die Regeln und Formeln sind nur in diesen Zellen gerechnet; die Tests prüfen die Misère-Regel für k = 1 bis 6 bei m = 7 und m = 11. Darüber hinaus gilt keine Aussage. | `nim-summe-demo` (Nim-Summe im Normalspiel) |
| **Jeder Haufen unabhängig gleichverteilt** | Anteile falscher erster Züge gelten nur für diese Startverteilung (Experiment 3). Andere Verteilungen sind nicht gemessen. | – |
| **Partie-Aussage für Nim, aufgezählt** | „Die Normalstrategie verliert jede Partie, die in einer Misère-Gewinnstellung mit mindestens einem Haufen ≥ 2 beginnt“ ist in den gezählten Zellen (Tabelle in Experiment 4) aufgezählt; ein Beweis steht hier nicht, und für Kayles ist sie nicht gemessen. | `endgame-tablebase-demo` (dieselbe Rückwärtsinduktion auf einem festen Schach-Endspiel) |
| **Summierbarkeit: gewähltes Raster** | Die Zahlen 30 von 504 (Nim) und 38 von 490 (Kayles) sind Zählungen eines gewählten Rasters, keine Häufigkeiten unter Zufallsspielen. Ein Kontext genügt als Gegenbeispiel; ein fehlender Unterschied zeigt keine Gleichheit. | – |
| **Sprague–Grundy** | Der Satz gilt im Normalspiel; in Misère ist ∗2 + ∗2 keinem einzelnen Haufen gleich (Siegel, Notizen, Lesestufe: Zusammenfassung). „Misère-Spiele haben keinen Grundy-Wert“ wäre trotzdem zu stark: Quotienten verallgemeinern die Idee (nach Plambeck und Siegel, Lesestufe: Kurzfassung). | – |
"""
)
st.markdown(
    "**Literatur** (Lesestufe: Zusammenfassung oder Kurzfassung gelesen, nicht das Original; vor Veröffentlichung am Original prüfen): "
    "C. L. Bouton, „Nim, a game with a complete mathematical theory“, *Annals of Mathematics* (2) 3 (1901/02), S. 35–39. "
    "T. E. Plambeck und A. N. Siegel, „Misère quotients for impartial games“, *Journal of Combinatorial Theory, Series A* (2008), S. 593–622. "
    "Wo die Regel beim Zählen steht, nennen Tabellen immer die Regel (Normalspiel oder Misère) und wer beginnt."
)

st.markdown("---")

with st.expander("📐 Mathematische Formulierung"):
    # erklaerseite:lesehilfe:start (erzeugt von tools/set_demo_explainer.py (Website-Repo) aus tools/content/explainers/misere-erklaert.json, nicht von Hand ändern)
    st.markdown(
        r"""
**Lesehilfe.** Gegeben sind $k$ Haufen mit Größen zwischen $0$ und $m$ und eine Regel (Normalspiel oder Misère). Gesucht ist für jede Position, ob der Zugberechtigte bei richtigem Spiel gewinnt, und wie sich die beiden Regeln unterscheiden.

| Symbol | Bedeutung |
|---|---|
| $p = \{h_1, \dots, h_k\}$ | Position: Multimenge der Haufengrößen, $0 \le h_i \le m$ |
| $\mathrm{Opt}(p)$ | Folgepositionen: ein Haufen $h_i$ wird auf eine kleinere Größe $h_i' < h_i$ gesetzt |
| $\mathrm{P}_{\mathrm{N}},\ \mathrm{P}_{\mathrm{M}}$ | Verlustpositionen im Normalspiel bzw. in Misère (der Zugberechtigte verliert) |
| $\mathrm{N}_{\mathrm{N}},\ \mathrm{N}_{\mathrm{M}}$ | Gewinnpositionen im Normalspiel bzw. in Misère (der Zugberechtigte gewinnt) |
| $g,\ c$ | Zahl der Haufen mit $h_i \ge 2$ bzw. mit $h_i = 1$ |
| $\oplus$ | Nim-Summe (bitweises XOR) |

[Schritt für Schritt erklärt, mit Herleitung und Literatur](https://sebastianhanisch.net/misere-erklaert.html#fachleute)
        """
    )
    # erklaerseite:lesehilfe:end
    st.markdown(
        r"""
**Lesehilfe.** Gegeben sind $k$ Haufen mit Größen zwischen $0$ und $m$ und eine Regel (Normalspiel oder Misère). Gesucht ist für jede Position, ob der Zugberechtigte bei richtigem Spiel gewinnt, und wie sich die beiden Regeln
unterscheiden.

| Symbol | Bedeutung |
|---|---|
| $p = \{h_1, \dots, h_k\}$ | Position: Multimenge der Haufengrößen, $0 \le h_i \le m$ |
| $\mathrm{Opt}(p)$ | Folgepositionen: ein Haufen $h_i$ wird auf eine kleinere Größe $h_i' < h_i$ gesetzt |
| $\mathrm{P}_{\mathrm{N}},\ \mathrm{P}_{\mathrm{M}}$ | Verlustpositionen im Normalspiel bzw. in Misère (der Zugberechtigte verliert) |
| $\mathrm{N}_{\mathrm{N}},\ \mathrm{N}_{\mathrm{M}}$ | Gewinnpositionen im Normalspiel bzw. in Misère (der Zugberechtigte gewinnt) |
| $g,\ c$ | Zahl der Haufen mit $h_i \ge 2$ bzw. mit $h_i = 1$ |
| $\oplus$ | Nim-Summe (bitweises XOR) |

**Wahrheit (Rückwärtsinduktion).** Eine Position ohne Zug verliert im Normalspiel und gewinnt in Misère; sonst gewinnt sie genau dann, wenn eine Folgeposition verliert:

$$p \in \mathrm{P}_{\mathrm{N}} \iff \mathrm{Opt}(p) \subseteq \mathrm{N}_{\mathrm{N}} \qquad (\text{leere Menge: } p \in \mathrm{P}_{\mathrm{N}})$$

$$p \in \mathrm{P}_{\mathrm{M}} \iff \mathrm{Opt}(p) \neq \emptyset \ \text{und}\ \mathrm{Opt}(p) \subseteq \mathrm{N}_{\mathrm{M}}$$

**Regeln (hier gegen die Wahrheit gemessen).**

$$p \in \mathrm{P}_{\mathrm{N}} \iff h_1 \oplus \dots \oplus h_k = 0$$

$$p \in \mathrm{P}_{\mathrm{M}} \iff \big(g = 0 \ \wedge\ c \text{ ungerade}\big) \ \vee\ \big(g \ge 1 \ \wedge\ h_1 \oplus \dots \oplus h_k = 0\big)$$

**Zählung.** Es gibt $\binom{m+k}{k}$ Positionen und $(m+1)^k$ geordnete Startstellungen. Der Nenner des ersten Zuges (Misère-Gewinnstellungen mit Nim-Summe $\neq 0$) ist in Startstellungen für $k \ge 3$ nur bei $m + 1 = 2^j$ gleich (für $k = 1, 2$ gilt es für jedes $m$)

$$(m+1)^k - (m+1)^{k-1} - 2^{k-1},$$

der Zähler (falsche erste Normalzüge) ist $k\,(m-1)\,2^{k-1}$ in Startstellungen und $k\,(m-1)$ in Positionen (gemessen für $m = 1, 3, 7$ und $k \le 6$ bzw. für $m \le 11$).

**Kayles.** Aus einer Reihe der Länge $n$ werden $r \in \{1, 2\}$ benachbarte Pins entfernt; es bleiben zwei Reihen der Längen $a$ und $n - r - a$ mit $0 \le a \le \lfloor (n-r)/2 \rfloor$.

**Summe und Gleichheit.** $A + X$ legt die Spiele nebeneinander; gezogen wird in genau einer Komponente. Gleicher Normalwert ist hier gemessen als

$$A \equiv_{\mathrm{N}} B \iff A + B \in \mathrm{P}_{\mathrm{N}}.$$

Austauschbarkeit in Misère wäre $o_{\mathrm{M}}(A+X) = o_{\mathrm{M}}(B+X)$ für alle $X$ (nach Plambeck und Siegel die Grundlage der Misère-Quotienten; Lesestufe: Kurzfassung). Die Demo zählt Gegenbeispiele in einem gewählten Raster; sie berechnet keinen Quotienten.

**Literatur.** Bouton (1901/02) und Plambeck und Siegel (2008), siehe oben; beide nur in Zusammenfassung gelesen und vor Veröffentlichung am Original zu prüfen.
        """
    )

st.markdown("---")
st.caption(
    "Diese Demo ist Teil des Portfolios von [Sebastian Hanisch](https://sebastianhanisch.net) – "
    "Operations Research und Machine Learning ([Über mich](https://sebastianhanisch.net/ueber-mich.html)). "
    "Mehr zu den Demos: [Interaktive Demos](https://sebastianhanisch.net/demos.html)."
)

sync_query_params({key: st.session_state[key] for key in SETTING_SPECS})
