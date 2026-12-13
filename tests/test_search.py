"""Faire Suche (Suche F): Zählung von Hand an Mini-Instanzen, Ordnungen, Abbruch, Budget, Alpha-Beta, Verzweigungstest (jede Variante weicht irgendwo ab)."""

import pytest

import gru_core as K
import gru_search as S


def _zaehle(s):
    return (s.gewinnt, s.knoten, s.treffer, s.kinder)


def test_zwei_reihen_der_laenge_2_natuerlich_von_hand():
    # (2,2) natürlich: Knoten (2,2), (1,2), (2), (1), (), (1,1) = 6; Treffer: () unter (2), (1) unter (1,1), (2) unter der Wurzel = 3
    s = S.suche_f((2, 2), S.kinder_kayles_natuerlich)
    assert (s.gewinnt, s.knoten, s.treffer) == (False, 6, 3)
    assert s.kinder == 8   # (2,2): 2 Kinder (1,2), (2); (1,2): 2 Kinder (2), (1,1) -- bricht beim zweiten ab; (2): 2; (1): 1; (1,1): 1; () : 0


def test_nim_zwei_einser_von_hand():
    # Nim (1,1) ist P. Sortiert: Knoten (1,1), (0,1), (0,0) = 3. Geordnet kommt (1,0) als eigener Knoten dazu = 4 (das Kind (0,0) ist dort ein Treffer).
    geordnet = S.suche_f((1, 1), S.kinder_nim_geordnet)
    sortiert = S.suche_f((1, 1), S.kinder_nim_sortiert)
    assert geordnet.gewinnt is False and sortiert.gewinnt is False
    assert (sortiert.knoten, sortiert.treffer) == (3, 0)
    assert (geordnet.knoten, geordnet.treffer) == (4, 1)


def test_suche_bricht_beim_ersten_gewinnzug_ab():
    # (1,2) ist N mit Gewinnzug (1,1); natürlich kommt zuerst (2): erst (2) ansehen, dann (1,1)
    s = S.suche_f((1, 2), S.kinder_kayles_natuerlich)
    assert s.gewinnt is True
    # Reihenfolge der Kinder von (1,2): (2), (1,1), (1). Gewinnzug ist (1,1), das dritte Kind wird nie erzeugt.
    assert list(S.kinder_kayles_natuerlich((1, 2))) == [(2,), (1, 1), (1,)]
    # Knoten (1,2), (2), (1), (), (1,1) = 5; Kinder: Wurzel 2, (2): 2, (1): 1, (1,1): 1 = 6; Treffer: () unter (2), (1) unter (1,1) = 2
    assert (s.knoten, s.kinder, s.treffer) == (5, 6, 2)


def test_ohne_tabelle_zaehlt_der_baum_mehr_knoten_und_keine_treffer():
    mit = S.suche_f((4, 4), S.kinder_kayles_natuerlich)
    ohne = S.suche_f((4, 4), S.kinder_kayles_natuerlich, mit_tabelle=False)
    assert mit.gewinnt == ohne.gewinnt
    assert ohne.treffer == 0 and mit.treffer > 0
    assert ohne.knoten > mit.knoten


def test_budget_bricht_ab_und_meldet_knoten_ueber_dem_budget():
    s = S.suche_f((12,), S.kinder_kayles_natuerlich, mit_tabelle=False, budget_knoten=1000)
    assert s.abgebrochen and s.gewinnt is None and s.knoten == 1001


def test_budget_genau_an_der_grenze_laeuft_durch():
    voll = S.suche_f((8,), S.kinder_kayles_natuerlich)
    genau = S.suche_f((8,), S.kinder_kayles_natuerlich, budget_knoten=voll.knoten)
    knapp = S.suche_f((8,), S.kinder_kayles_natuerlich, budget_knoten=voll.knoten - 1)
    assert not genau.abgebrochen and _zaehle(genau) == _zaehle(voll)
    assert knapp.abgebrochen and knapp.knoten == voll.knoten


def test_budget_1_laesst_nur_die_wurzel_zu():
    s = S.suche_f((2,), S.kinder_kayles_natuerlich, budget_knoten=1)
    assert s.abgebrochen   # (2) braucht mindestens (2), (1), () = 3 Knoten
    leer = S.suche_f((), S.kinder_kayles_natuerlich, budget_knoten=1)
    assert not leer.abgebrochen and leer.gewinnt is False and leer.knoten == 1


