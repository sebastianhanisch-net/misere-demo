"""Kern: Nim und Kayles im Normalspiel und in Misère, gelöst durch vollständige Rückwärtsinduktion (ohne mex, XOR oder Formel).

Konvention (in jeder Funktion gemeint):
* Normalspiel: wer nicht ziehen kann, verliert. Misère: wer nicht ziehen kann, **gewinnt** (wer den letzten Zug macht, verliert).
* ``True`` = der Zugberechtigte gewinnt (Position N), ``False`` = er verliert (Position P). Die leere Position ist Normal-P und Misère-N.
* Position = Multimenge der Haufen- bzw. Reihenlängen als sortiertes Tupel positiver Zahlen (leere Haufen entfallen).
  ``C(m + k, k)`` Positionen gehören zu k Haufen der Größen 0 bis m; „Startstellung“ meint dagegen das geordnete k-Tupel ((m + 1)^k Stück).
* Wahrheit = Rückwärtsinduktion über alle Positionen. XOR, Parität und Formeln stehen erst danach (Regeln unten) und werden gegen die Wahrheit geprüft.

Jede Einheit ist eine reine Funktion mit ausdrücklichen Eingaben; der Zufall kommt nur als Seed in ``spiele_partie``."""

from __future__ import annotations

from dataclasses import dataclass
from itertools import combinations_with_replacement
from math import factorial

from mis_rng import SplitMix64

Position = tuple[int, ...]


# ======================================================================================= Bausteine
def norm(teile) -> Position:
    """Sortiertes Tupel der positiven Teile: die Multimengen-Darstellung einer Position."""
    return tuple(sorted(h for h in teile if h > 0))


def xor_alle(p) -> int:
    """Nim-Summe (XOR) der Haufengrößen."""
    x = 0
    for h in p:
        x ^= h
    return x


def groesse_g(p) -> int:
    """g = Zahl der Haufen mit mindestens 2 Steinen."""
    return sum(1 for h in p if h >= 2)


def einser_c(p) -> int:
    """c = Zahl der Haufen mit genau 1 Stein."""
    return sum(1 for h in p if h == 1)


def gewicht(p, k: int) -> int:
    """Zahl der geordneten k-Tupel (mit Nullen aufgefüllt), die zur Multimenge p gehören: k! / Produkt der Vielfachheiten!"""
    teiler = 1
    for wert in set(p):
        teiler *= factorial(p.count(wert))
    teiler *= factorial(k - len(p))  # die aufgefüllten Nullen
    return factorial(k) // teiler


def optionen_nim(p: Position) -> list[Position]:
    """Verschiedene Folgepositionen: aus einem Haufen mindestens einen Stein nehmen."""
    res = set()
    for i, h in enumerate(p):
        if i and p[i - 1] == h:
            continue
        for r in range(h):
            res.add(norm(p[:i] + (r,) + p[i + 1:]))
    return sorted(res)


