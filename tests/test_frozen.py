"""Eingefrorene Messtabellen (gru_frozen.json): innere Widerspruchsfreiheit der ganzen Datei und Neurechnung einer Stichprobe von Zellen.

Die ganze Datei neu zu rechnen dauert Minuten und ist Sache des Erzeugers (`tools/gru_make_tables.py --check`, Ergebnis im Bericht BAU-02.md);
hier laufen die Invarianten über ALLE Zellen und eine feste Auswahl kleiner Zellen noch einmal von Grund auf."""

import json
import sys
from math import comb
from pathlib import Path

import pytest

import gru_core as K
import gru_evaluation as E
import gru_instanzen as I
import gru_measure as M
import gru_search as S

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "tools"))
import gru_make_tables as GEN  # noqa: E402


@pytest.fixture(scope="module")
def frozen():
    return json.loads((ROOT / "gru_frozen.json").read_text(encoding="utf-8"))


def _erg(e):
    """Listenformat -> (knoten, treffer, kinder) oder None, wenn nicht fertig."""
    return tuple(e) if isinstance(e, list) else None


def test_datei_hat_alle_abschnitte_und_die_meta_angaben_des_erzeugers(frozen):
    assert set(frozen) == {"meta", *GEN.ABSCHNITTE}
    assert frozen["meta"] == GEN.META


def test_datei_ist_lf_und_eine_zeile_je_abschnitt():
    roh = (ROOT / "gru_frozen.json").read_bytes()
    assert b"\r" not in roh
    assert roh.decode("utf-8").splitlines()[0] == "{" and len(roh.decode("utf-8").splitlines()) == len(GEN.ABSCHNITTE) + 3   # { meta, 6 Abschnitte, }


def test_kayles_raster_alle_zellen_des_rasters_sind_da(frozen):
    zellen = {(z["k"], z["T"]) for z in frozen["kayles_raster"]}
    assert zellen == {(k, T) for k in GEN.KAYLES_K for T in GEN.KAYLES_T}


def test_kayles_raster_invarianten_ueber_alle_laeufe(frozen, grundy):
    for zelle in frozen["kayles_raster"]:
        k, T = zelle["k"], zelle["T"]
        for kl in ("P", "N"):
            assert len(zelle[kl]) <= 4
            for r in zelle[kl]:
                reihen = r["reihen"]
                assert len(reihen) == k and sum(reihen) == T and reihen == sorted(reihen)
                x = 0
                for q in reihen:
                    x ^= grundy[q]
                assert r["klasse"] == kl and (x == 0) == (kl == "P")
                assert r["xor_ops"] == k - 1 and r["mex_aufrufe"] == max(reihen) + 1 and r["optionspaare"] == max(reihen) * (max(reihen) + 1) // 2
                for m in ("nat", "mitte", "maske", "baum"):
                    e = _erg(r[m])
                    if e is None:
                        continue
                    knoten, treffer, kinder = e
                    # jedes erzeugte Kind ist ein neuer Knoten oder ein Treffer; die Wurzel ist der eine Knoten ohne Elternkind
                    assert kinder == knoten - 1 + treffer, (k, T, m)
                    if m == "baum":
                        assert treffer == 0
                    if m in ("nat", "mitte") and r["zustaende"] is not None:
                        assert knoten <= r["zustaende"]
                if T > GEN.KAYLES_ROH_BIS_T:
                    assert r["maske"] is None and r["baum"] is None
                else:
                    assert r["maske"] is not None and r["baum"] is not None
                assert (r["zustaende"] is None) == (T > GEN.KAYLES_ZUSTAENDE_BIS_T)


def test_kayles_reihe_zaehlungen_ueber_alle_punkte(frozen):
    p = K.partitionen(70)
    assert [r["n"] for r in frozen["kayles_reihe"]] == list(GEN.REIHE_N)
    for r in frozen["kayles_reihe"]:
        n = r["n"]
        assert r["zustaende"] == p[n + 1] and r["optionspaare"] == n * (n + 1) // 2 and r["mex_aufrufe"] == n + 1
        for m in ("nat", "mitte", "maske", "baum"):
            e = _erg(r[m])
            if e:
                assert e[2] == e[0] - 1 + e[1]
        assert (r["maske"] is None) == (n > 32) and (r["baum"] is None) == (n > 20)
        assert _erg(r["nat"]) and _erg(r["mitte"]), "bis 2 000 000 Knoten ist jede Einzelreihe fertig geworden"


