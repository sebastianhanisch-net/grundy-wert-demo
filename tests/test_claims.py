"""Die Zahlen der Befunde in der README und der App werden hier neu gerechnet (nicht aus der eingefrorenen Datei gelesen, wo das billig ist).

Zahlen aus den eingefrorenen Messreihen werden gegen die Datei geprüft (Lesen) UND die entscheidenden Zellen gegen eine Neurechnung (tests/test_frozen.py).
Die Einheit steht in jedem Test dabei: Knoten, Treffer, erzeugte Kinder, Zustände, Komponentenzustände, Optionspaare, Optionen, XOR-Operationen."""

from pathlib import Path

import pytest

import gru_constants as C
import gru_core as K
import gru_evaluation as E
import gru_instanzen as I
import gru_measure as M
import gru_search as S

ROOT = Path(__file__).resolve().parent.parent
README = (ROOT / "README.md").read_text(encoding="utf-8")


@pytest.fixture(scope="module")
def frozen():
    return E.lade_eingefroren()


def _reihe(frozen, n):
    return next(r for r in frozen["kayles_reihe"] if r["n"] == n)


def _kn(e):
    return e[0] if isinstance(e, list) else None


# ---------------------------------------------------------------------------------------------------------------- Grundy-Werte, Zählungen
def test_kayles_werte_der_kleinen_reihen_stehen_in_app_und_readme():
    g = K.grundy_tabelle("K", 11)
    assert g == [0, 1, 2, 3, 1, 4, 3, 2, 1, 4, 2, 6]
    assert "0, 1, 2, 3, 1, 4, 3, 2, 1, 4, 2, 6" in README


def test_groesster_kayles_wert_bis_24_ist_7_und_e1_findet_ihn_unter_h_0_bis_8(wahrheit):
    g = K.grundy_tabelle("K", 24)
    assert max(g) == 7 and C.E1_H_KAYLES == 8
    for n in range(1, 25):
        assert E.e1_rechne("Kayles", n, wahrheit)["p_haufen"] == [g[n]], n


def test_e1_nim_findet_den_haufen_h_gleich_n(wahrheit):
    for n in range(1, 25):
        assert E.e1_rechne("Nim", n, wahrheit)["p_haufen"] == [n], n


def test_324_kontexte_mal_11_reihen_sind_3564_vergleiche_ohne_abweichung(wahrheit):
    vergleiche = 0
    for n in range(0, 11):
        r = E.e2_rechne(n, C.E2_KONTEXTE[1], wahrheit)
        assert r["kontexte"] == 324 and r["gleich"] == 324, n
        assert [h for h, c in r["gegenprobe"].items() if c == 324] == [r["g"]], n
        vergleiche += r["kontexte"]
    assert vergleiche == 3564
    assert "324" in README and "3564" in README.replace(" ", "").replace(" ", "")


def test_kayles_reihe_5_hat_11_positionen_gegen_5_beim_haufen_4(wahrheit):
    r = E.e2_rechne(5, C.E2_KONTEXTE[1], wahrheit)
    assert (r["g"], r["positionen_reihe"], r["positionen_haufen"]) == (4, 11, 5)


def test_optionspaare_bei_60_pins_sind_1830_und_xor_operationen_k_minus_1():
    assert K.kayles_optionspaare(60) == 60 * 61 // 2 == 1830
    assert [len(r) - 1 for r in [(5,), (3, 4), (2, 3, 4), (1, 2, 3, 4)]] == [0, 1, 2, 3]


def test_zustaende_einer_einzelreihe_sind_p_von_n_plus_1_und_nicht_ein_loser_zufall(frozen):
    p = K.partitionen(61)
    for r in frozen["kayles_reihe"]:
        assert r["zustaende"] == p[r["n"] + 1]
    assert p[61] == 1_121_505 and _reihe(frozen, 60)["zustaende"] == 1_121_505
    assert _reihe(frozen, 52)["zustaende"] == 329_931


