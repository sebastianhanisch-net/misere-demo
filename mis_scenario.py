"""Szenario: Eingaben lesen und prüfen (Haufenlisten, Reihenlisten) und die Stellung zusammenstellen. Alles reine Funktionen."""

import mis_algorithm as A
import mis_constants as C

_TRENNER = str.maketrans({"(": " ", ")": " ", "[": " ", "]": " ", ";": " ", ",": " "})


def parse_liste(text: str, max_teile: int = C.HAUFEN_MAX, max_wert: int = C.HAUFEN_GROESSE_MAX) -> tuple[tuple[int, ...], str | None]:
    """Liest „1,2,2“, „(1 2 2)“ oder „1; 2; 2“ als Haufengrößen. Leere Haufen (0) entfallen; ein leerer Text ist die leere Position.
    Rückgabe (Größen in Eingabereihenfolge, Fehlertext oder None); bei einem Fehler sind die Größen leer."""
    tokens = text.translate(_TRENNER).split()
    werte = []
    for tok in tokens:
        if not tok.isdecimal():
            return (), f"„{tok}“ ist keine ganze Zahl ≥ 0."
        werte.append(int(tok))
    if any(w > max_wert for w in werte):
        return (), f"Jede Zahl darf höchstens {max_wert} sein."
    positiv = tuple(w for w in werte if w > 0)
    if len(positiv) > max_teile:
        return (), f"Höchstens {max_teile} nichtleere Haufen sind zugelassen."
    return positiv, None


def lese_stellung(quelle: str, text: str, k: int, m: int, seed: int) -> tuple[tuple[int, ...], str | None]:
    """Die gewählte Stellung (Eingabe oder Zufall). Eine fehlerhafte Eingabe fällt auf die Standardstellung zurück und meldet das."""
    if quelle == C.QUELLEN_STELLUNG[1]:
        return tuple(h for h in A.zufallsstellung(k, m, seed) if h > 0), None
    haufen, fehler = parse_liste(text)
    if fehler:
        standard, _ = parse_liste(C.STELLUNG_STANDARD)
        return standard, fehler + f" Es gilt die Standardstellung ({C.STELLUNG_STANDARD})."
    return haufen, None


def lese_teilspiel(spiel: str, text: str) -> tuple[A.Position, str | None]:
    """A, B oder X der Summenprüfung. Nim: Haufengrößen (höchstens 8 Haufen je Summe, siehe `summen_grenze`); Kayles: Reihenlängen."""
    max_wert = C.HAUFEN_GROESSE_MAX if spiel == "Nim" else C.T_MAX
    werte, fehler = parse_liste(text, max_teile=C.HAUFEN_MAX if spiel == "Nim" else C.T_MAX, max_wert=max_wert)
    return A.norm(werte), fehler


def summen_grenze(spiel: str, a: A.Position, b: A.Position, x: A.Position) -> str | None:
    """Grenze der Live-Rechnung: Nim höchstens 8 nichtleere Haufen, Kayles höchstens 30 Pins in jeder der drei Summen A + B, A + X, B + X."""
    paare = ((a, b), (a, x), (b, x))
    if spiel == "Nim":
        if any(len(p) + len(q) > C.K_MAX for p, q in paare):
            return f"In jeder Summe (A + B, A + X, B + X) sind höchstens {C.K_MAX} nichtleere Haufen zugelassen."
    elif any(sum(p) + sum(q) > C.T_MAX for p, q in paare):
        return f"In jeder Summe (A + B, A + X, B + X) sind höchstens {C.T_MAX} Pins zugelassen."
    return None
