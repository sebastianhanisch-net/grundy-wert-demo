"""Verdikte (reine Funktionen): jeder Zweig an handgesetzten Zeilen, jede Zahl im Text, die Art (success/info/warning/error) und die Schwellen."""

import gru_core as K
import gru_evaluation as E

NBSP = " "


def zelle(laeufe, im_budget, median=None, mn=None, mx=None):
    return {"laeufe": laeufe, "im_budget": im_budget, "median": median, "min": mn, "max": mx}


def z3(nat, mitte, budget=300_000, laeufe=4, optionspaare=144, xor_ops=3):
    return {"laeufe": laeufe, "budget": budget, "nat": nat, "mitte": mitte, "optionspaare": optionspaare, "xor_ops": xor_ops}


# ---------------------------------------------------------------------------------------------------------------- Format
def test_formate():
    assert E.fmt_int(300000) == f"300{NBSP}000"
    assert E.fmt_int(7) == "7"
    assert E.fmt_dez(0.15, 2) == "0,15"
    assert E.fmt_dez(2.0) == "2,0"
    assert E.reihen_wort(1) == "1 Reihe" and E.reihen_wort(4) == "4 Reihen"


# ---------------------------------------------------------------------------------------------------------------- E1
def test_verdict_e1_kayles_mit_unterschied_zwischen_groesse_und_wert(wahrheit):
    art, text = E.verdict_e1(E.e1_rechne("Kayles", 5, wahrheit))
    assert art == "success"
    assert "Kayles-Reihe 5 hat den Grundy-Wert 4" in text and "von 9 geprüften Haufen" in text and "nicht die Größe der Reihe (5 Pins)" in text


def test_verdict_e1_kayles_wert_gleich_groesse_ohne_zusatz(wahrheit):
    art, text = E.verdict_e1(E.e1_rechne("Kayles", 3, wahrheit))
    assert art == "success" and "Grundy-Wert 3" in text and "nicht die Größe" not in text


def test_verdict_e1_nim(wahrheit):
    art, text = E.verdict_e1(E.e1_rechne("Nim", 7, wahrheit))
    assert art == "info" and "genau h = 7" in text and "von 10 geprüften Haufen" in text and "bringt hier nichts" in text


def test_verdict_e1_widerspruch_wird_als_fehler_gemeldet():
    r = {"spiel": "Kayles", "n": 5, "mex": 4, "p_haufen": [3], "geprueft": 9}
    art, text = E.verdict_e1(r)
    assert art == "error" and "Widerspruch" in text and "[3]" in text


def test_e1_rechne_von_hand(wahrheit):
    r = E.e1_rechne("Kayles", 5, wahrheit)
    # Reihe 5: Optionen (0,4) 1, (1,3) 2, (2,2) 0 mit einem Pin; (0,3) 3, (1,2) 3 mit zwei Pins
    assert [(z["pins"], z["rest"], z["wert"]) for z in r["optionen"]] == [(1, (0, 4), 1), (1, (1, 3), 2), (1, (2, 2), 0), (2, (0, 3), 3), (2, (1, 2), 3)]
    assert (r["mex"], r["g"], r["p_haufen"], r["geprueft"]) == (4, 4, [4], 9)
    n = E.e1_rechne("Nim", 4, wahrheit)
    assert [z["wert"] for z in n["optionen"]] == [0, 1, 2, 3] and n["p_haufen"] == [4] and n["geprueft"] == 7


# ---------------------------------------------------------------------------------------------------------------- E2
def test_e2_kontexte_zaehlen():
    assert len(E.e2_kontexte(False)) == 36
    assert len(E.e2_kontexte(True)) == 324
    assert len(set(E.e2_kontexte(True))) == 324


def test_verdict_e2_gleichwertig_nicht_gleich(wahrheit):
    art, text = E.verdict_e2(E.e2_rechne(5, E.C.E2_KONTEXTE[1], wahrheit))
    assert art == "success"
    assert "324 von 324" in text and "h′ = 4" in text and "11 gegen 5 erreichbare Positionen" in text


def test_verdict_e2_nur_nim_kontexte_und_reihe_0(wahrheit):
    r = E.e2_rechne(0, E.C.E2_KONTEXTE[0], wahrheit)
    art, text = E.verdict_e2(r)
    assert r["g"] == 0 and r["kontexte"] == 36
    assert art == "success" and "36 von 36" in text