def test_nim_raster_formeln_und_klassen(frozen):
    zellen = {(z["k"], z["s"]) for z in frozen["nim_raster"]}
    assert zellen == {(k, s) for k in GEN.NIM_K for s in GEN.NIM_S}
    for z in frozen["nim_raster"]:
        k, s = z["k"], z["s"]
        assert z["zustaende"] == {"geordnet": (s + 1) ** k, "sortiert": comb(s + k, k), "komponenten": k * (s + 1), "xor_ops": k - 1, "mex_aufrufe": s + 1}
        for kl in ("P", "N"):
            for r in z[kl]:
                x = 0
                for h in r["haufen"]:
                    x ^= h
                assert (x == 0) == (kl == "P") and len(r["haufen"]) == k and max(r["haufen"]) <= s
                baum, geord = _erg(r["baum"]), _erg(r["geordnet"])
                if baum and geord:
                    assert geord[0] <= baum[0]   # gleiche Zugreihenfolge: die Tabelle spart nur ein


def test_node_kayles_und_geography_invarianten(frozen):
    for z in frozen["nodekayles"]:
        assert len(z["graphen"]) == 15
        for g in z["graphen"]:
            assert g["erster_gewinnt"] == (g["wert"] != 0)
            s = _erg(g["such"])
            if s:
                assert s[0] <= g["zustaende"] and s[2] == s[0] - 1 + s[1]
    for z in frozen["geography"]:
        assert len(z["graphen"]) == 5
        for g in z["graphen"]:
            s = _erg(g["such"])
            if s and g["zustaende"] != "ueber":
                assert s[0] <= g["zustaende"]


def test_vollstaendige_digraphen(frozen):
    for r in frozen["vollstaendig"]:
        n = r["n"]
        assert r["zustaende"] == 1 + (n - 1) * 2 ** (n - 2)
        assert r["beginner_gewinnt"] == (n % 2 == 0)


# ---------------------------------------------------------------------------------------------------------------- Neurechnung einer Stichprobe
@pytest.mark.parametrize("k,T", [(k, T) for k in (1, 2, 3, 4) for T in (12, 16)] + [(2, 24), (4, 24), (3, 32), (4, 32)])
def test_kayles_zellen_neu_gerechnet(frozen, grundy, k, T):
    # Suche F, Zustände und Zählungen werden neu gerechnet; die rohen Suchen nur, wo sie billig sind (Tabelle auf Bitmaske bei T <= 16)
    neu = M.kayles_zelle(k, T, grundy, 4, I.BASIS_SEED, roh=False, zustaende=T <= 32)
    alt = next(z for z in frozen["kayles_raster"] if z["k"] == k and z["T"] == T)
    for kl in ("P", "N"):
        neu_json = json.loads(json.dumps(neu[kl]))
        assert len(neu_json) == len(alt[kl])
        for a, b in zip(neu_json, alt[kl]):
            for feld in a:
                if feld not in ("maske", "baum"):
                    assert a[feld] == b[feld], (k, T, kl, feld)
            if T <= 16:
                m = S.suche_f(S.brett(b["reihen"]), S.kinder_kayles_maske, None, True, M.CAP_ROH)
                assert M.ergebnis(m) == b["maske"], (k, T, kl, b["reihen"])


@pytest.mark.parametrize("k,T", [(4, 40), (4, 48)])
def test_grosse_kayles_zellen_nur_suche_f_neu_gerechnet(frozen, grundy, k, T):
    neu = M.kayles_zelle(k, T, grundy, 4, I.BASIS_SEED, roh=False, zustaende=False)
    alt = next(z for z in frozen["kayles_raster"] if z["k"] == k and z["T"] == T)
    for kl in ("P", "N"):
        assert [r["nat"] for r in neu[kl]] == [r["nat"] for r in alt[kl]]
        assert [r["mitte"] for r in neu[kl]] == [r["mitte"] for r in alt[kl]]
        assert [r["reihen"] for r in neu[kl]] == [r["reihen"] for r in alt[kl]]


