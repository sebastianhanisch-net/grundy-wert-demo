"""Erzeugt die eingefrorenen Messtabellen `gru_frozen.json` (Kayles-Raster, Einzelreihen, Nim-Raster, Node Kayles, Geography, vollständige Digraphen).

    <python> tools/gru_make_tables.py --write              # alle Abschnitte rechnen und die Datei schreiben
    <python> tools/gru_make_tables.py --check              # alle Abschnitte neu rechnen und mit der Datei vergleichen (Exit-Code 1 bei Abweichung)
    <python> tools/gru_make_tables.py --check --section nim_raster

Alles ist deterministisch (SplitMix64, feste Zufalls-Seeds, Zählungen statt Sekunden). Rechenzeit: einige Minuten, ein Prozess.
Die Obergrenzen stehen in gru_measure.py (CAP_F, CAP_ROH, CAP_NIM, CAP_GRAPH); die Budgets der App (300 000 und 2 000 000 Knoten) werden aus
den gespeicherten Knotenzahlen gelesen, nicht neu gerechnet."""

import argparse
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
sys.setrecursionlimit(100000)

import gru_core as K  # noqa: E402
import gru_graph as G  # noqa: E402
import gru_instanzen as I  # noqa: E402
import gru_measure as M  # noqa: E402

FROZEN = ROOT / "gru_frozen.json"
KAYLES_K = (1, 2, 3, 4)
KAYLES_T = (12, 16, 20, 24, 32, 40, 48)
KAYLES_ROH_BIS_T = 24
KAYLES_ZUSTAENDE_BIS_T = 32
REIHE_N = (4, 8, 12, 16, 20, 24, 28, 32, 40, 44, 48, 52, 56, 60)
NIM_K = (2, 3, 4, 5, 6)
NIM_S = (3, 7, 11, 15, 23)
NK_N = (10, 14, 18, 22)
NK_P = (0.15, 0.3, 0.5)
NK_GRAPHEN = 15
GEO_N = (8, 12, 16, 20)
GEO_C = (1.5, 2.5, 4.0, 6.0)
GEO_GRAPHEN = 5


def abschnitt_kayles_raster():
    grundy = K.grundy_tabelle("K", 60)
    zellen = []
    for k in KAYLES_K:
        for T in KAYLES_T:
            z = M.kayles_zelle(k, T, grundy, 4, I.BASIS_SEED, roh=T <= KAYLES_ROH_BIS_T, zustaende=T <= KAYLES_ZUSTAENDE_BIS_T)
            zellen.append({"k": k, "T": T, "P": z["P"], "N": z["N"]})
    return zellen


def abschnitt_kayles_reihe():
    return [M.kayles_reihe(n) for n in REIHE_N]


def abschnitt_nim_raster():
    zellen = []
    for k in NIM_K:
        for s in NIM_S:
            z = M.nim_zelle(k, s, 5, I.BASIS_SEED)
            zellen.append({"k": k, "s": s, "zustaende": M.nim_zustaende(k, s), "P": z["P"], "N": z["N"]})
    return zellen


def abschnitt_nodekayles():
    zellen = []
    nr = 0
    for n in NK_N:
        for p in NK_P:
            nr += 1
            seeds = [I.BASIS_SEED + 10000 * nr + i for i in range(NK_GRAPHEN)]
            zellen.append({"nr": nr, "n": n, "p": p, "graphen": M.nk_graphen(n, p, seeds)})
    return zellen


def abschnitt_geography():
    zellen = []
    nr = 0
    for n in GEO_N:
        for c in GEO_C:
            nr += 1
            graphen = [M.geo_lauf(n, c, I.BASIS_SEED + 10000 * nr + i) for i in range(GEO_GRAPHEN)]
            zellen.append({"nr": nr, "n": n, "c": c, "graphen": graphen})
    return zellen


def abschnitt_vollstaendig():
    out = []
    for n in range(2, 10):
        memo = {}
        gewinnt = G.geo_wahr(G.vollstaendiger_digraph(n), 0, 1, memo)
        out.append({"n": n, "zustaende": len(memo), "beginner_gewinnt": gewinnt})
    return out


ABSCHNITTE = {
    "kayles_raster": abschnitt_kayles_raster,
    "kayles_reihe": abschnitt_kayles_reihe,
    "nim_raster": abschnitt_nim_raster,
    "nodekayles": abschnitt_nodekayles,
    "geography": abschnitt_geography,
    "vollstaendig": abschnitt_vollstaendig,
}

META = {
    "basis_seed": I.BASIS_SEED,
    "cap_f": M.CAP_F,
    "cap_roh": M.CAP_ROH,
    "cap_nim": M.CAP_NIM,
    "cap_graph": M.CAP_GRAPH,
    "format": "Suche: [Knoten, Treffer, erzeugte Kinder]; \"ueber\": über der Obergrenze abgebrochen; null: nicht gemessen",
}


def lade():
    return json.loads(FROZEN.read_text(encoding="utf-8"))


def schreibe(daten):
    zeilen = ["{"]
    teile = [f'"{k}":{json.dumps(v, ensure_ascii=False, separators=(",", ":"))}' for k, v in daten.items()]
    zeilen.append(",\n".join(teile))
    zeilen.append("}")
    with open(FROZEN, "w", encoding="utf-8", newline="\n") as f:
        f.write("\n".join(zeilen) + "\n")


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    gruppe = ap.add_mutually_exclusive_group(required=True)
    gruppe.add_argument("--write", action="store_true")
    gruppe.add_argument("--check", action="store_true")
    ap.add_argument("--section", choices=sorted(ABSCHNITTE), action="append")
    args = ap.parse_args()
    namen = args.section or list(ABSCHNITTE)
    if args.write:
        alt = lade() if FROZEN.exists() and args.section else {}
        daten = {"meta": META}
        for name in ABSCHNITTE:
            if name in namen:
                daten[name] = ABSCHNITTE[name]()
                print(f"{name}: berechnet", flush=True)
            elif name in alt:
                daten[name] = alt[name]
        schreibe(daten)
        print(f"geschrieben: {FROZEN}")
        return 0
    soll = lade()
    fehler = 0
    if soll.get("meta") != META:
        print("meta: Abweichung")
        fehler += 1
    for name in namen:
        neu = json.loads(json.dumps(ABSCHNITTE[name]()))
        if neu == soll.get(name):
            print(f"{name}: gleich")
        else:
            print(f"{name}: ABWEICHUNG")
            fehler += 1
    return 1 if fehler else 0


if __name__ == "__main__":
    sys.exit(main())
