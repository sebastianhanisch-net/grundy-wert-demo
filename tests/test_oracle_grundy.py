"""Orakel gegen die Definition (ORACLE-PLAYBOOK, DEMO-PLAYBOOK §12): ein anderer Rechenweg als der der Demo.

Die Demo rechnet Kayles über Reihen und Zerlegung (Multimengen, mex, XOR). Das Orakel hier spielt das Spiel auf dem ROHEN Brett (eine Bitmaske der
stehenden Pins, ein Zug entfernt einen Pin oder zwei benachbarte Pins) und rechnet den Grundy-Wert nach der Definition als mex über ALLE Folgebretter,
ohne Zerlegung in Reihen und ohne XOR. Dasselbe für Nim (geordnete Tupel), Node Kayles (Mengen) und Geography (Pfade). Erst danach wird verglichen.
Die Größen bleiben klein (alles zusammen unter 10 Sekunden)."""

import itertools
from functools import lru_cache

import pytest

import gru_core as K
import gru_graph as G
import gru_search as S
from gru_rng import SplitMix64


# ---------------------------------------------------------------------------------------------------------------- Kayles auf dem rohen Brett
@lru_cache(maxsize=None)
def brett_wert(maske):
    """Grundy-Wert eines rohen Kayles-Bretts nach der Definition: mex über alle Folgebretter (kein Zerlegen, kein XOR)."""
    folge = set()
    m = maske
    while m:
        low = m & -m
        folge.add(brett_wert(maske ^ low))
        if maske & (low << 1):
            folge.add(brett_wert(maske ^ (low | (low << 1))))
        m ^= low
    w = 0
    while w in folge:
        w += 1
    return w


def reihen_brett(reihen):
    """Reihen mit je einem leeren Feld dazwischen (dieselbe Anordnung wie gru_search.brett, hier unabhängig geschrieben)."""
    m, pos = 0, 0
    for r in reihen:
        for i in range(r):
            m |= 1 << (pos + i)
        pos += r + 1
    return m


def test_einzelreihen_stimmen_mit_dem_rohen_brett_ueberein():
    g = K.grundy_tabelle("K", 16)
    for n in range(0, 17):
        assert brett_wert(reihen_brett((n,))) == g[n], n


def test_summen_von_reihen_stimmen_mit_dem_rohen_brett_ueberein():
    g = K.grundy_tabelle("K", 12)
    for reihen in [(3, 4, 5), (6, 6), (2, 5, 7), (1, 1, 1, 1), (8, 3), (4, 4, 4)]:
        erwartet = 0
        for r in reihen:
            erwartet ^= g[r]
        assert brett_wert(reihen_brett(reihen)) == erwartet, reihen


def test_brett_zerlegt_sich_nicht_von_alleine_aber_der_wert_ist_xor():
    # ein Brett mit zwei Reihen ist EIN Spiel (kein Produkt): sein Wert nach Definition ist das XOR der Reihenwerte (Satz von Sprague-Grundy)
    assert brett_wert(reihen_brett((1, 4))) == brett_wert(reihen_brett((1,))) ^ brett_wert(reihen_brett((4,))) == 0


# ---------------------------------------------------------------------------------------------------------------- Nim auf geordneten Tupeln
@lru_cache(maxsize=None)
def nim_gewinnt(haufen):
    """Gewinnt der Spieler am Zug? Rückwärtsinduktion auf geordneten Tupeln (kein Sortieren, kein XOR)."""
    for i, h in enumerate(haufen):
        for neu in range(h):
            if not nim_gewinnt(haufen[:i] + (neu,) + haufen[i + 1:]):
                return True
    return False


def test_nim_xor_stimmt_mit_der_rueckwaertsinduktion_ueberein():
    for k in (2, 3):
        for haufen in itertools.product(range(0, 8), repeat=k):
            x = 0
            for h in haufen:
                x ^= h
            assert (x != 0) == nim_gewinnt(haufen), haufen
    for haufen in itertools.product(range(0, 5), repeat=4):
        x = 0
        for h in haufen:
            x ^= h
        assert (x != 0) == nim_gewinnt(haufen), haufen


def test_wahrheit_der_demo_stimmt_mit_dem_nim_orakel_ueberein(wahrheit):
    for haufen in itertools.product(range(0, 6), repeat=3):
        pos = K.norm(*[("N", h) for h in haufen])
        assert wahrheit.gewinnt(pos) == nim_gewinnt(haufen), haufen


def test_kayles_wahrheit_der_demo_stimmt_mit_dem_rohen_brett_ueberein(wahrheit):
    # P/N einer Summe aus dem rohen Brett: gewinnt das Brett, wenn es Wert <> 0 hat (Definition: N genau dann, wenn eine Option P ist; hier über den Wert)
    for reihen in [(1, 4), (2, 2), (1, 2), (3, 5), (5,), (2, 3, 4), (6, 6), (7, 3, 2)]:
        pos = K.norm(*[("K", r) for r in reihen])
        assert wahrheit.gewinnt(pos) == (brett_wert(reihen_brett(reihen)) != 0), reihen