def test_verdict_e2_gleiche_positionszahl_und_widerspruch():
    ok = {"n": 1, "g": 1, "kontexte": 36, "gleich": 36, "gegenprobe": {0: 10, 1: 36, 2: 12}, "positionen_reihe": 2, "positionen_haufen": 2}
    art, text = E.verdict_e2(ok)
    assert art == "success" and "Beide haben 2 erreichbare Positionen" in text
    schlecht = dict(ok, gleich=35)
    assert E.verdict_e2(schlecht)[0] == "error"
    zweite = dict(ok, gegenprobe={0: 10, 1: 36, 2: 36})
    art, text = E.verdict_e2(zweite)
    assert art == "error" and "[1, 2]" in text


# ---------------------------------------------------------------------------------------------------------------- E3
def test_verdict_e3_alles_im_budget_ist_info():
    z = z3(zelle(4, 4, 10_989, 9_687, 11_850), zelle(4, 4, 5_868, 5_694, 7_230))
    art, text = E.verdict_e3(4, 32, "P (der Beginner verliert)", z)
    assert art == "info"
    assert "Kayles, 4 Reihen mit zusammen 32 Pins, Start P, Budget 300" in text
    assert f"10{NBSP}989 Knoten (kleinster 9{NBSP}687, größter 11{NBSP}850)" in text and f"5{NBSP}868" in text
    assert "144 Optionspaare" in text and "3 XOR-Operationen" in text and "kein Zeitvergleich" in text


def test_verdict_e3_ein_lauf_ueber_dem_budget_ist_warnung():
    z = z3(zelle(4, 3, 200_000, 190_000, 210_000), zelle(4, 4, 100_000, 90_000, 110_000))
    art, text = E.verdict_e3(4, 48, "N (der Beginner gewinnt)", z)
    assert art == "warning" and "Start N" in text
    assert f"1 von 4 Läufen über dem Budget, die übrigen im Median 200{NBSP}000 Knoten" in text


def test_verdict_e3_alle_laeufe_ueber_dem_budget():
    z = z3(zelle(2, 0), zelle(2, 2, 250_000, 240_000, 260_000), laeufe=2)
    art, text = E.verdict_e3(2, 48, "P (der Beginner verliert)", z)
    assert art == "warning" and "Suche F natürlich: alle 2 Läufe über dem Budget" in text


def test_verdict_e3_genau_am_budget_zaehlt_als_im_budget():
    z = z3(zelle(1, 1, 300_000, 300_000, 300_000), zelle(1, 1, 299_999, 299_999, 299_999), laeufe=1)
    assert E.verdict_e3(1, 48, "N", z)[0] == "info"


def test_verdict_e3_eine_reihe_start_p_hat_nichts_zu_messen():
    art, text = E.verdict_e3(1, 32, "P (der Beginner verliert)", z3(None, None, laeufe=0))
    assert art == "info" and "Start P" in text and "nichts zu messen" in text and "1 Reihe mit zusammen 32 Pins" in text


def test_verdict_e3_xor_wortlaut_bei_0_und_1():
    z = z3(zelle(1, 1, 10, 10, 10), zelle(1, 1, 5, 5, 5), laeufe=1, xor_ops=0)
    assert "0 XOR-Operationen" in E.verdict_e3(1, 12, "N", z)[1]
    z = z3(zelle(1, 1, 10, 10, 10), zelle(1, 1, 5, 5, 5), laeufe=1, xor_ops=1)
    assert "und 1 XOR-Operation." in E.verdict_e3(2, 12, "N", z)[1]


def test_zelle_text():
    assert E.zelle_text(None) == "nicht gemessen"
    assert E.zelle_text(zelle(0, 0)) == "nicht gemessen"
    assert E.zelle_text(zelle(3, 0)) == "alle 3 über Budget"
    assert E.zelle_text(zelle(4, 4, 1234, 1000, 1500)) == f"1{NBSP}234 (1{NBSP}000–1{NBSP}500)"
    assert E.zelle_text(zelle(4, 3, 1234, 1000, 1500)).endswith(", 1 von 4 über Budget")


