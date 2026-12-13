"""Kennzahlen und Verdikte der Experimente. Jedes Verdikt ist eine reine Funktion `verdict_*(...) -> (Art, Text)`; die App ruft `getattr(st, Art)(Text)`,
tests/test_verdicts.py prüft Schwellen und jede Zahl im Text an handgesetzten Werten (DEMO-PLAYBOOK §12).

Wortwahl (nie mischen): „Position“ = Multimenge (C(m + k, k) Stück), „Startstellung“ = geordnetes k-Tupel ((m + 1)^k Stück, jeder Haufen unabhängig
gleichverteilt in 0 bis m). N = der Zugberechtigte gewinnt, P = er verliert; jede Zahl nennt die Regel (Normalspiel oder Misère)."""

import json
from dataclasses import dataclass
from functools import lru_cache
from pathlib import Path

import mis_algorithm as A
import mis_constants as C

REFERENZ = Path(__file__).resolve().parent / "mis_reference.json"


# ======================================================================================= Formatierung
def fmt_int(n: int) -> str:
    """Tausendergruppen mit geschütztem Leerzeichen: 28 656."""
    return f"{n:,}".replace(",", " ")


def fmt_pct(zaehler: int, nenner: int, stellen: int = 1) -> str:
    """Prozent mit Dezimalkomma; ohne Nenner gibt es keinen Anteil."""
    if nenner <= 0:
        return "–"
    return f"{100 * zaehler / nenner:.{stellen}f}".replace(".", ",") + " %"


def fmt_pos(p) -> str:
    """Position als „(1,2,2)“; die leere Position heißt „leer“."""
    return "(" + ",".join(str(h) for h in p) + ")" if p else "leer"


def ausgang_wort(gewinnt: bool) -> str:
    return "N" if gewinnt else "P"


@lru_cache(maxsize=1)
def lade_referenz() -> dict:
    """Die eingefrorenen Raster (Erzeuger und Prüfung: tools/mis_make_tables.py)."""
    return json.loads(REFERENZ.read_text(encoding="utf-8"))


# ======================================================================================= Die gewählte Stellung
@dataclass(frozen=True)
class StellungFakten:
    haufen: tuple[int, ...]
    position: A.Position
    nim_summe: int
    g: int
    c: int
    normal_gewinnt: bool
    misere_gewinnt: bool
    normalzug: A.Position | None         # erste Folgeposition auf Nim-Summe 0, None bei Nim-Summe 0 (dort ist jeder Zug „beliebig“)
    normalzug_richtig: bool | None       # ist sie in Misère eine Verlustposition des Gegners? (None ohne Normalzug)
    richtiger_zug: A.Position | None     # erste Folgeposition, die in Misère dem Gegner eine Verlustposition gibt (None ohne Gewinnstellung)


def stellung_fakten(haufen: tuple[int, ...], memos: dict) -> StellungFakten:
    p = A.norm(haufen)
    normal = A.ausgang("Nim", p, False, memos)
    misere = A.ausgang("Nim", p, True, memos)
    nz = A.normalzuege(p)[0] if A.xor_alle(p) != 0 else None
    nz_richtig = None if nz is None else (not A.ausgang("Nim", nz, True, memos))
    richtig = None
    for q in A.optionen_nim(p):
        if not A.ausgang("Nim", q, True, memos):
            richtig = q
            break
    return StellungFakten(tuple(haufen), p, A.xor_alle(p), A.groesse_g(p), A.einser_c(p), normal, misere, nz, nz_richtig, richtig)


