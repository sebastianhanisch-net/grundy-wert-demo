"""Plotly-Abbildungen. Alle Achsen sind gesperrt (fixedrange), damit Touch-Geräte beim Scrollen nicht am Diagramm hängen bleiben.

Zähleinheiten werden nie in einem Diagramm vermischt: Positionen (Knoten, Zustände, Komponentenzustände) und Züge (erzeugte Kinder, Optionen) stehen in
getrennten Diagrammen, Optionspaare der Grundy-Rechnung ebenfalls."""

import plotly.graph_objects as go

import gru_constants as C

METHODEN = (
    ("baum", "Baum ohne Tabelle (Bitmaske)", C.COLOR_BAUM),
    ("maske", "Tabelle auf Bitmaske", C.COLOR_MASKE),
    ("nat", "Suche F, Tabelle auf Multimenge, natürlich", C.COLOR_NAT),
    ("mitte", "Suche F, Tabelle auf Multimenge, Mitte-zuerst", C.COLOR_MITTE),
)


def lock_axes(fig):
    fig.update_xaxes(fixedrange=True)
    fig.update_yaxes(fixedrange=True)
    return fig


def _base(fig, height=340):
    fig.update_layout(height=height, margin=dict(l=10, r=10, t=10, b=10), legend=dict(orientation="h", y=-0.25), plot_bgcolor="rgba(0,0,0,0)")
    return lock_axes(fig)


def build_e1(r):
    """P/N der Summe „Position + Haufen h“ für alle geprüften Haufen h: genau ein Haufen macht sie zu P."""
    hs = list(range(r["h_max"] + 1))
    ist_p = [h in r["p_haufen"] for h in hs]
    fig = go.Figure(go.Bar(
        x=[str(h) for h in hs], y=[1] * len(hs), marker_color=[C.COLOR_NAT if p else C.COLOR_GRAU for p in ist_p],
        text=["P" if p else "N" for p in ist_p], textposition="inside", hovertemplate="Haufen h = %{x}: %{text}<extra></extra>", showlegend=False,
    ))
    fig.update_xaxes(title_text="Nim-Haufen h, der zur Position addiert wird", type="category")
    fig.update_yaxes(visible=False, range=[0, 1.1])
    return _base(fig, 200)


def build_e3_knoten(z, budget):
    """Median der Knoten je Methode (log); Methoden, deren Läufe alle über dem Budget lagen, stehen als graue Säule in Höhe des Budgets."""
    namen, werte, farben, texte = [], [], [], []
    for key, name, farbe in METHODEN:
        f = z.get(key)
        if f is None or f["laeufe"] == 0:
            continue
        namen.append(name)
        if f["im_budget"] > 0:
            werte.append(f["median"])
            farben.append(farbe)
            texte.append(f"{f['median']:,}".replace(",", " ") + ("" if f["im_budget"] == f["laeufe"] else f" ({f['laeufe'] - f['im_budget']} von {f['laeufe']} über Budget)"))
        else:
            werte.append(budget)
            farben.append(C.COLOR_GRAU)
            texte.append(f"alle {f['laeufe']} über Budget")
    fig = go.Figure(go.Bar(y=namen, x=werte, orientation="h", marker_color=farben, text=texte, textposition="auto", hovertemplate="%{y}: %{text}<extra></extra>", showlegend=False))
    fig.add_vline(x=budget, line_dash="dash", line_color="rgba(120,120,120,0.9)", annotation_text="Budget", annotation_position="top")
    fig.update_xaxes(title_text="Knoten (Median der Läufe im Budget; logarithmisch)", type="log")
    fig.update_yaxes(autorange="reversed")
    return _base(fig, 260)