# ---------------------------------------------------------------------------------------------------------------- Nim
def test_verdict_nim_zweige():
    zu = {"geordnet": 65_536, "sortiert": 3_876, "xor_ops": 3, "mex_aufrufe": 16, "komponenten": 64}
    z = {"laeufe": 5, "k": 4, "s": 15, "zustaende": zu, "baum": zelle(5, 1, 137_163, 137_163, 137_163), "geordnet": zelle(5, 5, 3_659, 205, 12_026), "sortiert": zelle(5, 5, 863, 84, 1_997)}
    art, text = E.verdict_nim("P (der Beginner verliert)", z)
    assert art == "info"
    assert "Nim, 4 Haufen der Größe 1 bis 15, Start P, Budget 150" in text
    assert "Baum ohne Tabelle: 4 von 5 Läufen über dem Budget, die übrigen im Median 137" in text
    assert f"(65{NBSP}536 Zustände) im Median 3{NBSP}659 Knoten" in text and f"(3{NBSP}876 Zustände) im Median 863 Knoten" in text
    assert "3 XOR-Operationen, 16 mex-Einträge (Haufen 0 bis 15)" in text
    z["baum"] = zelle(5, 0)
    assert "Baum ohne Tabelle: alle 5 Läufe über dem Budget" in E.verdict_nim("N", z)[1]
    z["laeufe"] = 0
    assert "keine Stellung dieser Klasse" in E.verdict_nim("N", z)[1]


# ---------------------------------------------------------------------------------------------------------------- E4
def reihe(n, nat, mitte, maske=None, baum=None):
    return {"n": n, "nat": nat, "mitte": mitte, "maske": maske, "baum": baum}


ROWS = [
    reihe(4, [7, 6, 12], [4, 0, 3], [10, 9, 18], [32, 0, 31]),
    reihe(8, [29, 50, 78], [14, 7, 20], [133, 219, 351], [4982, 0, 4981]),
    reihe(12, [95, 249, 343], [43, 48, 90], [1709, 4309, 6017], "ueber"),
    reihe(16, [275, 892, 1166], [126, 235, 360], "ueber", "ueber"),
    reihe(20, [100_000, 1, 1], [90_000, 1, 1], None, None),
    reihe(24, [300_000, 1, 1], [300_001, 1, 1], None, None),
    reihe(28, [300_001, 1, 1], [200_000, 1, 1], None, None),
]


def test_e4_grenze_nutzt_das_budget_und_stoppt_bei_fehlender_messung():
    assert E.e4_grenze(ROWS, "nat", 300_000) == (24, 28)          # 300 000 ist noch im Budget, 300 001 nicht
    assert E.e4_grenze(ROWS, "mitte", 300_000) == (20, 24)        # 300 001 über Budget am Punkt 24, danach wird nicht weiter gesucht
    assert E.e4_grenze(ROWS, "baum", 300_000) == (8, 12)          # "ueber" zählt als über Budget
    assert E.e4_grenze(ROWS, "maske", 300_000) == (12, 16)
    assert E.e4_grenze(ROWS[:4], "nat", 300_000) == (16, None)    # alle gemessenen Punkte im Budget
    assert E.e4_grenze(ROWS[4:], "maske", 300_000) == (None, None)  # keine Messung: kein letzter Punkt
    assert E.e4_grenze([], "nat", 10) == (None, None)


def test_e4_grenze_ist_unabhaengig_von_der_reihenfolge_der_zeilen():
    assert E.e4_grenze(list(reversed(ROWS)), "nat", 300_000) == E.e4_grenze(ROWS, "nat", 300_000)


def test_verdict_e4_warnung_mit_grenzen_und_quotienten():
    quot = {"nat": (0.7, 0.95, 14), "mitte": (0.35, 0.7, 14)}
    art, text = E.verdict_e4(ROWS, 300_000, quot)
    assert art == "warning"
    assert f"Bei Budget 300{NBSP}000 Knoten reicht Suche F (Einzelreihe, Start N, gemessene Punkte n = 4 bis 28)" in text
    assert "natürlich bis n = 24, bei n = 28 nicht mehr" in text and "Mitte-zuerst bis n = 20, bei n = 24 nicht mehr" in text
    assert "Baum ohne Tabelle bis n = 8, bei n = 12 nicht mehr" in text and "Tabelle auf Bitmaske bis n = 12, bei n = 16 nicht mehr" in text
    assert "auf den 14 Raster-Zellen" in text and "natürlich 0,70 bis 0,95" in text and "Mitte-zuerst 0,35 bis 0,70" in text


def test_verdict_e4_alles_im_budget_ist_success_und_nennt_es():
    rows = ROWS[:4]
    art, text = E.verdict_e4(rows, 2_000_000, {"nat": (0.7, 0.95, 14), "mitte": (0.35, 0.7, 14)})
    assert art == "success" and "bestätigt sich bei diesem Budget nicht" in text
    assert "natürlich bis n = 16 (letzter gemessener Punkt)" in text


def test_e4_zustandsquotienten_liegen_unter_1():
    q = E.e4_zustandsquotienten()
    assert q["nat"][2] == 14 and q["mitte"][2] == 14
    assert 0 < q["mitte"][0] <= q["mitte"][1] < 1 and 0 < q["nat"][0] <= q["nat"][1] < 1