def test_leere_position_ist_p_mit_einem_knoten():
    for kinder in (S.kinder_kayles_natuerlich, S.kinder_kayles_mitte):
        s = S.suche_f((), kinder)
        assert _zaehle(s) == (False, 1, 0, 0)


def test_kinder_natuerlich_und_mitte_sind_dieselbe_menge_in_anderer_reihenfolge():
    for state in [(5,), (2, 5), (3, 3, 4), (1, 2, 9), (7, 7)]:
        nat, mitte = list(S.kinder_kayles_natuerlich(state)), list(S.kinder_kayles_mitte(state))
        assert sorted(nat) == sorted(mitte), state
        assert len(nat) == len(set(nat))
    assert list(S.kinder_kayles_natuerlich((5,))) != list(S.kinder_kayles_mitte((5,)))


def test_kinder_sind_genau_die_optionen_der_wahrheit():
    for state in [(5,), (2, 5), (3, 3, 4), (1, 2, 9)]:
        erwartet = K.optionen(K.norm(*[("K", r) for r in state]))
        gefunden = {tuple(sorted(a[1] for a in c)) for c in erwartet}
        assert set(S.kinder_kayles_natuerlich(state)) == gefunden


def test_ordnungen_geben_denselben_ausgang_aber_verschiedene_zaehlungen():
    # Verzweigungstest: jede Variante muss irgendwo abweichen, sonst wäre sie eine tote Option
    abweichend_knoten = 0
    for state in [(5,), (9,), (3, 7), (6, 9), (2, 5, 9), (12,), (4, 4, 8)]:
        a = S.suche_f(state, S.kinder_kayles_natuerlich)
        b = S.suche_f(state, S.kinder_kayles_mitte)
        assert a.gewinnt == b.gewinnt, state
        abweichend_knoten += a.knoten != b.knoten
    assert abweichend_knoten >= 3


def test_tabelle_auf_der_bitmaske_und_auf_der_multimenge_weichen_ab():
    # die Multimengen-Tabelle fasst gleiche Reihen in anderer Lage zusammen, die Bitmasken-Tabelle nicht: sie braucht mehr Knoten
    multi = S.suche_f((6, 6), S.kinder_kayles_natuerlich)
    maske = S.suche_f(S.brett((6, 6)), S.kinder_kayles_maske)
    assert multi.gewinnt == maske.gewinnt is False
    assert maske.knoten > multi.knoten


def test_brett_legt_reihen_mit_je_einem_leeren_feld_dazwischen():
    assert S.brett((3,)) == 0b111
    assert S.brett((2, 2)) == 0b11011
    assert S.brett(()) == 0


def test_kinder_maske_entfernt_einen_pin_oder_zwei_benachbarte():
    kinder = list(S.kinder_kayles_maske(0b111))
    assert sorted(kinder) == sorted([0b110, 0b101, 0b011, 0b100, 0b001])
    # zwei Reihen mit Lücke (Pins an den Stellen 0, 1, 3, 4): vier einzelne Pins und die Paare (0,1) und (3,4), nie ein Paar über die Lücke
    assert sorted(S.kinder_kayles_maske(0b11011)) == sorted(0b11011 ^ x for x in (1, 2, 8, 16, 3, 24))


def test_alphabeta_zaehlt_wie_suche_f_auf_zwei_werten():
    for state in [(5,), (9,), (3, 7), (2, 5, 9), (4, 4), (12,), (1, 2, 3)]:
        a = S.suche_f(state, S.kinder_kayles_natuerlich)
        b = S.suche_alphabeta(state, S.kinder_kayles_natuerlich)
        assert _zaehle(a) == _zaehle(b), state


@pytest.mark.parametrize("haufen", [(1, 1), (2, 3), (3, 5, 6), (4, 4, 4)])
def test_nim_geordnet_und_sortiert_geben_denselben_ausgang(haufen):
    x = 0
    for h in haufen:
        x ^= h
    g = S.suche_f(haufen, S.kinder_nim_geordnet)
    s = S.suche_f(tuple(sorted(haufen)), S.kinder_nim_sortiert)
    assert g.gewinnt == s.gewinnt == (x != 0)
    assert s.knoten <= g.knoten


def test_nim_sortiert_zieht_gleiche_haufen_nur_einmal():
    assert list(S.kinder_nim_sortiert((2, 2))) == [(0, 2), (1, 2)]
    assert list(S.kinder_nim_geordnet((2, 2))) == [(0, 2), (1, 2), (2, 0), (2, 1)]
