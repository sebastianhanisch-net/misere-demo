"""Orakel-Test misere-demo: der Kern (mis_algorithm.py) gegen andere Rechenwege (DEMO-PLAYBOOK §12).

Wahrheit = vollständige Rückwärtsinduktion über die Definition der Spiele, ohne mex, XOR oder Formel. Drei Wege rechnen sie:
(1) der Kern über Multimengen in Reihenfolge der Steinzahl, (2) Vorwärtsrekursion über geordnete Tupel, (3) Rückwärtsanalyse mit Vorgängerlisten.
Erst danach werden XOR, Regeln und mex gegen diese Wahrheit gelegt (Orakel gegen die Definition). Kayles: Bitmasken als anderer Zustandsraum.
Der Lauf bleibt unter 10 Sekunden; der große Lauf (200 und mehr Instanzen) liegt im Scratch-Ordner, nicht im Repo."""

import pytest

import mis_algorithm as A
from helpers import (
    alle_linien,
    grundy_kayles,
    kay_bitmaske,
    loese_geordnet,
    loese_retro,
    misere_zug_nach_regel,
    normalzuege_gefiltert,
    optionen_nim_roh,
    sortiert,
    xor0_geordnet,
)

ZELLEN = [(1, 9), (2, 9), (3, 6), (4, 5), (5, 4), (3, 7), (5, 5)]


@pytest.mark.parametrize("k,m", ZELLEN)
@pytest.mark.parametrize("misere", [False, True])
def test_kern_stimmt_mit_zwei_anderen_verfahren_ueberein(k, m, misere, wahr):
    kern = wahr(k, m)[1 if misere else 0]
    geordnet = loese_geordnet(k, m, misere)
    retro = loese_retro(k, m, misere)
    assert all(kern[sortiert(t)] == w for t, w in geordnet.items())   # jedes geordnete Tupel, auf seine Multimenge abgebildet
    assert kern == retro                                               # gleiche Positionen, gleiche Ausgänge


@pytest.mark.parametrize("k,m", [(1, 11), (2, 11), (3, 7), (4, 7), (5, 7), (6, 7)])
def test_regeln_gegen_die_wahrheit(k, m, wahr):
    wn, wm = wahr(k, m)
    assert A.regelfehler(A.regel_normal_P, wn) == []
    assert A.regelfehler(A.regel_misere_P, wm) == []
    abw = {p for p in wn if wn[p] != wm[p]}
    assert abw == {p for p in wn if max(p, default=0) <= 1}


def test_normalzuege_schnell_gleich_gefiltert(wahr):
    for p in wahr(5, 7)[0]:
        assert A.normalzuege(p) == normalzuege_gefiltert(p), p


def test_optionen_nim_gleich_der_rohen_aufzaehlung(wahr):
    for p in wahr(4, 5)[0]:
        assert set(A.optionen_nim(p)) == optionen_nim_roh(p)


def test_richtiger_misere_zug_nach_wahrheit_gleich_der_regel(wahr):
    """Eigenschaft: jeder Zug der Regel und der Zug der Wahrheit führen auf eine Misère-Verlustposition; die Regel liefert dort einen Zug, wo es Gewinnstellungen gibt."""
    for k, m in ((3, 11), (4, 7), (5, 7)):
        wm = wahr(k, m)[1]
        for p, gewinnt in wm.items():
            if gewinnt and A.optionen_nim(p):
                z = misere_zug_nach_regel(p)
                assert z in A.optionen_nim(p) and wm[z] is False, (p, z)
                haufen = tuple(p)
                ziel = A.norm(A.ziehe(haufen, A.waehle_richtigen_zug(haufen, A.optionen_nim, {})))
                assert wm[ziel] is False, p


def test_gewinn_bei_leerer_position_und_misere_n(wahr):
    wn, wm = wahr(3, 7)
    assert wn[()] is False and wm[()] is True


