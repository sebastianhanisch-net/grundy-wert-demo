"""Graphenspiele und Instanzen: Handbeispiele (Node Kayles, Geography), Zerlegung in Komponenten, Zählungen, Erzeugung der Instanzen."""

import pytest

import gru_core as K
import gru_graph as G
import gru_instanzen as I
import gru_measure as M
import gru_search as S
from gru_rng import SplitMix64


def nk_wert(lst):
    adj, nb = G.nk_graph(lst)
    return G.NkGrundy(adj, nb).wert((1 << len(lst)) - 1)


# ---------------------------------------------------------------------------------------------------------------- Node Kayles
def test_node_kayles_handbeispiele():
    # Weg 0-1-2: Knoten 1 wählen entfernt alles (Wert 0); Knoten 0 wählen entfernt 0, 1 und lässt {2} (Wert 1); ebenso Knoten 2 -> {0} (1). mex {0, 1} = 2
    assert nk_wert([[1], [2], []]) == 2
    # Kreis 4: jeder Zug entfernt einen Knoten und seine zwei Nachbarn und lässt einen Knoten (Wert 1): mex {1} = 0
    assert nk_wert([[1, 3], [2], [3], []]) == 0
    # Dreieck: jeder Zug entfernt alles: mex {0} = 1
    assert nk_wert([[1, 2], [2], []]) == 1
    # Stern mit 3 Blättern (Mitte 0): Mitte entfernt alles (0); ein Blatt entfernt sich und die Mitte, lässt zwei einzelne Blätter (1 ^ 1 = 0): mex {0} = 1
    assert nk_wert([[1, 2, 3], [], [], []]) == 1


def test_node_kayles_ohne_kanten_ist_nim_der_einzelknoten():
    # n isolierte Knoten sind n Komponenten vom Wert 1: der Wert ist n mod 2
    for n in range(1, 8):
        assert nk_wert([[] for _ in range(n)]) == n % 2


def test_node_kayles_komponenten_und_nachbarschaften():
    adj, nb = G.nk_graph([[1], [], [3], []])
    assert nb[0] == 0b0011 and nb[1] == 0b0011 and nb[2] == 0b1100
    comps = G.nk_komponenten(0b1111, adj)
    assert sorted(comps) == [0b0011, 0b1100]
    assert G.nk_komponenten(0b0101, adj) == [0b0001, 0b0100]
    assert G.nk_komponenten(0, adj) == []


def test_node_kayles_zaehlungen_auf_dem_weg():
    # Weg 3: erreichbare Restmengen: {0,1,2}, {2}, {0}, {} = 4 Zustände der Rückwärtsinduktion
    adj, nb = G.nk_graph([[1], [2], []])
    memo = {}
    assert G.nk_wahrheit(0b111, nb, memo) is True
    assert len(memo) == 4
    g = G.NkGrundy(adj, nb)
    assert g.wert(0b111) == 2
    # Komponentenzustände: nur zusammenhängende Mengen mit Eintrag: {0,1,2}, {2}, {0} = 3; Optionen: 3 Züge auf dem Weg + 1 + 1 = 5
    assert len(g.tabelle) == 3
    assert g.optionen == 5


def test_node_kayles_suche_f_zaehlt_knoten_treffer_und_kinder():
    adj, nb = G.nk_graph([[1], [2], []])
    s = S.suche_f(0b111, G.nk_kinder_fn(nb))
    # Knotenreihenfolge: erstes Kind {2} (Knoten 2) hat das Kind {} (Knoten 3, P), ist also N; zweites Kind der Wurzel ist {} (Knoten 1 wählen): Treffer, P = Gewinnzug
    assert s.gewinnt is True
    assert (s.knoten, s.treffer) == (3, 1)


def test_zufallsgraph_ist_deterministisch_und_seine_kanten_nur_nach_oben():
    a = G.zufallsgraph(10, 0.3, SplitMix64(5))
    b = G.zufallsgraph(10, 0.3, SplitMix64(5))
    assert a == b
    assert all(v > u for u, lst in enumerate(a) for v in lst)
    assert G.zufallsgraph(6, 0.0, SplitMix64(1)) == [[] for _ in range(6)]
    assert sum(len(x) for x in G.zufallsgraph(6, 1.0, SplitMix64(1))) == 15


def test_node_kayles_lauf_ist_in_sich_konsistent():
    r = M.nk_lauf(12, 0.3, 4242)
    assert r["erster_gewinnt"] == (r["wert"] != 0)
    assert r["zustaende"] >= 1 and r["komponentenzustaende"] >= 0
    assert r["such"][0] <= r["zustaende"]    # Suche F öffnet höchstens jede Restmenge einmal