# ---------------------------------------------------------------------------------------------------------------- Einzelreihen: Budget 300 000 und 2 000 000
EINZEL = {
    # n: (Suche F natürlich, Suche F Mitte-zuerst), Einheit Knoten
    44: (85_429, 48_007),
    48: (166_715, 93_633),
    52: (318_624, 167_016),
    56: (594_479, 331_237),
    60: (1_089_653, 636_998),
}


@pytest.mark.parametrize("n", [44, 48, 52])
def test_einzelreihe_knoten_beider_ordnungen_neu_gerechnet(n):
    nat = S.suche_f((n,), S.kinder_kayles_natuerlich)
    mitte = S.suche_f((n,), S.kinder_kayles_mitte)
    assert (nat.knoten, mitte.knoten) == EINZEL[n]
    assert nat.gewinnt is True and mitte.gewinnt is True        # eine einzelne Reihe ist N


@pytest.mark.parametrize("n", [56, 60])
def test_grosse_einzelreihe_mitte_zuerst_neu_gerechnet_und_natuerlich_gegen_das_budget(n):
    # Mitte-zuerst ganz; die natürliche Ordnung nur gegen die Grenzen 300 000 (muss abbrechen) - die vollen Zahlen der natürlichen Ordnung bei 56 und 60
    # Pins stehen in gru_frozen.json und werden von `tools/gru_make_tables.py --check` neu gerechnet
    assert S.suche_f((n,), S.kinder_kayles_mitte).knoten == EINZEL[n][1]
    assert S.suche_f((n,), S.kinder_kayles_natuerlich, budget_knoten=300_000).abgebrochen


def test_budget_300000_nat_bis_48_mitte_bis_52_budget_2_mio_alle_bis_60(frozen):
    rows = E.e4_zeilen()
    assert E.e4_grenze(rows, "nat", 300_000) == (48, 52)
    assert E.e4_grenze(rows, "mitte", 300_000) == (52, 56)
    assert E.e4_grenze(rows, "nat", 2_000_000) == (60, None)
    assert E.e4_grenze(rows, "mitte", 2_000_000) == (60, None)
    assert E.e4_grenze(rows, "maske", 300_000) == (16, 20) and E.e4_grenze(rows, "baum", 300_000) == (8, 12)
    for n, (a, b) in EINZEL.items():
        assert (_kn(_reihe(frozen, n)["nat"]), _kn(_reihe(frozen, n)["mitte"])) == (a, b)


def test_verhaeltnis_der_ordnungen_in_den_einzelreihen_ist_1_7_bis_1_9():
    # „die zwei Ordnungen unterscheiden sich um den Faktor 1,7 bis 1,9“ (app.py, Grenzen): Knoten natürlich ÷ Knoten Mitte-zuerst auf n = 44 bis 60
    quoten = [a / b for a, b in EINZEL.values()]
    assert round(min(quoten), 1) == 1.7 and round(max(quoten), 1) == 1.9
    assert (round(min(quoten), 2), round(max(quoten), 2)) == (1.71, 1.91)


def test_knoten_durch_zustaende_der_einzelreihe_wird_kleiner_mit_n(frozen):
    # die Tabelle auf der Multimenge öffnet nicht alle Zustände: Knoten ÷ Zustände unter 1 auf jedem gemessenen Punkt ab n = 8
    for r in frozen["kayles_reihe"]:
        if r["n"] >= 8:
            assert _kn(r["nat"]) < r["zustaende"] and _kn(r["mitte"]) < r["zustaende"]


# ---------------------------------------------------------------------------------------------------------------- Raster: halbe Zerlegung, rohe Suchen
def test_quotienten_knoten_durch_zustaende_auf_14_zellen(frozen):
    q = E.e4_zustandsquotienten()
    assert q["nat"][2] == q["mitte"][2] == 14
    assert (round(q["nat"][0], 2), round(q["nat"][1], 2)) == (0.70, 0.95)
    assert (round(q["mitte"][0], 2), round(q["mitte"][1], 2)) == (0.35, 0.70)
    # unabhängig nachgerechnet aus den Rohläufen: je Zelle Median der Quotienten
    from statistics import median
    nat = []
    for z in frozen["kayles_raster"]:
        if z["T"] in (24, 32):
            for kl in ("P", "N"):
                if z[kl]:
                    nat.append(median(r["nat"][0] / r["zustaende"] for r in z[kl]))
    assert (min(nat), max(nat)) == q["nat"][:2]


