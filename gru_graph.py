"""Graphenspiele: Node Kayles (zerfällt in Komponenten) und Geography (keine Summe, die Marke gehört beiden Seiten).

Node Kayles (Normalspiel): ein Knoten wird gewählt, er und alle seine Nachbarn werden entfernt; wer keinen Knoten mehr wählen kann, verliert.
Eine Position ist die Restmenge der Knoten (Bitmaske). Sie zerfällt in Zusammenhangskomponenten, die eine Spielsumme bilden.
Geography (gerichteter Graph, Startknoten 0, die Marke wandert entlang eines Pfeils, kein Knoten wird zweimal besucht; wer nicht ziehen kann, verliert):
eine Position ist (Knoten der Marke, Menge der besuchten Knoten); es gibt keine unabhängigen Teile.

Zähleinheiten: ZUSTÄNDE = alle Positionen der vollständigen Rückwärtsinduktion; KOMPONENTENZUSTÄNDE = Einträge der Grundy-Tabelle über Komponenten;
OPTIONEN = beim mex betrachtete Züge (über zusammenhängende Positionen); die Suche F zählt Knoten, Treffer und erzeugte Kinder (gru_search)."""

from gru_core import mex


class ZuVieleZustaende(Exception):
    """Intern: die vollständige Rückwärtsinduktion hat mehr Zustände als die Grenze."""


# ---------------------------------------------------------------------------------------------------------------- Node Kayles
def zufallsgraph(n, p, rng):
    """G(n, p): jede der n(n-1)/2 Kanten (Reihenfolge a < b, aufsteigend) mit Wahrscheinlichkeit p. Rückgabe: Kantenliste je Knoten (a < b)."""
    lst = [[] for _ in range(n)]
    for a in range(n):
        for b in range(a + 1, n):
            if rng.random() < p:
                lst[a].append(b)
    return lst


def nk_graph(adjlisten):
    """Bitmasken: `adj[v]` = Nachbarn von v, `nb[v]` = v und seine Nachbarn (geschlossene Nachbarschaft). Kanten nur in einer Richtung angeben."""
    n = len(adjlisten)
    nb = [(1 << v) for v in range(n)]
    adj = [0] * n
    for v, lst in enumerate(adjlisten):
        for u in lst:
            adj[v] |= 1 << u
            adj[u] |= 1 << v
            nb[v] |= 1 << u
            nb[u] |= 1 << v
    return adj, nb


def nk_wahrheit(S, nb, memo):
    """Wahrheit: True = der Spieler am Zug gewinnt, durch vollständige Rückwärtsinduktion über alle erreichbaren Restmengen (kein mex, kein XOR).
    `memo` füllt sich mit allen erreichbaren Restmengen: len(memo) ist die Zahl der Zustände."""
    if S in memo:
        return memo[S]
    x = S
    res = []
    while x:
        low = x & -x
        v = low.bit_length() - 1
        x ^= low
        res.append(nk_wahrheit(S & ~nb[v], nb, memo))
    v = any(not r for r in res)
    memo[S] = v
    return v


def nk_kinder_fn(nb):
    """Zugreihenfolge der Suche F für Node Kayles: Knoten aufsteigend; liefert die Restmengen."""
    def kinder(S):
        x = S
        while x:
            low = x & -x
            v = low.bit_length() - 1
            x ^= low
            yield S & ~nb[v]
    return kinder


def nk_komponenten(S, adj):
    """Zusammenhangskomponenten der Restmenge S (Bitmasken)."""
    out = []
    while S:
        low = S & -S
        comp = low
        front = low
        while front:
            v = (front & -front).bit_length() - 1
            front &= front - 1
            neu = adj[v] & S & ~comp
            comp |= neu
            front |= neu
        out.append(comp)
        S &= ~comp
    return out


class NkGrundy:
    """Grundy-Wert über Zusammenhangskomponenten. `tabelle`: Komponentenzustände (Einträge), `optionen`: beim mex betrachtete Züge."""

    def __init__(self, adj, nb):
        self.adj = adj
        self.nb = nb
        self.tabelle = {}
        self.optionen = 0

    def wert(self, S):
        if S == 0:
            return 0
        cs = nk_komponenten(S, self.adj)
        if len(cs) > 1:
            x = 0
            for c in cs:
                x ^= self.wert(c)
            return x
        if S in self.tabelle:
            return self.tabelle[S]
        opts = set()
        y = S
        while y:
            low = y & -y
            v = low.bit_length() - 1
            y ^= low
            self.optionen += 1
            opts.add(self.wert(S & ~self.nb[v]))
        m = mex(opts)
        self.tabelle[S] = m
        return m


# ---------------------------------------------------------------------------------------------------------------- Geography
def zufalls_digraph(n, c, rng):
    """Zufälliger gerichteter Graph: jeder Pfeil u -> v (u != v, Reihenfolge u, dann v) mit Wahrscheinlichkeit c / (n - 1). Rückgabe: `out[u]` als Bitmaske."""
    out = [0] * n
    for u in range(n):
        for v in range(n):
            if u != v and rng.random() < c / (n - 1):
                out[u] |= 1 << v
    return out


def vollstaendiger_digraph(n):
    return [((1 << n) - 1) & ~(1 << v) for v in range(n)]


def geo_wahr(out, v, bes, memo, max_zustaende=None):
    """Wahrheit für Geography: True = der Spieler am Zug (Marke auf v, besucht = bes) gewinnt. Vollständige Rückwärtsinduktion über alle Zustände;
    `len(memo)` ist die Zahl der Zustände. Mit `max_zustaende`: Abbruch (ZuVieleZustaende), sobald es mehr werden."""
    key = (v, bes)
    if key in memo:
        return memo[key]
    if max_zustaende is not None and len(memo) >= max_zustaende:
        raise ZuVieleZustaende
    x = out[v] & ~bes
    res = False
    while x:
        low = x & -x
        w = low.bit_length() - 1
        x ^= low
        if not geo_wahr(out, w, bes | low, memo, max_zustaende):
            res = True
    memo[key] = res
    return res


def geo_kinder_fn(out):
    """Zugreihenfolge der Suche F für Geography: Zielknoten aufsteigend; Position (Marke, besuchte Menge)."""
    def kinder(st):
        v, bes = st
        x = out[v] & ~bes
        while x:
            low = x & -x
            x ^= low
            yield (low.bit_length() - 1, bes | low)
    return kinder
