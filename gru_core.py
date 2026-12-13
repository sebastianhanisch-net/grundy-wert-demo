"""Kern: Spielsumme aus Atomen (Nim-Haufen, Kayles-Reihen), Wahrheit durch Rückwärtsinduktion, mex-Tabellen, Zählungen.

Alle Spiele: Normalspiel (wer nicht ziehen kann, verliert), unparteiisch, zwei Spieler, endlich. Ein Atom ist ('N', n) = Nim-Haufen
oder ('K', n) = Kayles-Reihe (ein Pin oder zwei benachbarte Pins entfernen; der Rest bleibt in null, einer oder zwei Reihen).
Eine Position ist ein sortiertes Tupel von Atomen. Ein Zug ersetzt genau ein Atom durch null, ein oder zwei Atome.

Die Wahrheit (`Wahrheit.gewinnt`) ist die Rückwärtsinduktion über das Produktspiel, ohne mex und ohne XOR: eine Position
ist N, wenn eine Option P ist (leere Optionsmenge: P). Sie bricht beim ersten Gewinnzug ab (`any`) und besucht darum nicht alle erreichbaren Positionen.
Erst danach werden mex, Grundy-Wert und XOR dagegen geprüft (tests/)."""


def atom_zuege(atom):
    """Alle Atome-Mengen, die ein Zug aus `atom` erzeugt, als sortierte Liste von Tupeln (jedes Tupel: 0, 1 oder 2 Atome)."""
    typ, n = atom
    erg = set()
    if typ == "N":
        for m in range(n):
            erg.add(((typ, m),) if m else ())
    elif typ == "K":
        for j in (1, 2):
            if n >= j:
                for a in range(0, (n - j) // 2 + 1):
                    b = n - j - a
                    erg.add(tuple(sorted((typ, x) for x in (a, b) if x > 0)))
    else:
        raise ValueError(typ)
    return sorted(erg)


def optionen(pos):
    """Alle Folgepositionen einer Summe (sortierte Tupel); gleiche Atome werden nur einmal gezogen."""
    erg = set()
    for i, atom in enumerate(pos):
        if i > 0 and pos[i - 1] == atom:
            continue
        rest = pos[:i] + pos[i + 1:]
        for ers in atom_zuege(atom):
            erg.add(tuple(sorted(rest + ers)))
    return erg


def norm(*atome):
    """Sortiertes Tupel ohne leere Atome (Größe 0)."""
    return tuple(sorted(a for a in atome if a[1] > 0))


class Wahrheit:
    """Rückwärtsinduktion über das Produktspiel mit eigener Tabelle (kein versteckter Zustand außerhalb des Objekts)."""

    def __init__(self):
        self.tabelle = {}

    def gewinnt(self, pos):
        """True = der Spieler am Zug gewinnt (N-Position), False = er verliert (P-Position)."""
        v = self.tabelle.get(pos)
        if v is not None:
            return v
        v = any(not self.gewinnt(c) for c in optionen(pos))
        self.tabelle[pos] = v
        return v


def mex(menge):
    """Kleinste nichtnegative ganze Zahl, die in `menge` fehlt."""
    x = 0
    while x in menge:
        x += 1
    return x


def kayles_optionspaare(n):
    """Zahl der ungeordneten Optionspaare (a <= b) beim mex der Reihen 1..n: n(n+1)/2 (je Länge m und Pinzahl j: (m - j) // 2 + 1)."""
    return sum((m - j) // 2 + 1 for m in range(1, n + 1) for j in (1, 2) if m >= j)


def grundy_tabelle(typ, n):
    """Grundy-Werte der Einzelatome 0..n über mex und XOR (zweites Verfahren: nur für Nim und Kayles)."""
    g = [0] * (n + 1)
    for m in range(1, n + 1):
        s = set()
        for ers in atom_zuege((typ, m)):
            x = 0
            for (_, k) in ers:
                x ^= g[k]
            s.add(x)
        g[m] = mex(s)
    return g


def grundy_xor(werte, tabelle):
    """XOR der Grundy-Werte der Komponenten (k - 1 XOR-Operationen bei k Komponenten)."""
    x = 0
    for r in werte:
        x ^= tabelle[r]
    return x


def haufen_die_p_machen(wahrheit, pos, h_max):
    """Alle Nim-Haufen h in 0..h_max, für die „Position + Haufen h“ eine P-Position ist (Definition des Grundy-Wertes; kein mex, kein XOR)."""
    return [h for h in range(h_max + 1) if not wahrheit.gewinnt(norm(*(pos + (("N", h),))))]


def partitionen(m):
    """p(0..m): Zahl der Partitionen (gleich der Zahl der Multimengen, die von einer Kayles-Reihe aus erreichbar sind: p(n + 1))."""
    p = [1] + [0] * m
    for teil in range(1, m + 1):
        for s in range(teil, m + 1):
            p[s] += p[s - teil]
    return p


def erreichbar(start, optionen_fn=optionen):
    """Zahl der von `start` aus erreichbaren Positionen (einschließlich der Startposition), durch Aufzählung."""
    gesehen = {start}
    stapel = [start]
    while stapel:
        s = stapel.pop()
        for c in optionen_fn(s):
            if c not in gesehen:
                gesehen.add(c)
                stapel.append(c)
    return len(gesehen)