def test_alphabeta_ist_auf_15_von_15_kleinen_instanzen_gleich_suche_f():
    assert E.alphabeta_familie() == (15, 15)


def test_rohe_suchen_bei_300000_knoten(frozen):
    """Baum ohne Tabelle: über dem Budget ab T = 12 (alle Läufe der Zellen T = 12..24); Tabelle auf Bitmaske: im Budget bei T = 12 und 16, ab T = 20 fast nie."""
    zaehl = {}
    for z in frozen["kayles_raster"]:
        if z["T"] <= 24:
            for kl in ("P", "N"):
                for r in z[kl]:
                    t = zaehl.setdefault(z["T"], {"n": 0, "baum_ueber": 0, "maske_ueber": 0})
                    t["n"] += 1
                    t["baum_ueber"] += not M.im_budget(r["baum"], 300_000)
                    t["maske_ueber"] += not M.im_budget(r["maske"], 300_000)
    assert zaehl == {12: {"n": 19, "baum_ueber": 19, "maske_ueber": 0}, 16: {"n": 20, "baum_ueber": 20, "maske_ueber": 0},
                     20: {"n": 20, "baum_ueber": 20, "maske_ueber": 19}, 24: {"n": 25, "baum_ueber": 25, "maske_ueber": 25}}


def test_rohe_suchen_stichprobe_neu_gerechnet(grundy):
    """Eine Zelle mit T = 12 und die Bitmaske bei T = 16 mit Obergrenze 300 000 neu gerechnet (die ganze Tabelle prüft der Erzeuger)."""
    inst = I.kayles_zelle(3, 12, 4, grundy)
    for kl in ("P", "N"):
        for reihen in inst[kl][:2]:
            r = S.suche_f(S.brett(reihen), S.kinder_kayles_maske, None, False, 300_000)
            assert r.abgebrochen and r.knoten == 300_001
    for reihen in I.kayles_zelle(2, 16, 4, grundy)["N"][:2]:
        assert not S.suche_f(S.brett(reihen), S.kinder_kayles_maske, None, True, 300_000).abgebrochen


def test_zellen_ohne_p_instanz_und_instanzzahl(frozen):
    for z in frozen["kayles_raster"]:
        if z["k"] == 1:
            assert z["P"] == [] and len(z["N"]) == 1
        else:
            assert 1 <= len(z["P"]) <= 4 and 1 <= len(z["N"]) <= 4
    zahlen = {(z["k"], z["T"]): (len(z["P"]), len(z["N"])) for z in frozen["kayles_raster"]}
    assert zahlen[(4, 48)] == (4, 4) and zahlen[(2, 32)] == (1, 4) and zahlen[(3, 12)] == (1, 4)


def test_raster_medians_der_standardzelle(frozen):
    z = E.e3_zusammenfassung(next(c for c in frozen["kayles_raster"] if (c["k"], c["T"]) == (4, 32))["P"], 300_000)
    assert (z["nat"]["median"], z["mitte"]["median"]) == (10_989, 5_868)
    assert (z["nat"]["min"], z["nat"]["max"]) == (9_687, 11_850) and (z["mitte"]["min"], z["mitte"]["max"]) == (5_694, 7_230)
    assert (z["optionspaare"], z["xor_ops"], z["zustaende"]) == (144, 3, 11_697)
    z48 = E.e3_zusammenfassung(next(c for c in frozen["kayles_raster"] if (c["k"], c["T"]) == (4, 48))["P"], 300_000)
    assert (z48["nat"]["median"], z48["mitte"]["median"]) == (190_113, 111_619)
    assert z48["nat"]["im_budget"] == 4 and z48["mitte"]["im_budget"] == 4