def verdict_stellung(f: StellungFakten) -> tuple[str, str]:
    """Kernfrage: Wie geht die gewählte Stellung in beiden Regeln aus, und ist der Normalzug in Misère richtig?"""
    kopf = (f"Stellung {fmt_pos(f.position)} (Nim-Summe {f.nim_summe}, g = {f.g} Haufen ≥ 2, c = {f.c} Einserhaufen): "
            f"Normalspiel **{ausgang_wort(f.normal_gewinnt)}**, Misère **{ausgang_wort(f.misere_gewinnt)}** (N: der Zugberechtigte gewinnt, P: er verliert).")
    if not f.position:
        return "warning", kopf + " Die Regeln weichen ab: Ohne Stein hat der Zugberechtigte keinen Zug; im Normalspiel verliert er, in Misère gewinnt er, weil der Vorgänger den letzten Stein nehmen musste."
    teile = [kopf]
    teile.append("Die Regeln stimmen in dieser Stellung überein." if f.normal_gewinnt == f.misere_gewinnt else "Die Regeln weichen in dieser Stellung ab.")
    if f.normalzug is None:
        teile.append("Bei Nim-Summe 0 hat die Normalstrategie keinen Zug auf Nim-Summe 0; jeder Zug ist für sie beliebig.")
    elif f.misere_gewinnt:
        wirkung = ("**richtig**: er gibt dem Gegner in Misère eine Verlustposition" if f.normalzug_richtig
                   else "**falsch**: er gibt dem Gegner in Misère eine Gewinnstellung")
        teile.append(f"Der erste Normalzug (auf Nim-Summe 0) führt auf {fmt_pos(f.normalzug)} und ist in Misère {wirkung}.")
    else:
        teile.append("In Misère verliert hier jeder Zug gegen richtiges Spiel.")
    if f.richtiger_zug is not None:
        teile.append(f"Ein richtiger Misère-Zug führt auf {fmt_pos(f.richtiger_zug)}.")
    return ("info" if f.normal_gewinnt == f.misere_gewinnt else "warning"), " ".join(teile)


# ======================================================================================= Experiment 1: dieselbe Stellung, zwei Regeln
@dataclass(frozen=True)
class Vergleich:
    spiel: str
    positionen: int
    beide_p: int
    beide_n: int
    nur_normal_p: int      # Normalspiel P, Misère N
    nur_misere_p: int      # Normalspiel N, Misère P
    alle_le1: int          # abweichende Positionen, in denen kein Haufen/keine Reihe mehr als 1 hat
    ge2: int               # abweichende Positionen mit mindestens einem Haufen/einer Reihe ≥ 2
    p_normal: int
    p_misere: int
    abweichende: tuple[A.Position, ...]

    @property
    def abweichend(self) -> int:
        return self.nur_normal_p + self.nur_misere_p


def vergleiche(spiel: str, wahr_normal: dict, wahr_misere: dict, ohne_leer: bool = False) -> Vergleich:
    """Zählt die Positionen nach dem Paar (Ausgang Normalspiel, Ausgang Misère). ``ohne_leer``: die leere Position nicht mitzählen (Kayles)."""
    bp = bn = nnp = nmp = le1 = ge2 = pn = pm = 0
    abw = []
    for p, n in wahr_normal.items():
        if ohne_leer and not p:
            continue
        s = wahr_misere[p]
        pn += not n
        pm += not s
        if not n and not s:
            bp += 1
        elif n and s:
            bn += 1
        else:
            if not n:
                nnp += 1
            else:
                nmp += 1
            abw.append(p)
            if A.groesse_g(p) == 0:
                le1 += 1
            else:
                ge2 += 1
    return Vergleich(spiel, bp + bn + nnp + nmp, bp, bn, nnp, nmp, le1, ge2, pn, pm, tuple(sorted(abw, key=lambda q: (sum(q), q))))