def kayles_optionen(p: Position) -> list[Position]:
    """Kayles: 1 oder 2 benachbarte Pins einer Reihe entfernen; die Reihe zerfällt dabei in zwei Reihen (a, b) mit a + b = n - 1 bzw. n - 2."""
    res = set()
    for i, n in enumerate(p):
        if i and p[i - 1] == n:
            continue
        rest = p[:i] + p[i + 1:]
        for entfernt in (1, 2):
            if n >= entfernt:
                for a in range(0, (n - entfernt) // 2 + 1):
                    res.add(norm(rest + (a, n - entfernt - a)))
    return sorted(res)


OPTIONEN = {"Nim": optionen_nim, "Kayles": kayles_optionen}


# ======================================================================================= Wahrheit: Rückwärtsinduktion
def loese_beide(positionen, optionen) -> tuple[dict[Position, bool], dict[Position, bool]]:
    """Rückwärtsinduktion für beide Regeln in einem Durchgang (die Optionen werden nur einmal gebildet): Rückgabe (Normalspiel, Misère).
    ``positionen`` nach nichtfallender Gesamtsumme geordnet, jede Option hat eine kleinere Summe und ist schon gelöst. Eine Position ohne Zug
    verliert im Normalspiel und gewinnt in Misère; sonst gewinnt sie genau dann, wenn eine Option verliert."""
    normal: dict[Position, bool] = {}
    misere: dict[Position, bool] = {}
    for p in positionen:
        opts = optionen(p)
        if not opts:
            normal[p], misere[p] = False, True
            continue
        gn = gm = False
        for q in opts:
            if not normal[q]:
                gn = True
                break
        for q in opts:
            if not misere[q]:
                gm = True
                break
        normal[p], misere[p] = gn, gm
    return normal, misere


def positionen_nim(k: int, m: int) -> list[Position]:
    """Alle C(m + k, k) Positionen von k Haufen der Größen 0 bis m, nach Steinzahl geordnet."""
    alle = {norm(c) for c in combinations_with_replacement(range(m + 1), k)}
    return sorted(alle, key=lambda p: (sum(p), p))


def partitionen(n: int, maxteil: int | None = None):
    """Alle Zerlegungen von n in positive Teile als aufsteigende Tupel."""
    if maxteil is None:
        maxteil = n
    if n == 0:
        yield ()
        return
    for t in range(min(n, maxteil), 0, -1):
        for rest in partitionen(n - t, t):
            yield rest + (t,)


def positionen_kayles(pins_max: int) -> list[Position]:
    """Alle Positionen mit 0 bis pins_max Pins, nach Pinzahl geordnet."""
    return [p for n in range(pins_max + 1) for p in sorted(partitionen(n))]


def loese_nim(k: int, m: int) -> tuple[dict[Position, bool], dict[Position, bool]]:
    """Wahrheit für Nim mit k Haufen der Größen 0 bis m: (Normalspiel, Misère)."""
    return loese_beide(positionen_nim(k, m), optionen_nim)


def loese_kayles(pins_max: int) -> tuple[dict[Position, bool], dict[Position, bool]]:
    """Wahrheit für Kayles, alle Positionen mit 0 bis pins_max Pins: (Normalspiel, Misère)."""
    return loese_beide(positionen_kayles(pins_max), kayles_optionen)


def gewinnt(p: Position, misere: bool, optionen, memo: dict) -> bool:
    """Ausgang einer einzelnen Position durch Rückwärtsinduktion von ihr aus (nur die erreichbaren Positionen); ``memo`` ist der ausdrückliche Zwischenspeicher je Regel."""
    if p in memo:
        return memo[p]
    opts = optionen(p)
    erg = misere if not opts else any(not gewinnt(q, misere, optionen, memo) for q in opts)
    memo[p] = erg
    return erg


# ======================================================================================= Regeln (erst nach der Wahrheit zu prüfen)
def regel_normal_P(p: Position) -> bool:
    """Normalspiel: Verlustposition genau bei Nim-Summe 0."""
    return xor_alle(p) == 0


def regel_misere_P(p: Position) -> bool:
    """Misère-Nim: ohne Haufen ≥ 2 verliert, wer eine ungerade Zahl Einserhaufen vorfindet; sonst gilt die Nim-Summe 0."""
    if groesse_g(p) == 0:
        return einser_c(p) % 2 == 1
    return xor_alle(p) == 0


def regel_normal_in_misere(p: Position) -> bool:
    """Falsche Regel: die Normalregel (Nim-Summe 0) auch in Misère."""
    return xor_alle(p) == 0


def regel_leeres_brett_vergessen(p: Position) -> bool:
    """Falsche Regel: richtig bis auf den Randfall, die leere Position gilt als Verlust (wie im Normalspiel). Dort gewinnt in Misère der Zugberechtigte.

    Ersetzt die im Plan genannte „gespiegelte Parität“: Sie (g = 0 und c gerade) ist als Funktion dieselbe wie die Normalregel, denn bei g = 0 ist die
    Nim-Summe c mod 2; zwei Auswahlpunkte für dieselbe Regel wären kein zweiter Fehlertyp (Befund beim Bau, siehe README)."""
    if not p:
        return True
    return regel_misere_P(p)


def regel_frueh_umgeschaltet(p: Position) -> bool:
    """Falsche Regel: Parität schon bei höchstens einem großen Haufen statt erst bei keinem."""
    if groesse_g(p) <= 1:
        return einser_c(p) % 2 == 1
    return xor_alle(p) == 0


REGELN = {
    "Richtige Misère-Regel": regel_misere_P,
    "Normalregel in Misère": regel_normal_in_misere,
    "Leeres Brett vergessen": regel_leeres_brett_vergessen,
    "Zu frühe Umschaltung": regel_frueh_umgeschaltet,
}


def regelfehler(regel_P, wahr: dict[Position, bool]) -> list[Position]:
    """Positionen, an denen die Regel einen anderen Ausgang vorhersagt als die Wahrheit (``regel_P`` = „die Position ist P“)."""
    return [p for p, w in wahr.items() if (not w) != regel_P(p)]


# ======================================================================================= Erster Zug
def normalzuege(p: Position) -> list[Position]:
    """Normalstrategie: jeder Zug auf Nim-Summe 0 (bei Nim-Summe 0: jeder Zug). Bei Nim-Summe x ≠ 0 führt der Zug eines Haufens h auf h XOR x
    genau dann auf Nim-Summe 0, wenn h XOR x < h ist (die Prüfung gegen die Filterung aller Optionen steht in tests/test_oracle_misere.py)."""
    x = xor_alle(p)
    if x == 0:
        return optionen_nim(p)
    res = set()
    for h in set(p):
        if h ^ x < h:
            rest = list(p)
            rest.remove(h)
            res.add(norm(rest + [h ^ x]))
    return sorted(res)


@dataclass(frozen=True)
class ErsterZug:
    """Falscher Normalzug im ersten Zug aus den Misère-Gewinnstellungen mit Nim-Summe ≠ 0 (diese Menge ist der Nenner)."""
    k: int
    m: int
    nenner_positionen: int
    falsch_positionen: int
    nenner_ordnet: int      # geordnete Startstellungen (jeder Haufen unabhängig gleichverteilt)
    falsch_ordnet: int
    ausnahmen: int          # Positionen, in denen „falsch“ und „genau ein Haufen ≥ 2“ nicht übereinstimmen
    gemischt: int           # Positionen, in denen nur ein Teil der Normalzüge falsch ist


def erster_zug(k: int, m: int, wahr_misere: dict[Position, bool]) -> ErsterZug:
    nenner_p = falsch_p = nenner_o = falsch_o = ausnahmen = gemischt = 0
    for p, gewinnt_mis in wahr_misere.items():
        if not gewinnt_mis or xor_alle(p) == 0:
            continue
        nm = normalzuege(p)
        gute = [q for q in nm if not wahr_misere[q]]
        falsch = not gute
        w = gewicht(p, k)
        nenner_p += 1
        nenner_o += w
        if falsch:
            falsch_p += 1
            falsch_o += w
        if falsch != (groesse_g(p) == 1):
            ausnahmen += 1
        if gute and len(gute) < len(nm):
            gemischt += 1
    return ErsterZug(k, m, nenner_p, falsch_p, nenner_o, falsch_o, ausnahmen, gemischt)


# ======================================================================================= Ganze Partie
def a_ergebnis(p: Position, a_dran: bool, memo: dict) -> tuple[bool, bool]:
    """Spieler A zieht nur Normalzüge (auf Nim-Summe 0), Spieler B beliebig. Rückgabe (A gewinnt in mindestens einer Linie, A gewinnt in jeder Linie)."""
    key = (p, a_dran)
    if key in memo:
        return memo[key]
    opts = optionen_nim(p)
    if not opts:
        res = (a_dran, a_dran)  # kein Zug: in Misère gewinnt der Zugberechtigte
    else:
        zuege = normalzuege(p) if a_dran else opts
        kinder = [a_ergebnis(q, not a_dran, memo) for q in zuege]
        res = (any(kind[0] for kind in kinder), all(kind[1] for kind in kinder))
    memo[key] = res
    return res


KLASSEN = ("alle Haufen ≤ 1", "genau ein Haufen ≥ 2", "mindestens zwei Haufen ≥ 2")


def klasse_von(p: Position) -> int:
    """0 = alle Haufen ≤ 1, 1 = genau ein Haufen ≥ 2, 2 = mindestens zwei Haufen ≥ 2."""
    return min(groesse_g(p), 2)


@dataclass(frozen=True)
class KlassenZeile:
    klasse: str
    anzahl: int
    a_verliert_jede_linie: int
    a_gewinnt_jede_linie: int
    gemischt: int


def partie_klassen(wahr_misere: dict[Position, bool]) -> tuple[KlassenZeile, ...]:
    """Alle Misère-Gewinnstellungen (Multimengen) nach der Zahl der großen Haufen; A beginnt und zieht nur Normalzüge, B beliebig."""
    memo: dict = {}
    zaehler = [[0, 0, 0, 0] for _ in KLASSEN]
    for p, gewinnt_mis in wahr_misere.items():
        if not gewinnt_mis:
            continue
        irgendwo, immer = a_ergebnis(p, True, memo)
        z = zaehler[klasse_von(p)]
        z[0] += 1
        if not irgendwo:
            z[1] += 1
        elif immer:
            z[2] += 1
        else:
            z[3] += 1
    return tuple(KlassenZeile(KLASSEN[i], *zaehler[i]) for i in range(len(KLASSEN)))


# ---------------------------------------------------------------------------------------- eine einzelne Partie
def zuege(haufen: tuple[int, ...]) -> list[tuple[int, int]]:
    """Alle Züge als (Haufenindex, neue Größe); je Haufen zuerst „einen Stein nehmen“, zuletzt „den Haufen leeren“."""
    return [(i, r) for i, h in enumerate(haufen) for r in range(h - 1, -1, -1)]


def ziehe(haufen: tuple[int, ...], zug: tuple[int, int]) -> tuple[int, ...]:
    i, r = zug
    return haufen[:i] + (r,) + haufen[i + 1:]


def waehle_normalzug(haufen: tuple[int, ...]) -> tuple[int, int]:
    """Normalstrategie: erster Zug auf Nim-Summe 0; bei Nim-Summe 0 (kein solcher Zug) ein Stein vom ersten nichtleeren Haufen."""
    alle = zuege(haufen)
    if xor_alle(haufen) != 0:
        for z in alle:
            if xor_alle(ziehe(haufen, z)) == 0:
                return z
    return alle[0]


def waehle_richtigen_zug(haufen: tuple[int, ...], optionen, memo: dict, misere: bool = True) -> tuple[int, int]:
    """Erster Zug auf eine Verlustposition des Gegners (Wahrheit); gibt es keinen, ein Stein vom ersten nichtleeren Haufen."""
    alle = zuege(haufen)
    for z in alle:
        if not gewinnt(norm(ziehe(haufen, z)), misere, optionen, memo):
            return z
    return alle[0]


STRATEGIEN_A = ("Normalstrategie (Nim-Summe 0)", "Richtige Misère-Strategie")
GEGNER_B = ("Richtig (Misère)", "Zufällig (Zufalls-Seed)", "Immer größter Haufen")


@dataclass(frozen=True)
class Zugprotokoll:
    nr: int
    wer: str                  # "A" oder "B"
    vor: tuple[int, ...]
    nach: tuple[int, ...]
    zug: tuple[int, int]
    fehler: bool              # der Ziehende hatte eine Gewinnstellung und ließ sie dem Gegner
    richtig: Position | None  # eine Folgeposition, die die Gewinnstellung gehalten hätte


@dataclass(frozen=True)
class Partie:
    start: tuple[int, ...]
    protokoll: tuple[Zugprotokoll, ...]
    sieger: str               # wer beim leeren Brett am Zug ist, gewinnt (Misère)
    start_gewinnt_a: bool     # Misère-Wahrheit: Gewinnstellung für den Beginner A


def spiele_partie(start: tuple[int, ...], strategie_a: str, gegner: str, seed: int) -> Partie:
    """Eine Partie; A beginnt. Der Zufall betrifft nur den zufälligen Gegner (SplitMix64 mit dem Zufalls-Seed)."""
    memo: dict = {}
    rng = SplitMix64(seed + 1)
    haufen = tuple(start)
    protokoll: list[Zugprotokoll] = []
    a_dran = True
    nr = 0
    while any(haufen):
        alle = zuege(haufen)
        if a_dran:
            z = waehle_normalzug(haufen) if strategie_a == STRATEGIEN_A[0] else waehle_richtigen_zug(haufen, optionen_nim, memo)
        elif gegner == GEGNER_B[0]:
            z = waehle_richtigen_zug(haufen, optionen_nim, memo)
        elif gegner == GEGNER_B[1]:
            z = alle[rng.below(len(alle))]
        else:
            groesster = max(range(len(haufen)), key=lambda i: (haufen[i], -i))
            z = (groesster, haufen[groesster] - 1)
        neu = ziehe(haufen, z)
        vorher_gewinnt = gewinnt(norm(haufen), True, optionen_nim, memo)
        nachher_gewinnt = gewinnt(norm(neu), True, optionen_nim, memo)
        fehler = vorher_gewinnt and nachher_gewinnt  # Gewinnstellung bekommen, Gewinnstellung weitergegeben
        richtig = None
        if fehler:
            for q in optionen_nim(norm(haufen)):
                if not gewinnt(q, True, optionen_nim, memo):
                    richtig = q
                    break
        nr += 1
        protokoll.append(Zugprotokoll(nr, "A" if a_dran else "B", haufen, neu, z, fehler, richtig))
        haufen = neu
        a_dran = not a_dran
    sieger = "A" if a_dran else "B"
    return Partie(tuple(start), tuple(protokoll), sieger, gewinnt(norm(start), True, optionen_nim, memo))


def zufallsstellung(k: int, m: int, seed: int) -> tuple[int, ...]:
    """k Haufen, jeder unabhängig gleichverteilt in 0..m (Zufalls-Seed; erfundene Stellung)."""
    rng = SplitMix64(seed)
    return tuple(rng.below(m + 1) for _ in range(k))


# ======================================================================================= Summen: gleicher Normalwert, verschiedener Misère-Ausgang
def neue_memos() -> dict[str, dict[bool, dict]]:
    """Je Spiel und Regel ein ausdrücklicher Zwischenspeicher (False = Normalspiel, True = Misère). Nim und Kayles dürfen sich keinen teilen:
    die Position (2, 2) hat in beiden Spielen verschiedene Optionen."""
    return {spiel: {False: {}, True: {}} for spiel in OPTIONEN}


def ausgang(spiel: str, p: Position, misere: bool, memos: dict) -> bool:
    return gewinnt(p, misere, OPTIONEN[spiel], memos[spiel][misere])


@dataclass(frozen=True)
class SummenFall:
    spiel: str
    a: Position
    b: Position
    x: Position
    gleicher_normalwert: bool   # gemessen ohne XOR: A + B ist im Normalspiel Verlustposition
    bit_a: bool                 # „alle Haufen/Reihen ≤ 1“
    bit_b: bool
    normal_ax: bool
    normal_bx: bool
    misere_ax: bool
    misere_bx: bool

    @property
    def normal_gleich(self) -> bool:
        return self.normal_ax == self.normal_bx

    @property
    def misere_gleich(self) -> bool:
        return self.misere_ax == self.misere_bx


def summen_fall(spiel: str, a: Position, b: Position, x: Position, memos: dict) -> SummenFall:
    a, b, x = norm(a), norm(b), norm(x)
    return SummenFall(
        spiel, a, b, x,
        gleicher_normalwert=not ausgang(spiel, norm(a + b), False, memos),
        bit_a=groesse_g(a) == 0, bit_b=groesse_g(b) == 0,
        normal_ax=ausgang(spiel, norm(a + x), False, memos), normal_bx=ausgang(spiel, norm(b + x), False, memos),
        misere_ax=ausgang(spiel, norm(a + x), True, memos), misere_bx=ausgang(spiel, norm(b + x), True, memos),
    )


@dataclass(frozen=True)
class RasterZaehlung:
    spiel: str
    paare: int
    gleiche_paare: int            # Paare mit gleichem Normalwert
    tripel: int                   # gleiche Paare mal Kontexte
    normal_abweichungen: int
    misere_abweichungen: int
    misere_abw_alle_nichtleer: int
    paare_gleiches_bit: int       # gleiche Paare mit gleichem Bit „alle ≤ 1“
    abw_bei_gleichem_bit: int     # Tripel dieser Paare, in denen Normal oder Misère abweicht
    erstes_gegenbeispiel: tuple | None


def raster_teile(spiel: str) -> tuple[list[Position], list[Position]]:
    """Das gemessene Raster: (Teilspiele A und B, Kontexte X). Nim: alle Positionen aus höchstens zwei Haufen der Größen 1 bis 5 (21 Stück),
    gleichzeitig Kontexte. Kayles: Einzelreihen 1 bis 12; Kontexte: leer, Reihen 1 bis 12, Paare (a ≤ b) aus 1 bis 8 (49 Stück)."""
    if spiel == "Nim":
        teil = [norm(c) for kk in range(0, 3) for c in combinations_with_replacement(range(1, 6), kk)]
        return teil, teil
    reihen = [(n,) for n in range(1, 13)]
    ctxs = [()] + reihen + [(a, b) for a in range(1, 9) for b in range(a, 9)]
    return reihen, ctxs


def raster_zaehlen(spiel: str, memos: dict) -> RasterZaehlung:
    teile, kontexte = raster_teile(spiel)
    paare = gleich = tripel = abw_n = abw_m = abw_m_voll = gl_bit = abw_bit = 0
    beispiel = None
    for i, a in enumerate(teile):
        for b in teile[i + 1:]:
            paare += 1
            if ausgang(spiel, norm(a + b), False, memos):
                continue  # kein gleicher Normalwert
            gleich += 1
            gleiches_bit = (groesse_g(a) == 0) == (groesse_g(b) == 0)
            gl_bit += gleiches_bit
            for x in kontexte:
                tripel += 1
                f = summen_fall(spiel, a, b, x, memos)
                abw_n += not f.normal_gleich
                if not f.misere_gleich:
                    abw_m += 1
                    abw_m_voll += bool(a and b and x)
                    if beispiel is None:
                        beispiel = (a, b, x)
                if gleiches_bit and (not f.normal_gleich or not f.misere_gleich):
                    abw_bit += 1
    return RasterZaehlung(spiel, paare, gleich, tripel, abw_n, abw_m, abw_m_voll, gl_bit, abw_bit, beispiel)