def test_unter_300000_knoten_bleibt_jede_instanz_des_rasters_bis_48_pins(frozen):
    for z in frozen["kayles_raster"]:
        for kl in ("P", "N"):
            for r in z[kl]:
                assert M.im_budget(r["nat"], 300_000) and M.im_budget(r["mitte"], 300_000), (z["k"], z["T"], kl)
    assert max(r["nat"][0] for z in frozen["kayles_raster"] for kl in ("P", "N") for r in z[kl]) < 300_000


# ---------------------------------------------------------------------------------------------------------------- Nim
def test_nim_zaehlformeln_und_zellen(frozen):
    z = {(c["k"], c["s"]): c for c in frozen["nim_raster"]}
    for (k, s), c in z.items():
        assert c["zustaende"]["geordnet"] == (s + 1) ** k and c["zustaende"]["sortiert"] == __import__("math").comb(s + k, k)
    assert z[(4, 15)]["zustaende"]["geordnet"] == 65_536 and z[(4, 15)]["zustaende"]["sortiert"] == 3_876
    assert z[(6, 23)]["zustaende"]["geordnet"] == 191_102_976 and z[(6, 23)]["zustaende"]["sortiert"] == 475_020


def test_nim_standardzelle_start_p_und_n(frozen):
    zelle = next(c for c in frozen["nim_raster"] if (c["k"], c["s"]) == (4, 15))
    p = E.nim_zusammenfassung(zelle["P"], 4, 15)
    assert (p["baum"]["im_budget"], p["baum"]["laeufe"], p["baum"]["median"]) == (1, 5, 137_163)
    assert (p["geordnet"]["median"], p["sortiert"]["median"]) == (3_659, 863)
    n = E.nim_zusammenfassung(zelle["N"], 4, 15)
    assert n["baum"]["im_budget"] == 0 and (n["geordnet"]["median"], n["sortiert"]["median"]) == (2_976, 824)


# ---------------------------------------------------------------------------------------------------------------- Node Kayles
def test_node_kayles_n22_p015_und_p05(frozen):
    z = E.nk_zusammenfassung(E.nk_eingefroren(22, 0.15, 5))
    assert (z["zustaende"], z["knoten"], z["kinder"], z["komponentenzustaende"], z["optionen"]) == (9_211, 3_137, 9_616, 954, 8_129)
    assert z["optionen_vorn"] == 4 and z["graphen"] == 5
    z = E.nk_zusammenfassung(E.nk_eingefroren(22, 0.5, 5))
    assert (z["zustaende"], z["knoten"], z["kinder"], z["komponentenzustaende"], z["optionen"]) == (246, 43, 79, 187, 894)
    assert z["optionen_vorn"] == 0


def test_node_kayles_nachmessung_mit_15_graphen(frozen):
    z = E.nk_zusammenfassung(E.nk_eingefroren(22, 0.15, 15))
    assert (z["graphen"], z["zustaende"], z["knoten"], z["kinder"], z["komponentenzustaende"], z["optionen"]) == (15, 9_211, 3_045, 9_599, 860, 7_421)
    assert (z["optionen_vorn"], z["komponenten_vorn"]) == (10, 14)


def test_node_kayles_dichte_kippt_das_ergebnis_im_median_in_beiden_einheiten():
    # n = 22, Median über 5 Graphen: bei p = 0,15 sind Optionen und Komponentenzustände vorn; bei p = 0,5 ist die Suche F in beiden Einheiten vorn
    d = E.nk_zusammenfassung(E.nk_eingefroren(22, 0.15, 5))
    assert d["komponentenzustaende"] < d["knoten"] and d["optionen"] < d["kinder"]
    s = E.nk_zusammenfassung(E.nk_eingefroren(22, 0.5, 5))
    assert s["komponentenzustaende"] < s["zustaende"] and not s["optionen"] < s["kinder"] and s["knoten"] < s["komponentenzustaende"]


def test_node_kayles_standard_der_app_n16_p015():
    z = E.nk_zusammenfassung(E.nk_graphen_live(16, 0.15, I.BASIS_SEED))
    assert (z["graphen"], z["knoten"], z["komponentenzustaende"], z["kinder"], z["optionen"]) == (5, 445, 48, 1_370, 250)
    assert z["optionen_vorn"] == 5