def build_e4(rows, budget):
    """Knoten der Einzelreihe über n für die vier Methoden (logarithmisch) mit dem Budget als Linie; Punkte über der Obergrenze fehlen."""
    fig = go.Figure()
    for key, name, farbe in METHODEN:
        pts = [(r["n"], r[key][0]) for r in rows if isinstance(r[key], list)]
        if pts:
            fig.add_trace(go.Scatter(x=[p[0] for p in pts], y=[p[1] for p in pts], mode="lines+markers", name=name, line=dict(color=farbe, width=2),
                                     hovertemplate="n = %{x}: %{y:,} Knoten<extra></extra>"))
    fig.add_hline(y=budget, line_dash="dash", line_color="rgba(120,120,120,0.9)", annotation_text="Budget", annotation_position="top left")
    fig.update_xaxes(title_text="Pins der Einzelreihe n")
    fig.update_yaxes(title_text="Knoten (logarithmisch)", type="log")
    return _base(fig, 360)


def build_e4_grundy(rows):
    """Optionspaare der Grundy-Rechnung über n (andere Einheit als die Knoten: eigenes Diagramm)."""
    fig = go.Figure(go.Scatter(x=[r["n"] for r in rows], y=[r["optionspaare"] for r in rows], mode="lines+markers", line=dict(color=C.COLOR_GRUNDY, width=2),
                               name="Optionspaare n(n + 1) / 2", hovertemplate="n = %{x}: %{y:,} Optionspaare<extra></extra>"))
    fig.update_xaxes(title_text="längste Reihe n")
    fig.update_yaxes(title_text="Optionspaare (a ≤ b), ungeordnet")
    return _base(fig, 240)


def _balken(namen, werte, farben, x_titel, hoehe=240):
    fig = go.Figure(go.Bar(y=namen, x=werte, orientation="h", marker_color=farben, text=[f"{w:,}".replace(",", " ") for w in werte], textposition="auto", showlegend=False,
                           hovertemplate="%{y}: %{text}<extra></extra>"))
    fig.update_xaxes(title_text=x_titel, type="log")
    fig.update_yaxes(autorange="reversed")
    return _base(fig, hoehe)


def build_nk_positionen(z):
    """Node Kayles, Einheit Positionen: alle Zustände, Knoten der Suche F, Komponentenzustände der Zerlegung (Median über die Graphen)."""
    return _balken(["Zustände (alle Restmengen)", "Knoten Suche F", "Komponentenzustände"], [max(z["zustaende"], 1), max(z["knoten"], 1), max(z["komponentenzustaende"], 1)],
                   [C.COLOR_GRAU, C.COLOR_NAT, C.COLOR_GRUNDY], "Positionen (Median, logarithmisch)")


def build_nk_zuege(z):
    """Node Kayles, Einheit Züge: erzeugte Kinder der Suche F gegen beim mex betrachtete Optionen (Median über die Graphen)."""
    return _balken(["erzeugte Kinder Suche F", "Optionen der Zerlegung"], [max(z["kinder"], 1), max(z["optionen"], 1)], [C.COLOR_NAT, C.COLOR_GRUNDY],
                   "Züge (Median, logarithmisch)", 200)


def build_geo(zeilen):
    """Geography: Zustände und Knoten der Suche F über n (beide Einheiten Positionen; Median über die Graphen)."""
    fig = go.Figure()
    zs = [(z["n"], z["zustaende"]) for z in zeilen if z["zustaende"]]
    if zs:
        fig.add_trace(go.Scatter(x=[a for a, _ in zs], y=[b for _, b in zs], mode="lines+markers", name="Zustände (alle)", line=dict(color=C.COLOR_GRAU, width=2)))
    ks = [(z["n"], z["knoten"]) for z in zeilen if z["knoten"]]
    if ks:
        fig.add_trace(go.Scatter(x=[a for a, _ in ks], y=[b for _, b in ks], mode="lines+markers", name="Knoten Suche F", line=dict(color=C.COLOR_NAT, width=2)))
    fig.update_xaxes(title_text="Knoten des Graphen n")
    fig.update_yaxes(title_text="Positionen (Median, logarithmisch)", type="log")
    return _base(fig, 300)