def verdict_regelwechsel(v: Vergleich, k: int | None = None, m: int | None = None, pins_max: int | None = None) -> tuple[str, str]:
    """Experiment 1. Nim: ``k`` und ``m``; Kayles: ``pins_max`` (Positionen mit 1 bis pins_max Pins, die leere nicht mitgezählt)."""
    if v.spiel == "Nim":
        kopf = f"Nim, {k} Haufen der Größen 0 bis {m}: "
        einheit = "Positionen (Multimengen)"
    else:
        kopf = f"Kayles, 1 bis {pins_max} Pins insgesamt (die leere Position nicht mitgezählt): "
        einheit = "Positionen (Multimengen der Reihenlängen)"
    text = (f"{kopf}**{v.abweichend} von {fmt_int(v.positionen)}** {einheit} haben in Misère einen anderen Ausgang als im Normalspiel; "
            f"{v.alle_le1} davon mit allen {'Haufen' if v.spiel == 'Nim' else 'Reihen'} ≤ 1, {v.ge2} mit mindestens "
            f"{'einem Haufen' if v.spiel == 'Nim' else 'einer Reihe'} ≥ 2.")
    if v.spiel == "Nim" and k is not None and v.abweichend == v.alle_le1 == k + 1:
        text += f" Das sind genau die k + 1 = {k + 1} Positionen, in denen kein Haufen mehr als einen Stein hat (die leere eingeschlossen)."
    if v.spiel == "Kayles" and v.ge2 > 0:
        text += " Anders als bei Nim weichen hier also auch Positionen mit einer Reihe ≥ 2 ab."
    return "info", text


def tabellenzeilen(spiel: str, wahr_normal: dict, wahr_misere: dict, positionen) -> list[dict]:
    """Zeilen für die Anzeige: Position, Nim-Summe (nur Nim), beide Ausgänge, Abweichung."""
    zeilen = []
    for p in positionen:
        n, s = wahr_normal[p], wahr_misere[p]
        z = {"Position": fmt_pos(p)}
        if spiel == "Nim":
            z["Nim-Summe"] = A.xor_alle(p)
        z["g"] = A.groesse_g(p)
        z["Normalspiel"] = ausgang_wort(n)
        z["Misère"] = ausgang_wort(s)
        z["weicht ab"] = "ja" if n != s else ""
        zeilen.append(z)
    return zeilen


def kayles_nach_pins(wahr_normal: dict, wahr_misere: dict, pins_max: int) -> list[dict]:
    """Je Pinzahl 1 bis pins_max: Positionen, abweichende, davon mit allen Reihen ≤ 1."""
    rows = {n: [0, 0, 0] for n in range(1, pins_max + 1)}
    for p, n in wahr_normal.items():
        if not p:
            continue
        r = rows[sum(p)]
        r[0] += 1
        if n != wahr_misere[p]:
            r[1] += 1
            r[2] += A.groesse_g(p) == 0
    return [{"Pins": n, "Positionen": r[0], "weichen ab": r[1], "davon alle Reihen ≤ 1": r[2]} for n, r in rows.items()]


def einzelreihen_aus_referenz() -> dict:
    ref = lade_referenz()["einzelreihen"]
    return {"n_max": ref["n_max"], "normal": ref["normal"], "misere": ref["misere"]}


def misere_p_einzelreihen(ref: dict) -> list[int]:
    return [n for n in range(1, ref["n_max"] + 1) if ref["misere"][n] == "P"]


# ======================================================================================= Experiment 2: die Regel und ihr Prüfer
@dataclass(frozen=True)
class Regelpruefung:
    regel: str
    k: int
    m: int
    positionen: int
    fehler: int
    nur_alle_le1: bool          # die Fehlerpositionen sind genau die Positionen mit allen Haufen ≤ 1
    beispiele: tuple[A.Position, ...]
    frueh_formel: int           # (m − 1)·⌊k/2⌋