def test_geordnet_gleiche_zahl_p_positionen_in_beiden_regeln():
    """Geordnete Tupel: Misère-P = XOR-0-Tupel minus „gerade Einserzahl“ plus „ungerade Einserzahl“, beide 2^(k-1); die Zählung über Faltung ist ein dritter Weg."""
    for k, m in ((1, 7), (2, 7), (3, 7), (4, 7)):
        pn = sum(1 for w in loese_geordnet(k, m, False).values() if not w)
        pm = sum(1 for w in loese_geordnet(k, m, True).values() if not w)
        assert pn == pm == xor0_geordnet(k, m) == 8 ** (k - 1)


# ---------------------------------------------------------------------------------------- Kayles
@pytest.mark.parametrize("misere", [False, True])
def test_kayles_einzelreihen_gegen_bitmasken_bis_16(misere, kayles_wahr):
    wahr_kayles = kayles_wahr(16)[1 if misere else 0]
    for n in range(0, 17):
        assert kay_bitmaske(n, misere) == wahr_kayles[(n,) if n else ()], n


def test_kayles_grundy_werte_erst_nach_der_wahrheit(kayles_wahr):
    """Normalspiel: P genau bei XOR der Grundy-Werte 0 (mex-Rechnung als Prüfling) für alle Positionen bis 14 Pins; Anfang der Folge wie in der Literatur (Wikipedia „Kayles“)."""
    wn, _ = kayles_wahr(14)
    g = grundy_kayles(14)
    assert g[:12] == [0, 1, 2, 3, 1, 4, 3, 2, 1, 4, 2, 6]
    for p, gewinnt in wn.items():
        x = 0
        for n in p:
            x ^= g[n]
        assert (x != 0) == gewinnt, p


def test_kayles_einzelreihen_bis_40_von_der_einzelposition_aus():
    """Reihen bis 40 über den Zwischenspeicher-Weg `ausgang` (nicht über die Tabelle `loese_kayles`); die Bitmasken-Gegenprobe reicht bis n = 16."""
    memos = A.neue_memos()
    assert [n for n in range(1, 41) if not A.ausgang("Kayles", (n,), True, memos)] == [1, 4, 9, 12, 20]
    assert all(A.ausgang("Kayles", (n,), False, memos) for n in range(1, 41))


# ---------------------------------------------------------------------------------------- Partie
def test_partie_nur_normalzuege_gegen_alle_linien(wahr):
    """Orakel der Partie-Aussage: Alle Linien über die rohe Optionen-Aufzählung; A zieht nur Normalzüge. Gegen `partie_klassen` des Kerns, k = 3, m = 7."""
    wm = wahr(3, 7)[1]

    def a_zuege(p):
        o = sorted(optionen_nim_roh(p))
        return [q for q in o if _x(q) == 0] if _x(p) != 0 else o

    for p, gewinnt in wm.items():
        if not gewinnt:
            continue
        linien = alle_linien(p, True, [p], a_zuege)
        irgendwo = any(a for _, a in linien)
        immer = all(a for _, a in linien)
        kern = A.a_ergebnis(p, True, {})
        assert kern == (irgendwo, immer), p


def _x(p):
    x = 0
    for h in p:
        x ^= h
    return x


def test_fehlzug_markiert_nur_gewinnstellung_zu_gewinnstellung(wahr):
    """Der Kern markiert einen Fehlzug genau dann, wenn Ausgangs- und Folgeposition in Misère für den jeweils Zugberechtigten N sind (Wahrheit unabhängig gerechnet)."""
    wm = loese_retro(4, 7, True)
    partie = A.spiele_partie((1, 3, 5, 6), A.STRATEGIEN_A[0], A.GEGNER_B[1], 77)
    for z in partie.protokoll:
        erwartet = wm[sortiert(z.vor)] and wm[sortiert(z.nach)]
        assert z.fehler == bool(erwartet), z
