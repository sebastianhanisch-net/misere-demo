"""Konstanten: Regler-Grenzen, feste Annahmen, Farben und Presets.

Rechenaufwand an den Reglergrenzen (gemessen in tests/test_claims.py nur als Zählung, nie als Zeit):
* Nim k Haufen der Größen 0 bis m: C(m + k, k) Positionen, je Position bis zu k·m Optionen; bei k = 8, m = 11 sind das 75 582 Positionen.
* Kayles bis T Pins: die Zahl der Zerlegungen aller n ≤ T, bei T = 30 sind das 28 629 Positionen.
* Die Tabelle der ganzen Partie (Experiment 4) zählt je Position beide Spieler und wächst wie die Positionszahl."""

K_MIN, K_MAX, DEFAULT_K = 1, 8, 3          # Zahl der Nim-Haufen (Positionen: C(m + k, k))
M_MIN, M_MAX, DEFAULT_M = 1, 11, 7         # größte Haufengröße
T_MIN, T_MAX, DEFAULT_T = 1, 30, 10        # Kayles: höchstens so viele Pins insgesamt
SEED_MAX, DEFAULT_SEED = 999999, 35        # Zufalls-Seed (nur für Zufallsstellung und zufälligen Gegner)
TEXT_MAX = 40                              # längste zugelassene Eingabe einer Haufenliste
HAUFEN_MAX = K_MAX                         # Eingaben: höchstens so viele Haufen je Summe
HAUFEN_GROESSE_MAX = M_MAX                 # Eingaben: Haufen höchstens so groß
EINZELREIHEN_MAX = 40                      # eingefrorene Einzelreihen Kayles (tools/mis_make_tables.py)
RASTER_K = (1, 2, 3, 4, 5, 6)              # eingefrorenes Raster „erster Zug“
RASTER_M = (7, 11)
SPINNER_AB_POSITIONEN = 20000              # darüber zeigt die App beim Rechnen einen Hinweis

SPIELE = ("Nim", "Kayles")
QUELLEN_STELLUNG = ("Eingabe", "Zufall (Zufalls-Seed)")
MASSE = ("Startstellungen (geordnet)", "Positionen (Multimengen)")
REGEL_NAMEN = ("Richtige Misère-Regel", "Normalregel in Misère", "Leeres Brett vergessen", "Zu frühe Umschaltung")
STRATEGIEN_A = ("Normalstrategie (Nim-Summe 0)", "Richtige Misère-Strategie")
GEGNER_B = ("Richtig (Misère)", "Zufällig (Zufalls-Seed)", "Immer größter Haufen")

STELLUNG_STANDARD = "1,2,2"
SUMME_STANDARD = {"a": "1", "b": "2,3", "x": "1"}   # Nim: gleicher Normalwert (1), aber (1)+(1) und (2,3)+(1) haben in Misère verschiedene Ausgänge

COLOR_NORMAL = "#4c78a8"       # Normalspiel
COLOR_MISERE = "#2F6B65"       # Misère
COLOR_ABWEICHUNG = "#d9822b"   # Ausgang in beiden Regeln verschieden
COLOR_GRAU = "rgba(150,150,150,0.55)"
COLOR_HELL = "rgba(150,150,150,0.18)"
COLOR_BEIDE_N = "#e6e6e6"      # Gitter: in beiden Regeln N
COLOR_BEIDE_P = "#a9c1dc"      # Gitter: in beiden Regeln P

PRESETS = {
    "Zwei große Haufen (1,2,2)": {"k": 3, "m": 7, "stellung": "1,2,2", "spiel": "Nim"},
    "Ein großer Haufen (2,1,1)": {"k": 3, "m": 7, "stellung": "2,1,1", "spiel": "Nim"},
    "Nur Einser (1,1,1,1)": {"k": 4, "m": 7, "stellung": "1,1,1,1", "spiel": "Nim"},
    "Marienbad 1-3-5-7": {"k": 4, "m": 7, "stellung": "1,3,5,7", "spiel": "Nim"},
    "Kayles 10 Pins": {"k": 3, "m": 7, "stellung": "1,2,2", "spiel": "Kayles", "t": 10},
}
PRESET_HELP = {
    "Zwei große Haufen (1,2,2)": "Die Falle der Normalstrategie: Sie macht hier den richtigen ersten Zug (auf (2,2)) und verliert trotzdem jede Partie. Misère-Gewinnstellung mit zwei großen Haufen.",
    "Ein großer Haufen (2,1,1)": "Genau ein Haufen mit mehr als einem Stein: Der Normalzug (den großen Haufen leeren) ist in Misère falsch, richtig ist (1,1,1).",
    "Nur Einser (1,1,1,1)": "Nur Haufen mit einem Stein, gerade Zahl: Normalspiel Verlust, Misère Gewinn. Hier gewinnt auch die Normalstrategie jede Partie.",
    "Marienbad 1-3-5-7": "Preset ohne Effekt: Die klassische Stellung ist in beiden Regeln eine Verluststellung für den, der zieht; die Regeln unterscheiden sich hier nicht.",
    "Kayles 10 Pins": "Experiment 1 mit Kayles statt Nim: bis zu 10 Pins insgesamt, ein Zug nimmt 1 oder 2 benachbarte Pins.",
}