def pruefe_regel(regel: str, k: int, m: int, wahr_misere: dict) -> Regelpruefung:
    falsch = A.regelfehler(A.REGELN[regel], wahr_misere)
    le1 = {p for p in wahr_misere if A.groesse_g(p) == 0}
    return Regelpruefung(regel, k, m, len(wahr_misere), len(falsch), bool(falsch) and set(falsch) == le1,
                         tuple(sorted(falsch, key=lambda q: (sum(q), q))[:3]), (m - 1) * (k // 2))


def verdict_regel(r: Regelpruefung) -> tuple[str, str]:
    """Experiment 2: Fehlerzahl gegen die Rückwärtsinduktion (Misère) für k Haufen der Größen 0 bis m."""
    if r.fehler == 0:
        if r.regel == C.REGEL_NAMEN[0]:
            return "success", f"**{r.regel}**: 0 Fehler an allen {fmt_int(r.positionen)} Positionen (k = {r.k}, m = {r.m}, Misère-Ausgang gegen die Rückwärtsinduktion)."
        return "info", (f"**{r.regel}**: 0 Fehler an allen {fmt_int(r.positionen)} Positionen (k = {r.k}, m = {r.m}): Bei dieser Wahl ist die Regel von der richtigen "
                        "nicht zu unterscheiden, der abweichende Zweig greift hier nie.")
    text = f"**{r.regel}**: **{r.fehler} von {fmt_int(r.positionen)}** Positionen falsch (k = {r.k}, m = {r.m}, Misère-Ausgang gegen die Rückwärtsinduktion); zum Beispiel {', '.join(fmt_pos(p) for p in r.beispiele)}."
    if r.regel == C.REGEL_NAMEN[2] and r.fehler == 1 and r.beispiele == ((),):
        text += " Das ist genau die leere Position: Dort kann der Zugberechtigte nicht ziehen und gewinnt in Misère."
    elif r.nur_alle_le1 and r.fehler == r.k + 1:
        text += f" Das sind genau die k + 1 = {r.k + 1} Positionen, in denen kein Haufen mehr als einen Stein hat."
    if r.regel == C.REGEL_NAMEN[3] and r.fehler == r.frueh_formel:
        text += f" Die Fehlerzahl ist (m − 1)·⌊k/2⌋ = {r.frueh_formel}."
    return "warning", text


# ======================================================================================= Experiment 3: der erste Zug
def verdict_erster_zug(e: A.ErsterZug, masz: str) -> tuple[str, str]:
    """Experiment 3: Anteil falscher erster Normalzüge. Nenner immer: Misère-Gewinnstellungen mit Nim-Summe ≠ 0."""
    geordnet = masz == C.MASSE[0]
    nenner = e.nenner_ordnet if geordnet else e.nenner_positionen
    falsch = e.falsch_ordnet if geordnet else e.falsch_positionen
    if nenner == 0:
        return "info", (f"k = {e.k}, m = {e.m}: Es gibt keine Misère-Gewinnstellung mit Nim-Summe ≠ 0 (alle Haufen ≤ 1), also keinen ersten Normalzug zu prüfen.")
    einheit = (f"geordneten Startstellungen (jeder der {e.k} Haufen unabhängig gleichverteilt in 0 bis {e.m})" if geordnet
               else "Positionen (Multimengen)")
    text = (f"k = {e.k}, m = {e.m}: Der erste Normalzug (auf Nim-Summe 0) ist in **{fmt_int(falsch)} von {fmt_int(nenner)}** {einheit} falsch ({fmt_pct(falsch, nenner)}); "
            "Nenner: Misère-Gewinnstellungen mit Nim-Summe ≠ 0, falsch heißt: er gibt dem Gegner in Misère eine Gewinnstellung.")
    if falsch == nenner:
        text += " Hier ist er in allen diesen Stellungen falsch."
    text += (f" Prüfzeile: „falsch ⇔ genau ein Haufen ≥ 2“ hat {e.ausnahmen} Ausnahmen in {fmt_int(e.nenner_positionen)} Positionen; "
             f"in {e.gemischt} Positionen ist nur ein Teil der Normalzüge falsch.")
    return "info", text


# ======================================================================================= Experiment 4: die ganze Partie
@dataclass(frozen=True)
class PartieFakten:
    start: tuple[int, ...]
    g: int
    start_gewinnt_a: bool       # Misère-Wahrheit: Gewinnstellung für den Beginner A
    irgendwo: bool              # A (nur Normalzüge) gewinnt in mindestens einer Linie
    immer: bool                 # A (nur Normalzüge) gewinnt in jeder Linie
    partie: A.Partie
    strategie_a: str
    gegner: str


def partie_fakten(start: tuple[int, ...], strategie_a: str, gegner: str, seed: int) -> PartieFakten:
    memo: dict = {}
    irgendwo, immer = A.a_ergebnis(A.norm(start), True, memo)
    partie = A.spiele_partie(start, strategie_a, gegner, seed)
    return PartieFakten(tuple(start), A.groesse_g(start), partie.start_gewinnt_a, irgendwo, immer, partie, strategie_a, gegner)


def erster_fehlzug(partie: A.Partie, wer: str = "A") -> A.Zugprotokoll | None:
    return next((z for z in partie.protokoll if z.wer == wer and z.fehler), None)


def verdict_partie(f: PartieFakten) -> tuple[str, str]:
    """Experiment 4: Ausgang der gespielten Partie und, für die Normalstrategie, der Ausgang in allen Linien."""
    teile = []
    gespielt = f"Die gespielte Partie (A: {f.strategie_a}; B: {f.gegner}) gewinnt **{f.partie.sieger}**."
    if not f.start:
        return "info", "Leeres Brett: A kann nicht ziehen und gewinnt, denn in Misère gewinnt, wer nicht ziehen kann. " + gespielt
    if not f.start_gewinnt_a:
        return "info", ("Für A ist die Stellung in Misère eine Verluststellung: Gegen richtiges Spiel verliert A mit jeder Strategie. " + gespielt +
                        " Ein Gegner, der Fehler macht, kann hier trotzdem verlieren; das sagt nichts über die Strategie.")
    fehl = erster_fehlzug(f.partie, "A")
    if f.strategie_a == C.STRATEGIEN_A[1]:
        return "success", ("Misère-Gewinnstellung für A; A zieht immer auf eine Verlustposition des Gegners und gewinnt damit jede Partie gegen jeden Gegner. " + gespielt)
    erster_zug_richtig = f.partie.protokoll[0].fehler is False
    if f.g == 0:
        teile.append(f"Alle Haufen ≤ 1 mit gerader Einserzahl: Die Normalstrategie gewinnt hier in **{'jeder' if f.immer else 'nicht jeder'}** Linie (g = 0).")
    else:
        if not f.irgendwo:
            teile.append(f"g = {f.g}: Die Normalstrategie **verliert in jeder Linie**, gegen jeden Gegner, auch gegen einen zufälligen (aufgezählt für diese Stellung).")
        elif f.immer:
            teile.append(f"g = {f.g}: Die Normalstrategie gewinnt in jeder Linie.")
        else:
            teile.append(f"g = {f.g}: Die Normalstrategie gewinnt in manchen Linien und verliert in anderen.")
        teile.append(f"Der erste Zug von A war {'richtig' if erster_zug_richtig else 'falsch'}"
                     + (f"; der erste Fehlzug von A war Zug Nr. {fehl.nr} (von {fmt_pos(A.norm(fehl.vor))} nach {fmt_pos(A.norm(fehl.nach))}, richtig wäre {fmt_pos(fehl.richtig)})." if fehl else "; A machte in dieser Partie keinen Fehlzug."))
    teile.append(gespielt)
    kind = "success" if f.partie.sieger == "A" else "warning"
    return kind, " ".join(teile)


def anteil_tabelle(ref: dict, geordnet: bool) -> list[dict]:
    """Das eingefrorene Raster des ersten Zugs: je k eine Zeile, je m eine Spalte „falsch von Nenner (Anteil)“."""
    zeilen = []
    for k in C.RASTER_K:
        z = {"k": k}
        for m in C.RASTER_M:
            zelle = next(c for c in ref["erster_zug"] if c["k"] == k and c["m"] == m)
            falsch = zelle["falsch_ordnet" if geordnet else "falsch_positionen"]
            nenner = zelle["nenner_ordnet" if geordnet else "nenner_positionen"]
            z[f"m = {m}"] = f"{fmt_int(falsch)} von {fmt_int(nenner)} ({fmt_pct(falsch, nenner)})"
        zeilen.append(z)
    return zeilen


def verdict_negativbefund(e: A.ErsterZug, zeilen: tuple[A.KlassenZeile, ...]) -> tuple[str, str]:
    """Neben dem Anteil falscher erster Züge (Experiment 3): die Verlustquote ganzer Partien, in derselben Zähleinheit (Positionen, Multimengen)."""
    mit_gross = sum(z.anzahl for z in zeilen[1:])
    verloren = sum(z.a_verliert_jede_linie for z in zeilen[1:])
    if mit_gross == 0:
        return "info", f"k = {e.k}, m = {e.m}: Es gibt keine Misère-Gewinnstellung mit einem Haufen ≥ 2; der Vergleich entfällt."
    return "info", (f"k = {e.k}, m = {e.m}, Zähleinheit Positionen (Multimengen): Der **erste Zug** der Normalstrategie ist in {fmt_int(e.falsch_positionen)} von {fmt_int(e.nenner_positionen)} "
                    f"Misère-Gewinnstellungen mit Nim-Summe ≠ 0 falsch ({fmt_pct(e.falsch_positionen, e.nenner_positionen)}), die **ganze Partie** aber geht für die Normalstrategie in "
                    f"{fmt_int(verloren)} von {fmt_int(mit_gross)} Misère-Gewinnstellungen mit mindestens einem Haufen ≥ 2 in jeder Linie verloren ({fmt_pct(verloren, mit_gross)}).")


def klassen_tabelle(zeilen: tuple[A.KlassenZeile, ...]) -> list[dict]:
    return [{"Klasse der Misère-Gewinnstellung": z.klasse, "Positionen": z.anzahl, "A verliert in jeder Linie": z.a_verliert_jede_linie,
             "A gewinnt in jeder Linie": z.a_gewinnt_jede_linie, "gemischt": z.gemischt} for z in zeilen]


# ======================================================================================= Experiment 5: Summierbarkeit
def verdict_summe(f: A.SummenFall) -> tuple[str, str]:
    """Experiment 5: A und B im Kontext X. Gleicher Normalwert heißt hier gemessen: A + B ist im Normalspiel eine Verlustposition."""
    a, b, x = fmt_pos(f.a), fmt_pos(f.b), fmt_pos(f.x)
    nrm = f"Normalspiel: A + X = {fmt_pos(A.norm(f.a + f.x))} {ausgang_wort(f.normal_ax)}, B + X = {fmt_pos(A.norm(f.b + f.x))} {ausgang_wort(f.normal_bx)}"
    mis = f"Misère: A + X {ausgang_wort(f.misere_ax)}, B + X {ausgang_wort(f.misere_bx)}"
    bit = f"Bit „alle ≤ 1“: A {'ja' if f.bit_a else 'nein'}, B {'ja' if f.bit_b else 'nein'}"
    if not f.gleicher_normalwert:
        return "info", (f"A = {a} und B = {b} haben **verschiedenen Normalwert** (A + B ist im Normalspiel keine Verlustposition); die Frage „gleicher Normalwert, "
                        f"anderer Misère-Ausgang“ stellt sich hier nicht. {nrm}; {mis}; {bit}.")
    if f.misere_gleich:
        return "info", (f"A = {a} und B = {b} haben gleichen Normalwert. Im Kontext X = {x} ist **kein Unterschied** zu sehen ({mis}); das zeigt keine Gleichheit in Misère, "
                        f"ein anderer Kontext kann sie trennen. {nrm}; {bit}.")
    trennt = "Das Bit trennt A und B." if f.bit_a != f.bit_b else "Auch das Bit trennt A und B nicht."
    return "warning", (f"A = {a} und B = {b} haben gleichen Normalwert (A + B ist im Normalspiel P), sind in Misère aber **nicht austauschbar**: {nrm}; {mis}; im Kontext X = {x} "
                       f"entscheidet das. {bit}. {trennt}")


def raster_tabelle(zaehlungen: list[A.RasterZaehlung]) -> list[dict]:
    return [{"Spiel": z.spiel, "Paare": z.paare, "mit gleichem Normalwert": z.gleiche_paare, "Tripel (A, B, X)": z.tripel,
             "Normalspiel verschieden": z.normal_abweichungen, "Misère verschieden": z.misere_abweichungen,
             "Paare mit gleichem Bit": z.paare_gleiches_bit, "Misère oder Normal verschieden bei gleichem Bit": z.abw_bei_gleichem_bit} for z in zaehlungen]
