# Misère: wenn der letzte Zug verliert – Streamlit-Demo

**[→ Demo live ausprobieren](https://sebastianhanisch-misere-demo.streamlit.app/)**

Stück der Linie **Kombinatorische Spiele** in der „Konzepte“-Reihe für die Website „Sebastian Hanisch – Operations Research und Machine Learning“. Es ist die Kante 1 → 5 der Linie, ein **Kontrast** zur Nim-Summe-Demo (`nim-summe-demo`): dieselbe
Rückwärtsinduktion, aber eine andere Regel am Ende der Partie. Im Normalspiel verliert, wer nicht mehr ziehen kann; in Misère gewinnt er. Die Demo misst, wo die bekannte Nim-Summen-Regel dadurch kippt, wo nicht, und warum die Normalstrategie trotzdem ganze Partien verliert.
Benachbarte Stücke der Linie, nur benannt: `nim-summe-demo`, `grundy-wert-demo`, `endgame-tablebase-demo`. Die Spiele sind hier selbst das Vehikel, es gibt keine Kulisse aus Logistik oder Betrieb. Zufallsstellungen sind erfundene Daten (Zufalls-Seed), die Demo gibt keine Beratung.

Die Demo gehört zum Repository `github.com/sebastianhanisch-net/misere-demo`; die App-Adresse ist `sebastianhanisch-misere-demo` (noch nicht deployt).

## Warum dieses Problem

Nim hat k Haufen; ein Zug nimmt mindestens einen Stein aus genau einem Haufen. Im Normalspiel ist eine Position genau dann eine Verlustposition (P: der Zugberechtigte verliert), wenn die Nim-Summe (das XOR der Haufengrößen) 0 ist. In Misère, wo wer nicht ziehen kann gewinnt, gilt diese Regel
nur noch, solange mindestens ein Haufen mehr als einen Stein hat. Die Kernfrage der Demo: **Wo weichen die beiden Regeln voneinander ab, wie oft ist deshalb schon der erste Normalzug falsch, und was bedeutet das für eine ganze Partie?**
Die Antwort hat einen Haken, um den es in der Demo geht: Der Anteil falscher erster Züge fällt mit k (Startstellungen, m = 7: 100,0 %, 44,4 %, 16,2 %, 5,4 %, 1,7 %, 0,5 % für k = 1 bis 6) und ist erst ab etwa k = 4 klein, die Normalstrategie verliert aber in jeder Linie, wenn die Partie in einer Misère-Gewinnstellung mit mindestens einem Haufen ≥ 2 beginnt (aufgezählt, siehe B6).

## Befunde und Korrekturen

Abweichungen vom Plan und Funde beim Bau:

1. **„Gespiegelte Parität“ ist als Regel dieselbe wie die Normalregel.** Bei g = 0 (kein Haufen ≥ 2) ist die Nim-Summe gleich c mod 2; „(g = 0 und c gerade) oder (g ≥ 1 und Nim-Summe 0)“ fällt deshalb mit „Nim-Summe 0“ zusammen
   (aufgezählt für k = 1 bis 5, m = 7, `tests/test_branches.py`). Zwei Auswahlpunkte für dieselbe Regel wären kein zweiter Fehlertyp; die App bietet stattdessen **„Leeres Brett vergessen“** an: richtig bis auf die leere Position, die als Verlust gilt. Sie hat immer genau 1 Fehler.
2. **Das Preset „Marienbad 1-3-5-7“ hat keine Wirkung auf die Regeln:** Die Stellung ist in beiden Regeln eine Verlustposition. Es zeigt, dass die Misère-Regel dort nichts ändert (g = 3 und Nim-Summe 0). Das steht in der Preset-Hilfe.
3. **Der Zufalls-Seed betrifft nur die Zufallsstellung und den zufälligen Gegner in Experiment 4.** Alle Zählungen sind exakt und hängen nicht vom Zufalls-Seed ab.
4. **Der Kayles-Regler (Pins insgesamt) bleibt auch bei Nim bedienbar** (ohne Wirkung dort), statt zu verschwinden oder gesperrt zu sein; die Hilfe sagt es.
5. **Die Grundy-Folge und die Periodenfrage von Kayles gehören nicht in diese Demo.** Grundy-Werte kommen nur in den Orakel-Tests vor, und erst nach der Wahrheit der Rückwärtsinduktion.
6. **Falsch ⇔ „genau ein Haufen ≥ 2“ ist gemessen, nicht bewiesen.** Die Prüfzeile der App zählt Ausnahmen (0 in allen gemessenen Zellen); das ist eine Zählung bis k = 6, m = 11, keine allgemeine Aussage.

## Modell

* **Position:** Multimenge der Haufengrößen (sortiertes Tupel positiver Zahlen); Positionen mit k Haufen der Größen 0 bis m sind die Multimengen aus {0, …, m}; es gibt C(m + k, k) davon. Startstellungen sind die **geordneten** k-Tupel ((m + 1)^k), jeder Haufen unabhängig gleichverteilt.
* **Regeln:** Normalspiel (wer nicht ziehen kann, verliert) und Misère (wer nicht ziehen kann, gewinnt). N heißt: Der Zugberechtigte gewinnt bei richtigem Spiel; P: er verliert.
* **Wahrheit:** vollständige Rückwärtsinduktion über alle Positionen, nach der Steinzahl geordnet, ohne mex, ohne XOR, ohne Formel. XOR, Regeln und Formeln werden erst danach gegen diese Wahrheit gelegt.
* **g und c:** g Haufen mit mindestens 2 Steinen, c Haufen mit genau 1 Stein. **Misère-Regel (aus der Literatur, Zusammenfassung gelesen, vor Veröffentlichung am Original prüfen):** P genau dann, wenn (g = 0 und c ungerade) oder (g ≥ 1 und Nim-Summe 0). Hier wird sie nur gemessen.
* **Kayles:** Eine Reihe aus n Pins; ein Zug nimmt 1 oder 2 benachbarte Pins einer Reihe und teilt sie so in höchstens zwei Reihen. Positionen sind Multimengen der Reihenlängen.
* **Summen:** A + X legt zwei Spiele nebeneinander; gezogen wird in genau einer Komponente. „Gleicher Normalwert“ ist gemessen als: A + B ist im Normalspiel P (ohne XOR, ohne mex).
* Die Formeln stehen im Expander „📐 Mathematische Formulierung“ der App.

## Methodik

Fünf Experimente, überwiegend live mit den Reglern k (1 bis 8), m (1 bis 11), Zufalls-Seed und, bei Kayles, den Pins (1 bis 30); eingefroren sind das Raster des ersten Zugs und die Kayles-Einzelreihen, fest ist das Summenraster in Experiment 5. Jede Tabelle nennt Zähler, Nenner, Verfahren und Regel:

1. **Dieselbe Stellung, zwei Regeln:** Positionen (Multimengen) mit anderem Ausgang in Misère als im Normalspiel; bei Kayles nach Pinzahl und die eingefrorenen Einzelreihen bis n = 40.
2. **Die Regel und ihr Prüfer:** vier Regeln (richtig, Normalregel in Misère, Leeres Brett vergessen, zu frühe Umschaltung) gegen die Wahrheit.
3. **Der erste Zug:** Anteil falscher erster Normalzüge. Nenner: Misère-Gewinnstellungen mit Nim-Summe ≠ 0; ein Normalzug heißt falsch, wenn er dem Gegner in Misère eine Gewinnstellung gibt. Zwei Zähleinheiten: Startstellungen (geordnet) und Positionen (Multimengen). Das Raster k = 1 bis 6, m = 7 und 11 ist eingefroren (`mis_reference.json`, Erzeuger `tools/mis_make_tables.py`, Prüfung `--check` und `tests/test_claims.py`).
4. **Die ganze Partie:** A beginnt und zieht nur Normalzüge (Nim-Summe 0), B zieht beliebig; aufgezählt werden **alle Linien** (jede Wahl von B, jede erlaubte Wahl von A). Dazu die gespielte Partie mit Fehlzug-Protokoll gegen einen von drei Gegnern.
5. **Summierbarkeit:** gleicher Normalwert, aber in Misère verschieden, gezählt in einem festen Raster: Nim 21 Teilspiele (höchstens zwei Haufen der Größen 1 bis 5), Kayles Reihen 1 bis 12 mit 49 Kontexten. Dazu das Bit „alle Haufen ≤ 1“.

## Befunde (gemessen, keine Behauptungen)

Jede Zahl steht in `tests/test_claims.py` und wird dort aus der Wahrheit neu gerechnet. Zähleinheit, wenn nicht anders gesagt: Positionen (Multimengen).

| Nr. | Frage | Befund | Test |
|---|---|---|---|
| B1 | Stimmen die beiden Regeln mit der Wahrheit? | Normalregel (Nim-Summe 0) im Normalspiel und die Misère-Regel (g, c, Nim-Summe) in Misère: 0 Fehler an jeder Position für k = 1 bis 6, m = 7 und m = 11 | `test_b1_*` |
| B2 | Wo weicht Misère vom Normalspiel ab? | Genau an den Positionen ohne Haufen ≥ 2, das sind k + 1 (die leere eingeschlossen); k = 3, m = 7: **4 von 120** Positionen | `test_b2_*` |
| B3 | Wie viele Verlustpositionen gibt es? | Normalspiel minus Misère: 1 bei geraden k, 0 bei ungeraden; geordnet für m = 7 in beiden Regeln 8^(k−1) | `test_b3_*` |
| B4 | Wie oft ist der erste Normalzug falsch? | Raster unten; k = 3, m = 7: **72 von 444** Startstellungen (16,2 %) | `test_b4_*` |
| B5 | Wann ist er falsch? | Genau dann, wenn nur ein Haufen ≥ 2 ist (0 Ausnahmen, 0 gemischte Fälle in allen 12 Zellen); Zähler k(m − 1) Positionen, k(m − 1)·2^(k−1) Startstellungen | `test_b5_*` |
| B6 | Und die ganze Partie? | A mit der Normalstrategie verliert **in jeder Linie**, wenn die Misère-Gewinnstellung ≥ 1 Haufen ≥ 2 hat; bei lauter Einsern (gerade Zahl) gewinnt A in jeder Linie. k = 3, m = 7: erster Zug in 18 von 103 Stellungen falsch (17,5 %), ganze Partie in 103 von 103 verloren (100,0 %); k = 5, m = 11: Klassen 3 / 50 / 4 031 | `test_b6_*` |
| B7 | Summierbarkeit in Nim | Raster: 210 Paare, 24 mit gleichem Normalwert, 504 Tripel (A, B, X): im Normalspiel 0 Abweichungen, in Misère **30** (474 stimmen überein, 12 mit A, B, X nichtleer); bei gleichem Normalwert und gleichem Bit „alle ≤ 1“: 0 Abweichungen (14 Paare) | `test_b7_*` |
| B8 | Das kleinste Beispiel | (2,2) ist im Normalspiel gleich 0, in Misère aber weder gleich 0 noch gleich einem Einzelhaufen der Größe 1 bis 7 (der Kontext trennt sie); (1) und (2,3) haben gleichen Normalwert und trennen sich im Kontext (1) | `test_b8_*`, `test_b7_kleinstes_*` |
| B9 | Summierbarkeit in Kayles | Raster: 66 Paare, 10 gleich, 490 Tripel, Normalspiel 0, Misère **38** (452 stimmen überein); das Bit genügt nicht: 8 Paare mit gleichem Bit, 30 Tripel weichen ab | `test_b9_*` |
| B10 | Kayles-Positionen | Einzelreihen bis n = 40 sind in Misère genau bei n = 1, 4, 9, 12, 20 P (im Normalspiel nur n = 0); Positionen mit 1 bis T Pins, davon abweichend: T = 10: **26 von 138** (10 mit allen Reihen ≤ 1, 16 mit einer Reihe ≥ 2); T = 26: 289 von 11 731; T = 30: 451 von 28 628 | `test_b10_*` |
| B11 | Größe der Live-Rechnung | k = 8, m = 11: 75 582 Positionen; Kayles T = 30: 28 629 Positionen mit der leeren (Zählungen, keine Zeiten) | `test_b11_*` |

**Der erste Zug im Raster** (Startstellungen, geordnet; Zähler: falsche erste Normalzüge, Nenner: Misère-Gewinnstellungen mit Nim-Summe ≠ 0; Regel: Misère):

| k | m = 7 | m = 11 |
|---|---|---|
| 1 | 6 von 6 (100,0 %) | 10 von 10 (100,0 %) |
| 2 | 24 von 54 (44,4 %) | 40 von 130 (30,8 %) |
| 3 | 72 von 444 (16,2 %) | 120 von 1 612 (7,4 %) |
| 4 | 192 von 3 576 (5,4 %) | 320 von 19 384 (1,7 %) |
| 5 | 480 von 28 656 (1,7 %) | 800 von 233 200 (0,3 %) |
| 6 | 1 152 von 229 344 (0,5 %) | 1 920 von 2 798 560 (0,1 %) |

In Positionen (Multimengen) sind es k(m − 1) von je einem anderen Nenner, zum Beispiel k = 3, m = 7: 18 von 103 (17,5 %); k = 4, m = 7: 8,6 %; k = 5, m = 7: 4,3 %; k = 6, m = 7: 2,4 %; k = 3, m = 11: 8,9 %; k = 5, m = 11: 1,2 %.
Der geschlossene Nenner (m + 1)^k − (m + 1)^(k−1) − 2^(k−1) gilt für k ≥ 3 nur, wenn m + 1 eine Zweierpotenz ist (getestet für m = 1, 3, 7; für k = 1 und 2 gilt er für jedes m von 1 bis 11); bei m = 11 und k = 3 stimmt er nicht (1 580 gegen gemessene 1 612).

**Negativbefund neben dem Anteil falscher erster Züge:** Derselbe Nenner (Positionen, k = 3, m = 7) liefert 17,5 % falsche erste Züge und 100,0 % verlorene Partien. Wer nur den ersten Zug zählt, sieht 17,5 % statt 100,0 %. In der Voreinstellung (1,2,2) ist der erste Normalzug (auf (2,2)) sogar richtig; der erste Fehlzug von A kommt erst im dritten Zug der Partie (`test_b6_voreinstellung_*`).

## Ehrliche Grenzen

* **Nur Nim und Kayles, endlich viele Haufen,** vollständige Rückwärtsinduktion. Andere Spiele sind nicht gemessen. Die Raster reichen bis k = 8 Haufen, m = 11 und 30 Pins; darüber hinaus gilt keine Aussage, auch nicht „es bleibt so“.
* **Die Startverteilung ist festgelegt:** jeder Haufen unabhängig gleichverteilt in 0 bis m. Die Anteile falscher erster Züge gelten für sie; andere Startverteilungen sind nicht gemessen.
* **Die Partie-Aussage (B6) ist aufgezählt, nicht allgemein bewiesen:** gezählt in den Zellen k = 2 bis 6 bei m = 7 sowie (3, 11) und (5, 11) (`tests/test_claims.py`), und in den Tabellen der App für jede gewählte Zelle. Für Kayles ist sie nicht gemessen.
* **Die Summierbarkeits-Zahlen (B7, B9) sind Zählungen eines gewählten Rasters,** keine Häufigkeiten unter Zufallsspielen. Ein einziger trennender Kontext genügt als Gegenbeispiel; dass man in einem Raster keinen findet, zeigt keine Gleichheit.
* **Misère-Quotienten (Plambeck und Siegel; Lesestufe: Kurzfassung, Original nicht eingesehen) sind nicht gerechnet:** „Misère-Spiele haben keinen Grundy-Wert“ wäre nach dieser Kurzfassung zu stark, denn Quotienten verallgemeinern die Idee. Die Demo zählt nur Gegenbeispiele in einem Raster.
* **Dawson's Kayles und größere Oktalspiele** kommen nicht vor.
* **Keine Laufzeitangaben:** Wie lange die größte Rechnung (k = 8, m = 11) in der Cloud dauert, ist nicht gemessen; die App zeigt dafür einen Hinweis beim Rechnen.

## Verifikation

* **Kern gegen Handrechnung** (`tests/test_algorithm.py`, 44 Tests): Mini-Instanzen von Hand begründet (leer, (1), (2), (1,1), (2,2), (1,2,3), (1,3,5,7) in beiden Regeln), Optionen, Gewichte, Zerlegungszahlen p(10) = 42, p(26) = 2 436, p(30) = 5 604, Kayles-Reihe 8.
* **Orakel gegen die Definition** (`tests/test_oracle_misere.py`, 31 Tests): Der Kern gegen zwei andere Verfahren (Vorwärtsrekursion über geordnete Tupel; Rückwärtsanalyse mit Vorgängerlisten), Kayles gegen Bitmasken bis n = 16, die Regeln gegen die Wahrheit, schnelle Normalzüge gegen Filtern aller Optionen, alle Linien der Partie gegen die rohe Aufzählung, Grundy-Werte von Kayles erst nach der Wahrheit.
* **Aussagen** (`tests/test_claims.py`, 126 Tests): jede Zahl dieser README; die eingefrorenen Raster gegen die Neuberechnung.
* **Zweige** (`tests/test_branches.py`, 14 Tests): jede falsche Regel weicht irgendwo ab, die richtige nirgends; Strategien und Gegner geben verschiedene Partien.
* **Randfälle** (`tests/test_edge_cases.py`, 17 Tests): k = 1, m = 1, leere Position, Nenner 0, Kayles T = 1, größte Instanz.
* **Urteile** (`tests/test_verdicts.py`, 53 Tests): jeder Urteilszweig gegen die Wahrheit.
* **Eingaben** (`tests/test_scenario.py`, 18 Tests): Haufenlisten, Zufallsstellung und Summengrenzen an den Rändern.
* **Presets** (`tests/test_presets.py`, 11 Tests): Permalink, Begrenzung, Preset setzt jeden Regler.
* **Layout** (`tests/test_layout.py`, 25 Tests): fester Kopf, Schnellstart, jeder Regler steht in der Preset-Hervorhebung.
* **Oberfläche** (`tests/test_app.py`, 30 Tests): AppTest für Standard, jedes Preset, jede Auswahloption, jeden Regler an seinen Rändern, die größte und die kleinste Kombination, beide Knöpfe.
* **Footer** (`tests/test_footer.py`, 2 Tests).
* **Eigene Kopie von SplitMix64:** `mis_rng.py` mit gespeichertem Hash (`tests/test_rng_copy.py`, 3 Tests).
* **Modul-Neuladen:** `modul_frisch.py` (`tests/test_modul_frisch.py`, 16 Tests).
* **Laufzeit-Importe:** (`tests/test_runtime_imports.py`, 1 Test).
* **Laufzeiten:** Die Tests hängen nicht an Laufzeiten.

Insgesamt **391 Tests**, alle ohne Netz und ohne Zufall in den Zählungen.

## Literatur

Alle Angaben aus der Literatur, Zusammenfassung gelesen, vor Veröffentlichung am Original prüfen; kein Volltext gelesen.

* C. L. Bouton: Nim, a game with a complete mathematical theory. *Annals of Mathematics* (2) 3 (1901/02), S. 35–39 (Normalregel; Lesestufe: Zusammenfassung in einem Nachschlagewerk).
* T. E. Plambeck und A. N. Siegel: Misère quotients for impartial games. *Journal of Combinatorial Theory, Series A* (2008), S. 593–622 (Lesestufe: Kurzfassung).
* Misère-Regel für Nim und Kayles-Einzelreihen: Nachschlagewerk-Artikel „Nim“ und „Kayles“ (Zusammenfassung); die Zahlen dieser Demo sind nicht aus der Literatur übernommen, sondern gerechnet.

## Dateistruktur

| Datei | Zweck |
|---|---|
| `.github/workflows/tests.yml` | CI: Push, Pull Request, wöchentlicher Canary |
| `.gitignore` | venv, Caches, Streamlit-Secrets |
| `.streamlit/config.toml` | Streamlit-Einstellungen (keine Nutzungsstatistik, kein `server.port`) |
| `app.py` | Streamlit-App: Kopf, Stellung, fünf Experimente, Grenzen, Formulierung |
| `mis_algorithm.py` | Kern: Rückwärtsinduktion (Nim, Kayles), Regeln, erster Zug, Linienaufzählung, Partie, Summenraster |
| `mis_constants.py` | Regler-Grenzen, Auswahllisten, Farben, Presets |
| `mis_evaluation.py` | Kennzahlen, Urteilssätze (reine Funktionen), Tabellenzeilen |
| `mis_layout.py` | Fester Kopf (Stylesheet) |
| `mis_presets.py` | Permalink, Presets (Schnellstart, aktives Preset hervorgehoben), Zufalls-Seed-Knopf |
| `mis_reference.json` | eingefrorene Raster (erster Zug k = 1 bis 6, m = 7 und 11; Kayles-Einzelreihen bis 40) |
| `mis_rng.py` | SplitMix64 (unveränderte Kopie, Hash im Test) |
| `mis_scenario.py` | Eingaben lesen (Haufenlisten, Reihenlisten), Summengrenzen |
| `mis_visualization.py` | Plotly-Abbildungen (Achsen gesperrt) |
| `modul_frisch.py` | lädt nach einem Update die Hilfsmodule neu (Streamlit-Cloud) |
| `requirements-dev.txt` | Laufzeit plus pytest |
| `requirements.txt` | Laufzeit-Bibliotheken (ungepinnt) |
| `tools/mis_make_tables.py` | Erzeuger und Prüfung (`--write`, `--check`) der eingefrorenen Raster |
| `tests/` | 391 Tests: Kern, Orakel, Aussagen, Zweige, Randfälle, Urteile, Eingaben, Presets, Layout, AppTest, Footer, Laufzeit-Importe |

## Bewusst nicht umgesetzt

* **Misère-Quotienten und Spiele mit größerem Quotienten:** Das wäre ein eigenes Stück; hier sind Gegenbeispiele gezählt, kein Quotient gerechnet.
* **Dawson's Kayles, Oktalspiele, Grundy-Folge und Perioden:** gehören zu anderen Stücken der Linie.
* **Andere Startverteilungen und k > 8, m > 11:** nicht gemessen; die Regler enden dort, wo die Live-Rechnung noch in einigen Sekunden läuft.
* **Kayles-Partien gegen Gegner:** Die Aufzählung aller Linien ist nur für Nim gebaut.
* **Rechnen im Browser ohne Zwischenspeicher:** Die Wahrheitstabellen liegen im Zwischenspeicher der Sitzung; nach einem Neustart der App werden sie neu gerechnet.

## Lokal ausführen

```bash
python3 -m venv venv
source venv/bin/activate          # Windows: venv\Scripts\activate

pip install -r requirements.txt
streamlit run app.py
```

## Tests ausführen

```bash
pip install -r requirements-dev.txt
pytest tests/ -v
python tools/mis_make_tables.py --check    # eingefrorene Raster gegen die Neuberechnung
```

Gebaut mit Streamlit, Plotly und NumPy.

---

Diese Demo ist Teil des Portfolios von [Sebastian Hanisch](https://sebastianhanisch.net) – Operations Research und Machine Learning ([Über mich](https://sebastianhanisch.net/ueber-mich.html)). Mehr zu den Demos: [Interaktive Demos](https://sebastianhanisch.net/demos.html).