# ---------------------------------------------------------------------------------------------------------------- E5
def nkz(**kw):
    z = {"graphen": 5, "zustaende": 9_211, "knoten": 3_137, "kinder": 9_616, "komponentenzustaende": 954, "optionen": 8_129, "optionen_vorn": 4, "komponenten_vorn": 5, "quot_zust_komp": 8.3}
    z.update(kw)
    return z


def test_verdict_nk_vier_faelle():
    art, text = E.verdict_nk(22, 0.15, nkz())
    assert art == "info" and "Node Kayles, n = 22 Knoten, Kantenwahrscheinlichkeit 0,15, Median über 5 Graphen" in text
    assert "Zerlegung vorn in beiden Einheiten" in text and "(3,3-fach)" in text and "(1,2-fach)" in text and "Optionen < Kinder in 4 von 5 Graphen" in text
    # Positionen vorn, Züge nicht: Optionen >= Kinder
    t = E.verdict_nk(22, 0.5, nkz(komponentenzustaende=187, knoten=43, optionen=894, kinder=79))[1]
    assert "Suche vorn in beiden Einheiten" in t or "nur in Positionen" in t
    pos_nur = E.verdict_nk(22, 0.3, nkz(komponentenzustaende=100, knoten=500, optionen=3_000, kinder=1_000))[1]
    assert "Zerlegung vorn nur in Positionen" in pos_nur and "in Zügen nicht" in pos_nur
    zug_nur = E.verdict_nk(22, 0.3, nkz(komponentenzustaende=600, knoten=500, optionen=800, kinder=1_000))[1]
    assert "Suche vorn in Positionen" in zug_nur and "Zerlegung vorn in Zügen" in zug_nur
    beide = E.verdict_nk(22, 0.5, nkz(komponentenzustaende=187, knoten=43, optionen=894, kinder=79))[1]
    assert "Suche vorn in beiden Einheiten" in beide


def test_verdict_nk_gleichstand_zaehlt_nicht_als_vorn():
    t = E.verdict_nk(10, 0.3, nkz(komponentenzustaende=50, knoten=50, optionen=60, kinder=60))[1]
    assert "Suche vorn in beiden Einheiten" in t


def test_verdict_geo_zweige():
    zeilen = [{"n": 6, "graphen": 5, "knoten": 19}, {"n": 12, "graphen": 5, "knoten": 427}]
    f = E.geo_wachstum(zeilen)
    assert abs(f - (427 / 19) ** (1 / 6)) < 1e-12
    art, text = E.verdict_geo(6.0, zeilen)
    assert art == "info" and "Ausgrad 6,0" in text and "von 19 (n = 6) auf 427 (n = 12)" in text and "×1,68 je zusätzlichem Knoten" in text and "Keine Komponenten" in text
    flach = [{"n": 6, "graphen": 5, "knoten": 10}, {"n": 12, "graphen": 5, "knoten": 12}]
    assert "kaum Wachstum" in E.verdict_geo(1.5, flach)[1]
    genau = [{"n": 6, "graphen": 5, "knoten": 100}, {"n": 7, "graphen": 5, "knoten": 130}]      # Faktor genau 1,3: noch kein „kaum Wachstum“
    assert "kaum Wachstum" not in E.verdict_geo(2.5, genau)[1]
    einzeln = [{"n": 6, "graphen": 5, "knoten": 19}]
    assert E.geo_wachstum(einzeln) is None and "keine Wachstumsaussage" in E.verdict_geo(6.0, einzeln)[1]
    assert E.geo_wachstum([{"n": 6, "graphen": 5, "knoten": 0}, {"n": 8, "graphen": 5, "knoten": 3}]) is None


def test_verdikte_nennen_nie_sekunden_und_nie_spielwert():
    from gru_evaluation import verdict_e3, verdict_nk
    texte = [verdict_e3(4, 32, "P", z3(zelle(4, 4, 10, 9, 11), zelle(4, 4, 5, 4, 6)))[1], verdict_nk(22, 0.15, nkz())[1]]
    for t in texte:
        assert "Sekunde" not in t and "Spielwert" not in t and " s " not in t


def test_kayles_grundy_werte_im_e1_stimmen_mit_der_tabelle(wahrheit):
    g = K.grundy_tabelle("K", 24)
    for n in range(1, 25):
        assert E.e1_rechne("Kayles", n, wahrheit)["mex"] == g[n]