# ---------------------------------------------------------------------------------------------------------------- Node Kayles auf Mengen
def nk_wert_roh(knoten, nachbarn):
    """Grundy-Wert von Node Kayles auf einer Knotenmenge (frozenset) nach der Definition: mex über alle Folgemengen (kein Zerlegen in Komponenten)."""
    @lru_cache(maxsize=None)
    def w(s):
        folge = {w(s - ({v} | nachbarn[v])) for v in s}
        x = 0
        while x in folge:
            x += 1
        return x

    return w(frozenset(knoten))


def alle_graphen(n):
    paare = list(itertools.combinations(range(n), 2))
    for maske in range(1 << len(paare)):
        yield [p for i, p in enumerate(paare) if maske >> i & 1]


def test_node_kayles_alle_graphen_auf_5_knoten():
    n = 5
    for kanten in alle_graphen(n):
        nachbarn = {v: frozenset() for v in range(n)}
        lst = [[] for _ in range(n)]
        for a, b in kanten:
            nachbarn[a] = nachbarn[a] | {b}
            nachbarn[b] = nachbarn[b] | {a}
            lst[a].append(b)
        roh = nk_wert_roh(range(n), nachbarn)
        adj, nb = G.nk_graph(lst)
        voll = (1 << n) - 1
        assert G.NkGrundy(adj, nb).wert(voll) == roh, kanten
        assert G.nk_wahrheit(voll, nb, {}) == (roh != 0), kanten


def test_node_kayles_zufaellige_graphen_auf_8_knoten():
    for seed in range(60):
        lst = G.zufallsgraph(8, 0.25 + 0.01 * (seed % 10), SplitMix64(1000 + seed))
        nachbarn = {v: frozenset() for v in range(8)}
        for a, bs in enumerate(lst):
            for b in bs:
                nachbarn[a] = nachbarn[a] | {b}
                nachbarn[b] = nachbarn[b] | {a}
        roh = nk_wert_roh(range(8), nachbarn)
        adj, nb = G.nk_graph(lst)
        assert G.NkGrundy(adj, nb).wert(255) == roh, seed
        assert G.nk_wahrheit(255, nb, {}) == (roh != 0), seed


# ---------------------------------------------------------------------------------------------------------------- Geography auf Pfaden
def geo_roh(ziele, v, besucht):
    """Gewinnt der Spieler am Zug (Marke auf v)? Rückwärtsinduktion über Pfade (Tupel besuchter Knoten), ohne Zustandstabelle."""
    return any(not geo_roh(ziele, w, besucht + (w,)) for w in ziele[v] if w not in besucht)


def test_geography_zufaellige_digraphen_stimmen_mit_der_pfadsuche_ueberein():
    for seed in range(120):
        n = 5 + seed % 3
        out = G.zufalls_digraph(n, 2.0 + (seed % 4), SplitMix64(seed))
        ziele = [[w for w in range(n) if out[v] >> w & 1] for v in range(n)]
        erwartet = geo_roh(ziele, 0, (0,))
        assert G.geo_wahr(out, 0, 1, {}) == erwartet, seed
        assert S.suche_f((0, 1), G.geo_kinder_fn(out)).gewinnt == erwartet, seed


def test_pfadsuche_selbst_am_handbeispiel():
    # Weg 0 -> 1 -> 2: der Beginner zieht nach 1, der Gegner nach 2, dann ist der Beginner am Zug ohne Pfeil und verliert: P
    ziele = [[1], [2], []]
    assert geo_roh(ziele, 0, (0,)) is False
    # Weg 0 -> 1: der Beginner zieht nach 1, der Gegner kann nicht ziehen: N
    assert geo_roh([[1], []], 0, (0,)) is True


@pytest.mark.parametrize("n", [2, 3, 4, 5])
def test_vollstaendiger_digraph_wahrheit_ist_n_gerade(n):
    # K_n: jeder Zug darf zu jedem unbesuchten Knoten, also werden immer alle n - 1 weiteren Knoten besucht; der Beginner gewinnt genau bei geradem n
    # (von Hand: n = 2 ein Zug, der Gegner steht fest; n = 3 zwei Züge, der Beginner steht fest)
    out = G.vollstaendiger_digraph(n)
    ziele = [[w for w in range(n) if out[v] >> w & 1] for v in range(n)]
    erwartet = geo_roh(ziele, 0, (0,))
    assert G.geo_wahr(out, 0, 1, {}) == erwartet
    assert erwartet == (n % 2 == 0)