@pytest.mark.parametrize("n", [4, 8, 12, 16, 24, 32, 44, 48, 52])
def test_einzelreihen_neu_gerechnet(frozen, n):
    # Suche F in beiden Ordnungen und die Zählungen; die rohen Suchen nur, wo sie billig sind (Baum bis n = 12, Tabelle auf Bitmaske bis n = 16)
    alt = next(r for r in frozen["kayles_reihe"] if r["n"] == n)
    assert M.ergebnis(S.suche_f((n,), S.kinder_kayles_natuerlich)) == alt["nat"]
    assert M.ergebnis(S.suche_f((n,), S.kinder_kayles_mitte)) == alt["mitte"]
    assert K.partitionen(n + 1)[n + 1] == alt["zustaende"] and K.kayles_optionspaare(n) == alt["optionspaare"]
    if n <= 16:
        assert M.ergebnis(S.suche_f(S.brett((n,)), S.kinder_kayles_maske, None, True, M.CAP_ROH)) == alt["maske"]
    if n <= 12:
        assert M.ergebnis(S.suche_f(S.brett((n,)), S.kinder_kayles_maske, None, False, M.CAP_ROH)) == alt["baum"]


@pytest.mark.parametrize("k,s", [(2, 3), (3, 7), (4, 11), (4, 15), (5, 7)])
def test_nim_zellen_neu_gerechnet(frozen, k, s):
    neu = M.nim_zelle(k, s, 5, I.BASIS_SEED)
    alt = next(z for z in frozen["nim_raster"] if z["k"] == k and z["s"] == s)
    for kl in ("P", "N"):
        assert json.loads(json.dumps(neu[kl])) == alt[kl]


@pytest.mark.parametrize("n,p", [(10, 0.15), (10, 0.5), (14, 0.3), (18, 0.15), (22, 0.5)])
def test_node_kayles_zellen_neu_gerechnet(frozen, n, p):
    z = next(z for z in frozen["nodekayles"] if z["n"] == n and z["p"] == p)
    seeds = [I.BASIS_SEED + 10000 * z["nr"] + i for i in range(5)]
    assert json.loads(json.dumps(M.nk_graphen(n, p, seeds))) == z["graphen"][:5]


@pytest.mark.parametrize("n,c", [(8, 1.5), (8, 6.0), (12, 4.0), (16, 2.5), (20, 1.5), (20, 2.5)])
def test_geography_zellen_neu_gerechnet(frozen, n, c):
    z = next(z for z in frozen["geography"] if z["n"] == n and z["c"] == c)
    neu = [M.geo_lauf(n, c, I.BASIS_SEED + 10000 * z["nr"] + i) for i in range(5)]
    assert json.loads(json.dumps(neu)) == z["graphen"]


def test_live_und_eingefroren_stimmen_beim_standard_seed_ueberein(frozen, grundy):
    # die App rechnet bis 40 Pins selbst; beim Standard-Zufalls-Seed und Budget 2 000 000 muss das Raster herauskommen
    for k, T, kl in [(4, 32, "P"), (2, 32, "N"), (3, 24, "P"), (4, 40, "N")]:
        e3 = E.e3_zelle(k, T, kl, I.BASIS_SEED, 2_000_000, grundy)
        alt = next(z for z in frozen["kayles_raster"] if z["k"] == k and z["T"] == T)[kl]
        assert e3["quelle"] == "jetzt gerechnet"
        assert [r["nat"] for r in e3["runs"]] == [r["nat"] for r in alt]
        assert [r["mitte"] for r in e3["runs"]] == [r["mitte"] for r in alt]
        assert [r["zustaende"] for r in e3["runs"]] == [r["zustaende"] for r in alt]
        assert e3["roh_gleich"]
    e3 = E.e3_zelle(4, 48, "P", I.BASIS_SEED, 300_000, grundy)
    assert e3["quelle"] == "eingefrorenes Raster" and e3["roh"] is None
