"""Randfälle: leere Position, eine Reihe, Budget 1, Geography ohne Pfeile, Node Kayles ohne Kanten, Grenzen der Regler (DEMO-PLAYBOOK §12).

Jede Zeile prüft einen Randfall der eigenen Routinen: ein Zweig `n < 2` darf bei genau zwei Elementen nicht greifen, eine Grenze gilt inklusive, ein
Gleichstand wird so aufgelöst wie dokumentiert."""

import pytest

import gru_constants as C
import gru_core as K
import gru_evaluation as E
import gru_graph as G
import gru_measure as M
import gru_search as S


def test_genau_zwei_reihen_der_kleinste_fall_mit_etwas_zu_vergleichen(grundy):
    lauf = M.kayles_lauf((1, 1), grundy)
    assert lauf["klasse"] == "P" and lauf["xor_ops"] == 1 and lauf["optionspaare"] == 1       # max(reihen) = 1: ein Optionspaar (0, 0)
    lauf = M.kayles_lauf((1, 2), grundy)
    assert lauf["klasse"] == "N" and lauf["optionspaare"] == 3 and lauf["mex_aufrufe"] == 3


def test_eine_einzelne_reihe_hat_null_xor_operationen_und_ist_nie_p(grundy):
    for n in (1, 2, 5, 12):
        lauf = M.kayles_lauf((n,), grundy)
        assert lauf["xor_ops"] == 0 and lauf["klasse"] == "N"


def test_leere_position_ist_p_in_wahrheit_und_suche_und_grundy(wahrheit, grundy):
    assert wahrheit.gewinnt(()) is False
    assert S.suche_f((), S.kinder_kayles_natuerlich).gewinnt is False
    assert K.grundy_xor((), grundy) == 0


def test_reihe_0_ist_wert_0_und_e2_mit_n_0(wahrheit):
    r = E.e2_rechne(0, C.E2_KONTEXTE[1], wahrheit)
    assert (r["g"], r["gleich"], r["kontexte"]) == (0, 324, 324) and r["positionen_reihe"] == 1 and r["positionen_haufen"] == 1
    assert [h for h, c in r["gegenprobe"].items() if c == 324] == [0]


def test_e1_kleinster_und_groesster_regler(wahrheit):
    for spiel in C.E1_SPIELE:
        for n in (C.E1_N_MIN, C.E1_N_MAX):
            r = E.e1_rechne(spiel, n, wahrheit)
            assert r["p_haufen"] == [r["mex"]] and E.verdict_e1(r)[0] in ("success", "info")
    r = E.e1_rechne("Kayles", 1, wahrheit)
    assert [(z["pins"], z["rest"]) for z in r["optionen"]] == [(1, (0, 0))] and r["mex"] == 1     # Reihe 1: nur ein Zug, auf die leere Position


def test_budget_1_laesst_jede_suche_ausser_der_leeren_position_abbrechen(grundy):
    lauf = M.kayles_lauf((2, 2), grundy, cap_f=1)
    assert lauf["nat"] == "ueber" and lauf["mitte"] == "ueber"
    z = E.e3_zusammenfassung([lauf], 1)
    assert z["nat"]["im_budget"] == 0 and z["nat"]["median"] is None
    art, text = E.verdict_e3(2, 4, "P", z)
    assert art == "warning" and "alle 1 Läufe über dem Budget" in text


def test_budget_1_im_verdikt_der_falle_nennt_den_ersten_punkt():
    art, text = E.verdict_e4(E.e4_zeilen(), 1, E.e4_zustandsquotienten())
    assert art == "warning"
    assert "natürlich schon beim ersten gemessenen Punkt (n = 4) nicht mehr" in text and "None" not in text


def test_e4_grenze_ohne_jede_messung():
    zeilen = [{"n": 4, "nat": None}]
    assert E.e4_grenze(zeilen, "nat", 10) == (None, None)
    assert E.verdict_e4([{"n": 4, "nat": None, "mitte": None, "maske": None, "baum": None}], 10, {"nat": (0.5, 0.6, 1), "mitte": (0.5, 0.6, 1)})[1].count("nicht gemessen") >= 2


def test_geography_ohne_pfeile_ist_p_und_hat_einen_zustand():
    out = [0] * 5
    memo = {}
    assert G.geo_wahr(out, 0, 1, memo) is False and len(memo) == 1
    s = S.suche_f((0, 1), G.geo_kinder_fn(out))
    assert (s.gewinnt, s.knoten, s.treffer, s.kinder) == (False, 1, 0, 0)


def test_geography_mit_nur_einem_knoten_und_zwei_knoten():
    assert G.geo_wahr([0], 0, 1, {}) is False
    assert G.geo_wahr([0b10, 0], 0, 1, {}) is True      # ein Pfeil 0 -> 1: der Beginner zieht, der Gegner steht auf 1 ohne Zug


def test_geo_reihe_beim_kleinsten_und_groessten_regler():
    for n in (C.GEO_N_MIN, C.GEO_N_MAX):
        zeilen = E.geo_reihe(C.GEO_C_WERTE[0], n, C.DEFAULT_SEED)
        assert zeilen[-1]["n"] == n and all(z["graphen"] == 5 for z in zeilen)
        E.verdict_geo(C.GEO_C_WERTE[0], zeilen)


def test_node_kayles_ohne_kanten_und_dichtester_graph():
    adj, nb = G.nk_graph([[] for _ in range(6)])
    z = G.NkGrundy(adj, nb)
    assert z.wert(63) == 0 and len(z.tabelle) == 6       # sechs Einzelknoten: sechs Komponenten (je Wert 1, je ein Tabelleneintrag), XOR 0
    voll = G.nk_graph([[b for b in range(a + 1, 6)] for a in range(6)])
    assert G.NkGrundy(*voll).wert(63) == 1               # vollständiger Graph: jeder Zug entfernt alles, mex {0} = 1


def test_node_kayles_zusammenfassung_bei_einem_graphen_ohne_komponentenzustaende():
    g = {"zustaende": 5, "such": [3, 1, 4], "komponentenzustaende": 0, "optionen": 0}
    z = E.nk_zusammenfassung([g])
    assert z["quot_zust_komp"] is None and z["graphen"] == 1


def test_nim_ohne_stellung_der_klasse_wird_gemeldet():
    # Zelle mit k = 2 Haufen, s = 3: P-Stellungen existieren (gleiche Haufen), und beide Klassen sind gefüllt
    for kl in ("P", "N"):
        assert E.e3_nim_zelle(2, 3, kl)


def test_fasse_mit_leeren_und_unvollstaendigen_laeufen():
    assert M.fasse([], 10) == {"laeufe": 0, "im_budget": 0, "median": None, "min": None, "max": None}
    assert M.fasse([None, "ueber"], 10)["laeufe"] == 1 and M.fasse([None, "ueber"], 10)["im_budget"] == 0
    assert M.fasse([[10, 0, 0], [11, 0, 0]], 10) == {"laeufe": 2, "im_budget": 1, "median": 10, "min": 10, "max": 10}
    assert M.median_ganz([1, 2]) == 1 and M.median_ganz([1, 2, 4]) == 2         # gerade Anzahl: Mittel, abgerundet


@pytest.mark.parametrize("seed", [0, 1, C.SEED_MAX])
def test_extreme_zufalls_seeds_der_graphen_und_instanzen(seed, grundy):
    assert E.nk_zusammenfassung(E.nk_graphen_live(C.NK_N_MIN, C.NK_P_WERTE[0], seed))["graphen"] == 5
    assert E.e3_zelle(2, 12, "N", seed, 300_000, grundy)["runs"]
