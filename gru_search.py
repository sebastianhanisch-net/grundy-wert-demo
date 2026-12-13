"""Faire Suche („Suche F“) und die Zugreihenfolgen der Kayles- und Nim-Summen.

Suche F heißt hier immer: (1) Abbruch beim ersten Gewinnzug, (2) Tabelle auf kanonischem Schlüssel (sortierte Multimenge; bei Node Kayles die
Restmenge), (3) feste, von der Instanz unabhängige Zugreihenfolge ohne Wahrheitstabelle. Eine Ordnung, die Gewinnzüge aus einer Wahrheitstabelle vorzieht, ist kein faires
Verfahren. Mitte-zuerst nutzt die Spiegelsymmetrie von Kayles (in Einzelreihen gerader Länge ist ihr erstes Kind ein Gewinnzug): eine Heuristik mit Strukturwissen.

Zähleinheiten (nie vermischen): KNOTEN = aufgeklappte Positionen; TREFFER = aus der Tabelle beantwortete Aufrufe; KINDER = erzeugte Kinder
(Durchläufe der Kinderschleife, auch Treffer). Sekunden kommen hier nie vor. Das Budget zählt Knoten: wird es überschritten, bricht die Suche ab."""

from dataclasses import dataclass


class BudgetErreicht(Exception):
    """Intern: die Suche hat mehr Knoten gebraucht als das Budget erlaubt."""


@dataclass(frozen=True)
class Suche:
    gewinnt: bool | None   # None: abgebrochen (Budget), kein Ausgang
    knoten: int            # bei Abbruch: Budget + 1 (über dem Budget)
    treffer: int
    kinder: int
    abgebrochen: bool


def suche_f(wurzel, kinder, schluessel=None, mit_tabelle=True, budget_knoten=None):
    """Suche mit Abbruch beim ersten Gewinnzug. `kinder(s)` liefert die Folgepositionen in fester Reihenfolge, `schluessel(s)` den Tabellenschlüssel
    (Standard: die Position selbst). Ohne Tabelle (`mit_tabelle=False`): reiner Baum. `budget_knoten`: Höchstzahl der Knoten (None: unbegrenzt)."""
    memo = {}
    z = [0, 0, 0]  # Knoten, Treffer, erzeugte Kinder
    grenze = float("inf") if budget_knoten is None else budget_knoten

    def rek(s):
        k = s if schluessel is None else schluessel(s)
        if mit_tabelle and k in memo:
            z[1] += 1
            return memo[k]
        z[0] += 1
        if z[0] > grenze:
            raise BudgetErreicht
        v = False
        for c in kinder(s):
            z[2] += 1
            if not rek(c):
                v = True
                break
        if mit_tabelle:
            memo[k] = v
        return v

    try:
        w = rek(wurzel)
    except BudgetErreicht:
        return Suche(None, z[0], z[1], z[2], True)
    return Suche(w, z[0], z[1], z[2], False)


def suche_alphabeta(wurzel, kinder, schluessel=None, mit_tabelle=True):
    """Negamax mit Fenster (-1, +1) auf den zwei Werten Verlust (-1) und Gewinn (+1): der Hinweis, dass Alpha-Beta hier nichts Eigenes bringt.
    Rückgabe wie `suche_f` (ohne Budget)."""
    memo = {}
    z = [0, 0, 0]

    def negamax(s, alpha, beta):
        k = s if schluessel is None else schluessel(s)
        if mit_tabelle and k in memo:
            z[1] += 1
            return memo[k]
        z[0] += 1
        best = -1
        for c in kinder(s):
            z[2] += 1
            val = -negamax(c, -beta, -alpha)
            if val > best:
                best = val
            if best > alpha:
                alpha = best
            if alpha >= beta:
                break
        if mit_tabelle:
            memo[k] = best
        return best

    w = negamax(wurzel, -1, 1) == 1
    return Suche(w, z[0], z[1], z[2], False)


# ---------------------------------------------------------------------------------------------------------------- Zugreihenfolgen
def kinder_kayles_natuerlich(state):
    """Kayles-Multimenge (sortiertes Tupel von Reihenlängen), Ordnung „natürlich“: Reihen aufsteigend, 1 Pin vor 2 Pins, Teilung von außen nach innen
    (Reihe der Länge r - j wird in (a, b) mit a = 0, 1, ... geteilt)."""
    seen = set()
    for i, r in enumerate(state):
        if i > 0 and state[i - 1] == r:
            continue
        rest = state[:i] + state[i + 1:]
        for j in (1, 2):
            if r >= j:
                for a in range(0, (r - j) // 2 + 1):
                    b = r - j - a
                    neu = rest + ((a,) if a > 0 else ()) + ((b,) if b > 0 else ())
                    t = tuple(sorted(neu))
                    if t not in seen:
                        seen.add(t)
                        yield t


def kinder_kayles_mitte(state):
    """Ordnung „Mitte-zuerst“: Reihen von der längsten, 2 Pins vor 1 Pin, Teilung von der Mitte nach außen (a = (r - j) // 2 abwärts)."""
    seen = set()
    for i in range(len(state) - 1, -1, -1):
        r = state[i]
        if i < len(state) - 1 and state[i + 1] == r:
            continue
        rest = state[:i] + state[i + 1:]
        for j in (2, 1):
            if r >= j:
                for a in range((r - j) // 2, -1, -1):
                    b = r - j - a
                    neu = rest + ((a,) if a > 0 else ()) + ((b,) if b > 0 else ())
                    t = tuple(sorted(neu))
                    if t not in seen:
                        seen.add(t)
                        yield t


def kinder_kayles_maske(m):
    """Rohes Brett (Bitmaske, Bit = Pin steht): von links nach rechts je Pin erst ein Pin, dann das Paar (i, i + 1)."""
    x = m
    while x:
        low = x & -x
        yield m ^ low
        if m & (low << 1):
            yield m ^ (low | (low << 1))
        x ^= low


def brett(reihen):
    """Bitmaske eines Kayles-Bretts: die Reihen stehen hintereinander, getrennt durch je ein leeres Feld."""
    m = 0
    pos = 0
    for r in reihen:
        m |= ((1 << r) - 1) << pos
        pos += r + 1
    return m


def kinder_nim_sortiert(s):
    """Nim-Multimenge (sortiertes Tupel): Haufen von links, neue Größe aufsteigend; gleiche Haufen nur einmal."""
    vor = -1
    for i, h in enumerate(s):
        if h == vor:
            continue
        vor = h
        for neu in range(h):
            yield tuple(sorted(s[:i] + (neu,) + s[i + 1:]))


def kinder_nim_geordnet(s):
    """Nim-Tupel in gegebener Reihenfolge (Tabelle auf geordneten Tupeln): Haufen von links, neue Größe aufsteigend."""
    for i, h in enumerate(s):
        for neu in range(h):
            yield s[:i] + (neu,) + s[i + 1:]