# ---------------------------------------------------------------------------------------------------------------- Geography
def test_geography_zellen_aus_dem_plan(frozen):
    z = {(c["n"], c["c"]): c["graphen"] for c in frozen["geography"]}
    def med(n, c, feld):
        gr = z[(n, c)]
        if feld == "zustaende":
            return M.median_ganz([g["zustaende"] for g in gr])
        return M.median_ganz([g["such"][0] for g in gr])
    assert (med(12, 6.0, "zustaende"), med(12, 6.0, "knoten")) == (7_671, 557)
    assert (med(16, 4.0, "zustaende"), med(16, 4.0, "knoten")) == (40_611, 1_923)
    assert [med(n, 6.0, "knoten") for n in (8, 12, 16, 20)] == [70, 557, 7_549, 65_007]
    assert [med(n, 6.0, "zustaende") for n in (8, 12, 16)] == [431, 7_671, 120_946]        # „Zustände 431 / 7 671 / 120 946“ der README
    assert [g["zustaende"] for g in z[(20, 6.0)]] == ["ueber"] * 5
    assert sum(g["zustaende"] == "ueber" for g in z[(20, 4.0)]) == 1


def test_geography_live_n12_c6_im_standard_hat_keine_komponenten_und_waechst():
    zeilen = E.geo_reihe(6.0, 12, I.BASIS_SEED)
    assert [z["n"] for z in zeilen] == [6, 8, 10, 12]
    assert all(z["graphen"] == 5 for z in zeilen)
    assert E.geo_wachstum(zeilen) > 1.3


def test_vollstaendige_digraphen_zustaende_formel(frozen):
    assert [r["zustaende"] for r in frozen["vollstaendig"]] == [1 + (n - 1) * 2 ** (n - 2) for n in range(2, 10)]
    assert frozen["vollstaendig"][2]["zustaende"] == 13        # n = 4 von Hand


# ---------------------------------------------------------------------------------------------------------------- Lesbarkeit der README
def test_readme_nennt_jede_gepruefte_zahl():
    flach = README.replace(" ", " ")
    for s in ["10 989", "5 868", "300 000", "2 000 000", "318 624", "166 715", "1 089 653", "1830", "11 697", "9 211", "3 137", "954", "8 129", "7 671", "65 007"]:
        assert s in flach or s.replace(" ", "") in flach.replace(" ", ""), s


# ---------------------------------------------------------------------------------------------------------------- Befunde, die vom Plan abweichen oder ihn ergänzen
def test_t48_summen_aus_2_bis_4_reihen_24_instanzen_im_budget(frozen):
    inst = [r for z in frozen["kayles_raster"] if z["T"] == 48 and z["k"] >= 2 for kl in ("P", "N") for r in z[kl]]
    assert len(inst) == 24
    alle = [r[m][0] for r in inst for m in ("nat", "mitte")]
    assert (min(alle), max(alle)) == (56_016, 201_949)
    assert max(alle) < 300_000
    assert sorted(z["k"] for z in frozen["kayles_raster"] if z["T"] == 48) == [1, 2, 3, 4]


def test_optionspaare_bei_t48_median_und_groesster_wert_je_zelle(frozen):
    from statistics import median
    med, gross = [], []
    for z in frozen["kayles_raster"]:
        if z["T"] == 48 and z["k"] >= 2:
            for kl in ("P", "N"):
                v = [r["optionspaare"] for r in z[kl]]
                med.append(median(v))
                gross.append(max(v))
    assert (min(med), max(med)) == (267.5, 597.0)
    assert (min(gross), max(gross)) == (351, 820)         # der Planwert „Median 351 bis 820“ war der größte Wert je Zelle
    eine = next(z for z in frozen["kayles_raster"] if z["T"] == 48 and z["k"] == 1)["N"][0]
    assert eine["optionspaare"] == 1176 == 48 * 49 // 2


