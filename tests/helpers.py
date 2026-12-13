"""Unabhängige Rechenwege für die Orakel-Tests: andere Verfahren als der Kern (mis_algorithm.py), ohne Import der Kern-Löser.

Alle Verfahren hier lösen durch Rückwärtsinduktion über die Definition der Spiele; mex, XOR und Formeln kommen erst nach der Wahrheit
und nur als Prüfling (DEMO-PLAYBOOK §12, ORACLE-PLAYBOOK)."""

from collections import deque
from itertools import combinations_with_replacement, product


def sortiert(teile):
    return tuple(sorted(h for h in teile if h > 0))


def optionen_nim_roh(p):
    """Folgepositionen als Menge sortierter Tupel, ohne die Kern-Funktion (alle Haufen und alle neuen Größen aufgezählt)."""
    res = set()
    for i, h in enumerate(p):
        for r in range(h):
            res.add(sortiert(p[:i] + (r,) + p[i + 1:]))
    return res


def loese_geordnet(k, m, misere):
    """Verfahren 1: Vorwärtsrekursion über GEORDNETE k-Tupel (kein Sortieren, kein Multimengen-Gedanke). True = der Zugberechtigte gewinnt."""
    memo = {}

    def w(t):
        if t in memo:
            return memo[t]
        zuege = False
        erg = False
        for i, h in enumerate(t):
            for r in range(h):
                zuege = True
                if not w(t[:i] + (r,) + t[i + 1:]):
                    erg = True
                    break
            if erg:
                break
        if not zuege:
            erg = misere
        memo[t] = erg
        return erg

    return {t: w(t) for t in product(range(m + 1), repeat=k)}


def loese_retro(k, m, misere):
    """Verfahren 2: Rückwärtsanalyse über Multimengen mit Vorgängerlisten und Zählern (kein rekursiver Aufruf auf Optionen)."""
    pos = [sortiert(c) for c in combinations_with_replacement(range(m + 1), k)]
    pos = sorted(set(pos))
    succ = {p: optionen_nim_roh(p) for p in pos}
    pred = {p: [] for p in pos}
    for p in pos:
        for q in succ[p]:
            pred[q].append(p)
    cnt = {p: len(succ[p]) for p in pos}
    res = {}
    queue = deque()
    for p in pos:
        if not succ[p]:
            res[p] = misere
            queue.append(p)
    while queue:
        q = queue.popleft()
        for p in pred[q]:
            if p in res:
                continue
            if not res[q]:      # eine Option ist P: p ist N
                res[p] = True
                queue.append(p)
            else:
                cnt[p] -= 1
                if cnt[p] == 0:  # alle Optionen sind N: p ist P
                    res[p] = False
                    queue.append(p)
    return res


def kay_bitmaske(n, misere):
    """Kayles einer Reihe von n Pins als Bitmaske (Pin i steht noch = Bit i): ein Zug entfernt Bit i oder die Bits i und i + 1. Anderer Zustandsraum als die Multimengen."""
    memo = {}

    def w(mask):
        if mask in memo:
            return memo[mask]
        zuege = False
        erg = False
        for i in range(n):
            if mask >> i & 1:
                zuege = True
                if not w(mask & ~(1 << i)):
                    erg = True
                    break
                if i + 1 < n and mask >> (i + 1) & 1:
                    if not w(mask & ~(3 << i)):
                        erg = True
                        break
        if not zuege:
            erg = misere
        memo[mask] = erg
        return erg

    return w((1 << n) - 1)


def partitionen_zahl_euler(n_max):
    """p(0) bis p(n_max) nach Eulers Pentagonalzahlensatz (unabhängig vom Aufzählen der Zerlegungen)."""
    p = [1] + [0] * n_max
    for n in range(1, n_max + 1):
        k = 1
        while True:
            g1 = k * (3 * k - 1) // 2
            g2 = k * (3 * k + 1) // 2
            if g1 > n:
                break
            vz = 1 if k % 2 == 1 else -1
            p[n] += vz * p[n - g1]
            if g2 <= n:
                p[n] += vz * p[n - g2]
            k += 1
    return p


def grundy_kayles(n_max):
    """Grundy-Werte der Kayles-Reihen 0 bis n_max mit der mex-Regel (erst NACH der Wahrheit zu benutzen)."""
    werte = [0]
    for n in range(1, n_max + 1):
        s = set()
        for r in (1, 2):
            if n >= r:
                for a in range(0, n - r + 1):
                    s.add(werte[a] ^ werte[n - r - a])
        mex = 0
        while mex in s:
            mex += 1
        werte.append(mex)
    return werte


def xor0_geordnet(k, m):
    """Zahl der geordneten Tupel in {0..m}^k mit XOR 0 (Faltung über die XOR-Werte, unabhängig von der Rückwärtsinduktion)."""
    d = {0: 1}
    for _ in range(k):
        nd = {}
        for x, c in d.items():
            for h in range(m + 1):
                nd[x ^ h] = nd.get(x ^ h, 0) + c
        d = nd
    return d.get(0, 0)


def misere_zug_nach_regel(p):
    """Der richtige Misère-Zug nach der Regel (nicht nach der Wahrheit): g ≥ 2 auf Nim-Summe 0; g = 1 den großen Haufen so verkleinern, dass die Einserzahl
    ungerade wird; g = 0 einen Einserhaufen nehmen."""
    groesse = sum(1 for h in p if h >= 2)
    einser = sum(1 for h in p if h == 1)
    if groesse >= 2:
        return sorted(q for q in optionen_nim_roh(p) if _xor(q) == 0)[0]
    if groesse == 1:
        grosser = max(p)
        rest = [h for h in p if h != grosser]
        return sortiert(rest + [0 if einser % 2 == 1 else 1])
    if einser >= 1:
        liste = list(p)
        liste.remove(1)
        return sortiert(liste)
    return None


def _xor(p):
    x = 0
    for h in p:
        x ^= h
    return x


def alle_linien(p, a_dran, pfad, a_zuege):
    """Alle Linien einer Partie: A wählt unter ``a_zuege(p)``, B unter allen Optionen. Rückgabe Liste (Pfad, A gewinnt)."""
    opt = sorted(optionen_nim_roh(p))
    if not opt:
        return [(pfad, a_dran)]   # wer beim leeren Brett am Zug ist, gewinnt (Misère)
    zuege = a_zuege(p) if a_dran else opt
    out = []
    for q in zuege:
        out += alle_linien(q, not a_dran, pfad + [q], a_zuege)
    return out


def normalzuege_gefiltert(p):
    """Normalzüge durch Filtern aller Optionen (Gegenprobe zu `normalzuege`)."""
    opt = sorted(optionen_nim_roh(p))
    return [q for q in opt if _xor(q) == 0] if _xor(p) != 0 else opt
