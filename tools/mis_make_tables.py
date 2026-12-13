"""Erzeugt die eingefrorenen Raster der App (mis_reference.json) und prüft sie.

    python tools/mis_make_tables.py --write     schreibt mis_reference.json neu
    python tools/mis_make_tables.py --check     rechnet neu und vergleicht mit der Datei (Exit-Code 1 bei Abweichung)

Eingefroren sind die Raster, die beim Start der App zu teuer wären: „erster Zug“ (k = 1 bis 6, m = 7 und 11, Experiment 3) und die
Kayles-Einzelreihen n = 0 bis 40 (Experiment 1). Alles wird durch Rückwärtsinduktion gerechnet (mis_algorithm.py), nichts aus der Literatur."""

import argparse
import json
import sys
from pathlib import Path

WURZEL = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(WURZEL))

import mis_algorithm as A  # noqa: E402
import mis_constants as C  # noqa: E402

DATEI = WURZEL / "mis_reference.json"


def erzeuge() -> dict:
    zellen = []
    for m in C.RASTER_M:
        for k in C.RASTER_K:
            _, wahr_misere = A.loese_nim(k, m)
            e = A.erster_zug(k, m, wahr_misere)
            zellen.append({"k": k, "m": m, "nenner_positionen": e.nenner_positionen, "falsch_positionen": e.falsch_positionen,
                           "nenner_ordnet": e.nenner_ordnet, "falsch_ordnet": e.falsch_ordnet})
    memos = A.neue_memos()
    normal, misere = "", ""
    for n in range(0, C.EINZELREIHEN_MAX + 1):
        p = (n,) if n else ()
        normal += "N" if A.ausgang("Kayles", p, False, memos) else "P"
        misere += "N" if A.ausgang("Kayles", p, True, memos) else "P"
    return {
        "hinweis": "Erzeugt von tools/mis_make_tables.py; Wahrheit = vollständige Rückwärtsinduktion. N = der Zugberechtigte gewinnt, P = er verliert.",
        "erster_zug": zellen,
        "einzelreihen": {"n_max": C.EINZELREIHEN_MAX, "normal": normal, "misere": misere},
    }


def text(daten: dict) -> str:
    return json.dumps(daten, ensure_ascii=False, indent=1, sort_keys=True) + "\n"


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--write", action="store_true")
    ap.add_argument("--check", action="store_true")
    args = ap.parse_args()
    neu = text(erzeuge())
    if args.write:
        with open(DATEI, "w", encoding="utf-8", newline="\n") as f:
            f.write(neu)
        print(f"{DATEI.name} geschrieben.")
        return 0
    alt = DATEI.read_text(encoding="utf-8") if DATEI.exists() else ""
    if alt == neu:
        print(f"{DATEI.name} stimmt mit der Neuberechnung überein.")
        return 0
    print(f"{DATEI.name} weicht von der Neuberechnung ab.")
    return 1


if __name__ == "__main__":
    sys.exit(main())