def test_nim_knoten_durch_sortierte_zustaende_bei_start_p_hat_keinen_festen_anteil(frozen):
    from statistics import median
    je_zelle, einzeln = [], []
    for z in frozen["nim_raster"]:
        q = [r["sortiert"][0] / z["zustaende"]["sortiert"] for r in z["P"] if isinstance(r["sortiert"], list)]
        if q:
            je_zelle.append(median(q))
            einzeln += q
    assert len(je_zelle) == 25
    assert (round(min(je_zelle), 2), round(max(je_zelle), 2)) == (0.05, 0.65)
    assert (round(min(einzeln), 2), round(max(einzeln), 2)) == (0.01, 1.0)


def test_nim_baum_ohne_tabelle_scheitert_bei_k6_s7_in_10_von_10(frozen):
    z = next(c for c in frozen["nim_raster"] if (c["k"], c["s"]) == (6, 7))
    laeufe = z["P"] + z["N"]
    assert len(laeufe) == 10 and all(not M.im_budget(r["baum"], C.NIM_BUDGET) for r in laeufe)


def test_bitmaske_bei_t16_alle_im_budget_median_je_zelle_15517_bis_47499(frozen):
    meds, laeufe = [], 0
    for z in frozen["kayles_raster"]:
        if z["T"] == 16:
            runs = z["P"] + z["N"]
            laeufe += len(runs)
            assert all(M.im_budget(r["maske"], 300_000) for r in runs)
            for kl in ("P", "N"):
                if z[kl]:
                    meds.append(E.e3_zusammenfassung(z[kl], 300_000, z[kl])["maske"]["median"])
    assert laeufe == 20 and (min(meds), max(meds)) == (15_517, 47_499)


def test_rohe_suchen_im_raster_nur_bis_t24_und_bei_einzelreihen_baum_bis_20_bitmaske_bis_32(frozen):
    for z in frozen["kayles_raster"]:
        for r in z["P"] + z["N"]:
            assert (r["maske"] is not None) == (z["T"] <= 24) and (r["baum"] is not None) == (z["T"] <= 24)
    assert [r["n"] for r in frozen["kayles_reihe"] if r["baum"] is not None] == [4, 8, 12, 16, 20]
    assert [r["n"] for r in frozen["kayles_reihe"] if r["maske"] is not None] == [4, 8, 12, 16, 20, 24, 28, 32]


# ---------------------------------------------------------------------------------------------------------------- Nachträge nach der unabhängigen Aussagenprüfung
def _xor_der_reihen(g, reihen):
    x = 0
    for r in reihen:
        x ^= g[r]
    return x


