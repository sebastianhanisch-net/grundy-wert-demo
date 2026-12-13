"""Kern: Mini-Instanzen von Hand gerechnet (DEMO-PLAYBOOK §1b), Optionen, mex, Grundy-Tabellen, Eigenschaften.

Jede Handzahl steht im Kommentar mit ihrer Herleitung; die Wahrheit ist immer die Rückwärtsinduktion (Wahrheit.gewinnt), nie das mex."""

import pytest

import gru_core as K

# Kayles-Werte der Reihen 0..30 (aus der Literatur bekannt und von Hand mit dem mex nachgerechnet, siehe unten)
KAYLES_0_30 = [0, 1, 2, 3, 1, 4, 3, 2, 1, 4, 2, 6, 4, 1, 2, 7, 1, 4, 3, 2, 1, 4, 6, 7, 4, 1, 2, 8, 5, 4, 7]


def test_atom_zuege_von_hand():
    # Reihe 3: 1 Pin weg -> (0,2) oder (1,1); 2 Pins weg -> (0,1). Als Atome-Mengen: (K2), (K1,K1), (K1)
    assert K.atom_zuege(("K", 3)) == [(("K", 1),), (("K", 1), ("K", 1)), (("K", 2),)]
    # Reihe 1: nur ein Pin entfernen -> leer; Reihe 0: kein Zug
    assert K.atom_zuege(("K", 1)) == [()]
    assert K.atom_zuege(("K", 0)) == []
    # Nim-Haufen 3: auf 0, 1, 2
    assert K.atom_zuege(("N", 3)) == [(), (("N", 1),), (("N", 2),)]


def test_atom_mit_unbekanntem_typ_wird_abgelehnt():
    with pytest.raises(ValueError):
        K.atom_zuege(("X", 2))


def test_optionen_ziehen_gleiche_atome_nur_einmal():
    # (K2, K2): ein Zug auf einer der beiden gleichen Reihen -> (K1,K2) oder (K2): zwei Optionen, nicht vier
    assert K.optionen(K.norm(("K", 2), ("K", 2))) == {K.norm(("K", 1), ("K", 2)), K.norm(("K", 2))}


def test_mex_von_hand():
    assert K.mex(set()) == 0
    assert K.mex({0}) == 1
    assert K.mex({1, 2}) == 0
    assert K.mex({0, 1, 3}) == 2


def test_kayles_werte_0_bis_30():
    assert K.grundy_tabelle("K", 30) == KAYLES_0_30


def test_kayles_wert_von_hand_fuer_reihe_4_und_5():
    g = K.grundy_tabelle("K", 5)
    # Reihe 4: 1 Pin -> (0,3)=3, (1,2)=1^2=3; 2 Pins -> (0,2)=2, (1,1)=0. Werte {3, 3, 2, 0} -> mex = 1
    assert g[4] == 1
    # Reihe 5: 1 Pin -> (0,4)=1, (1,3)=1^3=2, (2,2)=0; 2 Pins -> (0,3)=3, (1,2)=3. Werte {1, 2, 0, 3} -> mex = 4
    assert g[5] == 4


def test_nim_haufen_hat_den_wert_seiner_groesse():
    assert K.grundy_tabelle("N", 12) == list(range(13))


def test_grundy_xor_zaehlt_k_minus_1_operationen_und_ist_das_xor():
    g = K.grundy_tabelle("K", 10)
    assert K.grundy_xor((1, 4), g) == 0  # g(1)=1, g(4)=1 -> XOR 0: P
    assert K.grundy_xor((5,), g) == 4
    assert K.grundy_xor((), g) == 0


def test_wahrheit_leere_position_ist_p_und_ein_pin_ist_n(wahrheit):
    assert wahrheit.gewinnt(()) is False
    assert wahrheit.gewinnt(K.norm(("K", 1))) is True