# ---------------------------------------------------------------------------------------------------------------- Geography
def test_geography_handbeispiele():
    # Weg 0 -> 1 -> 2: P (der Beginner verliert); dazu ein Pfeil 0 -> 2: der Beginner zieht sofort auf 2 und gewinnt: N
    weg = [0b010, 0b100, 0]
    assert G.geo_wahr(weg, 0, 1, {}) is False
    mit_abkuerzung = [0b110, 0b100, 0]
    assert G.geo_wahr(mit_abkuerzung, 0, 1, {}) is True
    # isolierter Startknoten: der Beginner kann nicht ziehen und verliert
    assert G.geo_wahr([0, 0], 0, 1, {}) is False


def test_geography_vollstaendiger_digraph_zustaende():
    # K_4 (Startknoten 0): Zustände = (Marke, besuchte Menge): 1 + (n - 1) 2^(n - 2) = 1 + 3 * 4 = 13
    memo = {}
    G.geo_wahr(G.vollstaendiger_digraph(4), 0, 1, memo)
    assert len(memo) == 13
    for n in range(2, 8):
        memo = {}
        G.geo_wahr(G.vollstaendiger_digraph(n), 0, 1, memo)
        assert len(memo) == 1 + (n - 1) * 2 ** (n - 2), n


def test_geography_grenze_der_zustaende():
    with pytest.raises(G.ZuVieleZustaende):
        G.geo_wahr(G.vollstaendiger_digraph(8), 0, 1, {}, max_zustaende=50)
    memo = {}
    G.geo_wahr(G.vollstaendiger_digraph(4), 0, 1, memo, max_zustaende=13)   # genau 13 Zustände dürfen es sein
    assert len(memo) == 13


def test_geo_lauf_meldet_ueber_wenn_die_zustaende_die_grenze_ueberschreiten():
    r = M.geo_lauf(20, 6.0, 20261213 + 100_000 * 20 + 1_000 * 60)
    assert r["zustaende"] == "ueber" or isinstance(r["zustaende"], int)
    assert r["such"] == "ueber" or r["such"][0] <= M.CAP_GRAPH


# ---------------------------------------------------------------------------------------------------------------- Instanzen
def test_kayles_instanzen_summe_anzahl_und_klasse(grundy):
    for k, T in [(2, 12), (3, 16), (4, 24), (4, 32)]:
        inst = I.kayles_zelle(k, T, 4, grundy)
        for kl, liste in inst.items():
            assert len(liste) <= 4
            assert len(set(liste)) == len(liste)
            for reihen in liste:
                assert len(reihen) == k and sum(reihen) == T and min(reihen) >= 1 and list(reihen) == sorted(reihen)
                x = 0
                for r in reihen:
                    x ^= grundy[r]
                assert (x == 0) == (kl == "P")


def test_kayles_klasse_stimmt_mit_der_wahrheit_ueberein(grundy, wahrheit):
    for k, T in [(2, 12), (3, 16), (4, 20)]:
        for kl, liste in I.kayles_zelle(k, T, 4, grundy).items():
            for reihen in liste:
                assert wahrheit.gewinnt(K.norm(*[("K", r) for r in reihen])) == (kl == "N"), (reihen, kl)


def test_eine_reihe_hat_keine_p_instanz(grundy):
    inst = I.kayles_zelle(1, 24, 4, grundy)
    assert inst["P"] == [] and inst["N"] == [(24,)]


def test_instanzen_sind_vom_zufalls_seed_abhaengig_und_reproduzierbar(grundy):
    a = I.kayles_zelle(3, 24, 4, grundy)
    assert a == I.kayles_zelle(3, 24, 4, grundy)
    assert a != I.kayles_zelle(3, 24, 4, grundy, basis=I.BASIS_SEED + 1)


def test_nim_instanzen_klasse_und_groesse():
    for k, s in [(2, 3), (4, 15), (6, 23)]:
        inst = I.nim_zelle(k, s, 5)
        for kl, liste in inst.items():
            assert len(liste) <= 5
            for h in liste:
                assert len(h) == k and 1 <= min(h) and max(h) <= s
                x = 0
                for e in h:
                    x ^= e
                assert (x == 0) == (kl == "P")


def test_nim_zaehlformeln():
    z = M.nim_zustaende(4, 15)
    assert (z["geordnet"], z["sortiert"], z["xor_ops"], z["mex_aufrufe"]) == (16 ** 4, 3876, 3, 16)
    assert M.nim_zustaende(6, 23)["geordnet"] == 24 ** 6
    assert M.nim_zustaende(2, 3)["sortiert"] == 10   # C(5, 2)