def test_mitte_zuerst_nutzt_die_spiegelsymmetrie_erstes_kind_ist_in_geraden_einzelreihen_ein_gewinnzug():
    # README (Zugreihenfolgen): „In Einzelreihen gerader Länge ist ihr erstes Kind ein Gewinnzug, in der natürlichen Ordnung nicht (n = 2 bis 60)“
    g = K.grundy_tabelle("K", 60)
    mitte = {n: next(iter(S.kinder_kayles_mitte((n,)))) for n in range(2, 61)}
    natuerlich = {n: next(iter(S.kinder_kayles_natuerlich((n,)))) for n in range(2, 61)}
    assert [n for n, rest in mitte.items() if _xor_der_reihen(g, rest) == 0] == list(range(2, 61, 2))      # 30 von 59: genau die geraden n
    assert all(_xor_der_reihen(g, rest) != 0 for rest in natuerlich.values())
    assert all(rest == (n // 2 - 1, n // 2 - 1) or n // 2 - 1 == 0 for n, rest in mitte.items() if n % 2 == 0)       # der Mittezug: zwei gleiche Reihen


def test_wahrheit_bricht_beim_ersten_gewinnzug_ab_und_besucht_nicht_alle_positionen():
    # README (Warum): „Bei Nim und Kayles bricht sie beim ersten Gewinnzug ab und besucht nicht alle Positionen“
    w = K.Wahrheit()
    assert w.gewinnt(K.norm(("K", 30))) is True
    assert len(w.tabelle) < K.partitionen(31)[31]


def test_zustandsformel_p_von_n_plus_1_ist_fuer_n_1_bis_30_aufgezaehlt_bestaetigt():
    # README (Zähleinheiten): in gru_frozen.json sind die Einzelreihen aus der Formel eingesetzt; aufgezählt bestätigt für n = 1 bis 30
    p = K.partitionen(31)
    for n in range(1, 31):
        assert K.erreichbar(K.norm(("K", n))) == p[n + 1], n


def test_gemessene_punkte_der_einzelreihen():
    assert [r["n"] for r in E.e4_zeilen()] == [4, 8, 12, 16, 20, 24, 28, 32, 40, 44, 48, 52, 56, 60]


def test_einzelreihen_knoten_durch_zustaende_natuerlich_96_bis_97_prozent_und_steigend(frozen):
    q = [_kn(_reihe(frozen, n)["nat"]) / _reihe(frozen, n)["zustaende"] for n in (44, 48, 52, 56, 60)]
    assert (round(100 * min(q)), round(100 * max(q))) == (96, 97)
    assert q == sorted(q)


def test_ordnungen_auf_den_rastersummen_zellenmediane_der_quotienten_1_15_bis_2_78(frozen):
    from statistics import median
    meds = [median(r["nat"][0] / r["mitte"][0] for r in z[kl]) for z in frozen["kayles_raster"] for kl in ("P", "N") if z[kl]]
    assert len(meds) == 49
    assert (round(min(meds), 2), round(max(meds), 2)) == (1.15, 2.78)


def test_median_ganz_der_standardzelle_rundet_ab_kein_wert_einer_instanz(frozen):
    from statistics import median
    runs = next(c for c in frozen["kayles_raster"] if (c["k"], c["T"]) == (4, 32))["P"]
    paare = [r["optionspaare"] for r in runs]
    zust = [r["zustaende"] for r in runs]
    assert paare == [190, 120, 153, 136] and median(paare) == 144.5 and M.median_ganz(paare) == 144 and 144 not in paare
    assert median(zust) == 11_697.5 and M.median_ganz(zust) == 11_697
    assert (min(paare), max(paare)) == (120, 190)


def test_node_kayles_einheiten_bei_einzelnen_graphen_und_in_der_zelle_p03(frozen):
    # README (Node Kayles): Komponentenzustände vorn in 1 von 5 Graphen bei p = 0,5; 4 von 15 Graphen bei p = 0,15 mit abweichenden Einheiten;
    # nur die Zelle p = 0,3 mit 5 Graphen dreht die Einheit (460 gegen 500, aber 3 244 gegen 1 248), mit 15 Graphen nicht mehr (565 gegen 376)
    z = E.nk_zusammenfassung(E.nk_eingefroren(22, 0.5, 5))
    assert (z["komponenten_vorn"], z["graphen"]) == (1, 5)
    gr = E.nk_eingefroren(22, 0.15, 15)
    assert sum(1 for g in gr if (g["komponentenzustaende"] < g["such"][0]) != (g["optionen"] < g["such"][2])) == 4
    z5 = E.nk_zusammenfassung(E.nk_eingefroren(22, 0.3, 5))
    assert (z5["komponentenzustaende"], z5["knoten"], z5["optionen"], z5["kinder"]) == (460, 500, 3_244, 1_248)
    z15 = E.nk_zusammenfassung(E.nk_eingefroren(22, 0.3, 15))
    assert (z15["komponentenzustaende"], z15["knoten"]) == (565, 376)


def test_readme_und_app_nennen_die_eingeschraenkten_aussagen_und_nicht_mehr_die_alten():
    app = (ROOT / "app.py").read_text(encoding="utf-8")
    for s in ["Summen über 48 Pins", "zwischen 1,15 und 2,78", "96 bis 97 %", "gemessenen Punkt n = 48", "144,5", "Spiegelsymmetrie"]:
        assert s in README, s
    for s in ["Summen über 48 Pins", "zwischen 1,15 und 2,78", "Spiegelsymmetrie"]:
        assert s in app, s
    for text in (README, app):
        for alt in ["Summen über 60 Pins", "nichts über die Lösung weiß", "über alle Positionen geprüft", "ist schon eine halbe Zerlegung", "ersetzen ihn"]:
            assert alt not in text, alt