def test_wahrheit_handstellungen(wahrheit):
    # (1, 4) ist P: g(1) ^ g(4) = 1 ^ 1 = 0, und die Rückwärtsinduktion sagt dasselbe, ohne XOR
    assert wahrheit.gewinnt(K.norm(("K", 1), ("K", 4))) is False
    # (2, 2) ist P (Spiegelstrategie), (1, 2) ist N (auf (1,1) ziehen)
    assert wahrheit.gewinnt(K.norm(("K", 2), ("K", 2))) is False
    assert wahrheit.gewinnt(K.norm(("K", 1), ("K", 2))) is True
    # Nim (1,1) ist P, Nim (1,2) ist N
    assert wahrheit.gewinnt(K.norm(("N", 1), ("N", 1))) is False
    assert wahrheit.gewinnt(K.norm(("N", 1), ("N", 2))) is True


def test_grundy_wert_ist_der_haufen_der_die_summe_zu_p_macht(wahrheit):
    # Definition: g(A) ist das h, für das A + *h eine P-Position ist (genau ein solches h)
    for n in range(0, 13):
        pos = K.norm(("K", n))
        assert K.haufen_die_p_machen(wahrheit, pos, 8) == [KAYLES_0_30[n]], n


def test_haufen_die_p_machen_von_hand(wahrheit):
    # Reihe 5 hat den Wert 4: unter den Haufen 0..8 macht nur h = 4 die Summe zu P
    assert K.haufen_die_p_machen(wahrheit, K.norm(("K", 5)), 8) == [4]
    # Nim-Haufen 3: nur h = 3
    assert K.haufen_die_p_machen(wahrheit, K.norm(("N", 3)), 5) == [3]
    # leere Position: nur h = 0
    assert K.haufen_die_p_machen(wahrheit, (), 4) == [0]


def test_kayles_optionspaare_sind_n_mal_n_plus_1_halbe():
    # je Länge m und Pinzahl j gibt es (m - j) // 2 + 1 ungeordnete Paare; die Summe ist n(n+1)/2 (1830 bei n = 60)
    for n in range(0, 61):
        assert K.kayles_optionspaare(n) == n * (n + 1) // 2
    assert K.kayles_optionspaare(60) == 1830


def test_partitionen_erste_werte():
    assert K.partitionen(10) == [1, 1, 2, 3, 5, 7, 11, 15, 22, 30, 42]


def test_erreichbare_positionen_einer_kayles_reihe_sind_p_von_n_plus_1():
    # von einer Reihe aus n Pins sind alle Multimengen mit Summe <= n - 1 erreichbar, die zu einer Partition von n + 1 gehören: p(n + 1)
    p = K.partitionen(30)
    for n in range(1, 13):
        assert K.erreichbar(K.norm(("K", n))) == p[n + 1], n


def test_summe_aus_zwei_gleichen_atomen_ist_p_fuer_viele_atome(wahrheit):
    # Spiegelstrategie: A + A ist P für jedes Atom A
    for atom in [("K", 3), ("K", 7), ("N", 5), ("K", 9)]:
        assert wahrheit.gewinnt(K.norm(atom, atom)) is False


def test_grundy_wert_ist_hoechstens_die_zahl_der_optionen():
    # g(G) <= Zahl der Optionen (mex einer Menge mit q Werten ist höchstens q)
    g = K.grundy_tabelle("K", 40)
    for n in range(1, 41):
        anzahl = len({g[a] ^ g[n - j - a] for j in (1, 2) if n >= j for a in range((n - j) // 2 + 1)})
        assert g[n] <= anzahl


def test_einzelne_kayles_reihe_ist_nie_p_bis_60():
    g = K.grundy_tabelle("K", 60)
    assert all(g[n] != 0 for n in range(1, 61))


def test_gewinnzuege_fuehren_auf_xor_null(wahrheit):
    # Aus einer N-Position führt ein Zug auf eine Position mit Grundy-XOR 0, und die Wahrheit sagt P
    g = K.grundy_tabelle("K", 20)
    for reihen in [(2, 5, 9), (3, 7), (6, 6, 4), (1, 2, 3, 4), (8, 11)]:
        pos = K.norm(*[("K", r) for r in reihen])
        x = K.grundy_xor(reihen, g)
        assert (x != 0) == wahrheit.gewinnt(pos), reihen
        if x != 0:
            gewinner = [c for c in K.optionen(pos) if not wahrheit.gewinnt(c)]
            assert gewinner
            for c in gewinner:
                assert K.grundy_xor([a[1] for a in c], g) == 0
