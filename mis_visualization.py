"""Plotly-Abbildungen. Alle Achsen sind gesperrt (fixedrange), damit Touch-Geräte beim Scrollen nicht am Diagramm hängen bleiben."""

import plotly.graph_objects as go

import mis_algorithm as A
import mis_constants as C

KLASSEN_GITTER = ("in beiden Regeln P", "in beiden Regeln N", "nur im Normalspiel P (Misère N)", "nur in Misère P (Normalspiel N)")
_FARBEN_GITTER = (C.COLOR_BEIDE_P, C.COLOR_BEIDE_N, C.COLOR_ABWEICHUNG, C.COLOR_MISERE)


def lock_axes(fig):
    fig.update_xaxes(fixedrange=True)
    fig.update_yaxes(fixedrange=True)
    return fig


def _base(fig, height=360):
    fig.update_layout(height=height, margin=dict(l=10, r=10, t=10, b=10), legend=dict(orientation="h", y=-0.2), plot_bgcolor="rgba(0,0,0,0)")
    return lock_axes(fig)


def _diskrete_skala(farben):
    """Farbskala mit scharfen Stufen für ganzzahlige Klassen 0 bis n - 1 (zmin = -0,5, zmax = n - 0,5)."""
    n = len(farben)
    skala = []
    for i, f in enumerate(farben):
        skala += [[i / n, f], [(i + 1) / n, f]]
    return skala


def klasse_gitter(normal_gewinnt: bool, misere_gewinnt: bool) -> int:
    """0 = in beiden Regeln P, 1 = in beiden N, 2 = nur Normalspiel P, 3 = nur Misère P."""
    if not normal_gewinnt and not misere_gewinnt:
        return 0
    if normal_gewinnt and misere_gewinnt:
        return 1
    return 2 if not normal_gewinnt else 3


def build_gitter(m: int, wahr_normal: dict, wahr_misere: dict):
    """Nim mit k = 2: Gitter der Haufengrößen (a, b) mit 0 bis m; jede Zelle zeigt „Normalspiel/Misère“ als N oder P."""
    z, text = [], []
    for b in range(m + 1):
        zr, tr = [], []
        for a in range(m + 1):
            p = A.norm((a, b))
            n, s = wahr_normal[p], wahr_misere[p]
            zr.append(klasse_gitter(n, s))
            tr.append(f"{'N' if n else 'P'}/{'N' if s else 'P'}")
        z.append(zr)
        text.append(tr)
    fig = go.Figure(go.Heatmap(
        z=z, x=list(range(m + 1)), y=list(range(m + 1)), text=text, texttemplate="%{text}", zmin=-0.5, zmax=3.5,
        colorscale=_diskrete_skala(_FARBEN_GITTER), showscale=False, xgap=2, ygap=2,
        hovertemplate="Haufen 1 = %{x}, Haufen 2 = %{y}: %{text} (Normalspiel/Misère)<extra></extra>",
    ))
    for i, name in enumerate(KLASSEN_GITTER):  # Legende: unsichtbare Spuren mit den Klassenfarben
        fig.add_trace(go.Scatter(x=[None], y=[None], mode="markers", marker=dict(size=12, color=_FARBEN_GITTER[i], symbol="square"), name=name))
    fig.update_xaxes(title_text="Haufen 1", dtick=1)
    fig.update_yaxes(title_text="Haufen 2", dtick=1)
    return _base(fig, height=430)


def build_einzelreihen(ref: dict):
    """Kayles: eine einzelne Reihe der Länge n = 0 bis n_max, Ausgang im Normalspiel (obere Zeile) und in Misère (untere Zeile); eingefroren."""
    n_max = ref["n_max"]
    z, text = [], []
    for zeile in (ref["normal"], ref["misere"]):
        z.append([0 if c == "P" else 1 for c in zeile])
        text.append(list(zeile))
    fig = go.Figure(go.Heatmap(
        z=z, x=list(range(n_max + 1)), y=["Normalspiel", "Misère"], text=text, texttemplate="%{text}", zmin=-0.5, zmax=1.5,
        colorscale=_diskrete_skala((C.COLOR_ABWEICHUNG, C.COLOR_BEIDE_N)), showscale=False, xgap=1, ygap=2,
        hovertemplate="Reihe der Länge %{x}, %{y}: %{text}<extra></extra>",
    ))
    fig.update_xaxes(title_text="Länge n der Reihe (Pins)", dtick=5)
    fig.update_yaxes(autorange="reversed")
    return _base(fig, height=210)


def build_anteil(ref: dict):
    """Anteil falscher erster Normalzüge je k (geordnete Startstellungen), je m eine Balkengruppe; logarithmische Achse; eingefroren."""
    fig = go.Figure()
    farben = {7: C.COLOR_NORMAL, 11: C.COLOR_MISERE}
    for m in C.RASTER_M:
        zellen = [z for z in ref["erster_zug"] if z["m"] == m]
        werte = [100 * z["falsch_ordnet"] / z["nenner_ordnet"] for z in zellen]
        fig.add_trace(go.Bar(
            x=[z["k"] for z in zellen], y=werte, name=f"m = {m}", marker_color=farben.get(m, C.COLOR_GRAU),
            customdata=[[z["falsch_ordnet"], z["nenner_ordnet"]] for z in zellen],
            hovertemplate="k = %{x}: %{customdata[0]} von %{customdata[1]} Startstellungen<extra>" + f"m = {m}" + "</extra>",
        ))
    fig.update_xaxes(title_text="Zahl der Haufen k", dtick=1)
    fig.update_yaxes(title_text="falsche erste Züge (%, log. Skala)", type="log", range=[-1.5, 2.3],
                     tickvals=[0.1, 1, 10, 100], ticktext=["0,1", "1", "10", "100"])
    fig.update_layout(barmode="group")
    return _base(fig)


def build_partie(partie: A.Partie):
    """Eine gespielte Partie: Haufengrößen vor jedem Zug (Spalten) je Haufen (Zeilen); ✗ markiert einen Fehlzug (Gewinnstellung weitergegeben)."""
    positionen = [partie.start] + [z.nach for z in partie.protokoll]
    k = len(partie.start)
    labels = ["Start"] + [f"{z.nr} {z.wer}{' ✗' if z.fehler else ''}" for z in partie.protokoll]
    z = [[pos[i] for pos in positionen] for i in range(k)]
    text = [[str(v) if v else "" for v in zeile] for zeile in z]
    top = max(max(zeile) for zeile in z) or 1
    fig = go.Figure(go.Heatmap(
        z=z, x=labels, y=[f"Haufen {i + 1}" for i in range(k)], text=text, texttemplate="%{text}", zmin=0, zmax=top,
        colorscale=[[0, "#ffffff"], [1, C.COLOR_MISERE]], showscale=False, xgap=2, ygap=2,
        hovertemplate="%{y} nach %{x}: %{z} Steine<extra></extra>",
    ))
    fig.update_xaxes(title_text="Zug (A beginnt; ✗ = Fehlzug)", type="category")
    fig.update_yaxes(autorange="reversed")
    return _base(fig, height=max(200, 60 * k + 120))
