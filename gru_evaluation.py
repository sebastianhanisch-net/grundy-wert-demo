"""Auswertung: Rechnungen der fünf Experimente, Zusammenfassungen der Messzellen und die Verdikte als reine Funktionen.

Jedes Verdikt ist `verdict_*(...) -> (Art, Text)`: die App ruft `getattr(st, Art)(Text)`, `tests/test_verdicts.py` prüft jede Zahl im Text an handgesetzten Zeilen.
Die Sätze werden aus den Zahlen erzeugt und nennen Spiel, Start, Einheit und Budget im selben Satz. Zähleinheiten (nie vermischen): Knoten, Treffer,
erzeugte Kinder, Zustände, Komponentenzustände, Optionspaare, Optionen, XOR-Operationen. Sekunden kommen nie vor."""

import json
from functools import lru_cache
from pathlib import Path
from statistics import median

import gru_constants as C
import gru_core as K
import gru_instanzen as I
import gru_measure as M
import gru_search as S

NBSP = " "
FROZEN_PFAD = Path(__file__).resolve().parent / "gru_frozen.json"


# ---------------------------------------------------------------------------------------------------------------- Format
def fmt_int(n):
    """Ganze Zahl mit geschütztem Leerzeichen als Tausendertrenner (300 000)."""
    return f"{int(n):,}".replace(",", NBSP)


def fmt_dez(x, stellen=1):
    """Dezimalzahl mit Komma."""
    return f"{x:.{stellen}f}".replace(".", ",")


def reihen_wort(k):
    return "1 Reihe" if k == 1 else f"{k} Reihen"


@lru_cache(maxsize=1)
def lade_eingefroren():
    """Die eingefrorenen Messtabellen (gru_frozen.json, Erzeuger: tools/gru_make_tables.py)."""
    return json.loads(FROZEN_PFAD.read_text(encoding="utf-8"))


# ---------------------------------------------------------------------------------------------------------------- E1 Wert aus der Definition
def e1_rechne(spiel, n, wahrheit):
    """Optionen, mex und die Probe aus der Definition: welche Nim-Haufen h machen „Position + Haufen h“ zu einer P-Position (Rückwärtsinduktion)."""
    if spiel == "Kayles":
        g = K.grundy_tabelle("K", n)
        zeilen = []
        for j in (1, 2):
            if n >= j:
                for a in range(0, (n - j) // 2 + 1):
                    b = n - j - a
                    zeilen.append({"pins": j, "rest": (a, b), "wert": g[a] ^ g[b]})
        h_max = C.E1_H_KAYLES
        atom = ("K", n)
    else:
        g = K.grundy_tabelle("N", n)
        zeilen = [{"pins": None, "rest": (m,), "wert": m} for m in range(n)]
        h_max = n + 2
        atom = ("N", n)
    p_haufen = K.haufen_die_p_machen(wahrheit, K.norm(atom), h_max)
    return {
        "spiel": spiel, "n": n, "optionen": zeilen, "mex": K.mex({z["wert"] for z in zeilen}), "g": g[n],
        "h_max": h_max, "geprueft": h_max + 1, "p_haufen": p_haufen,
    }


def verdict_e1(r):
    n, wert, p, geprueft = r["n"], r["mex"], r["p_haufen"], r["geprueft"]
    if p != [wert]:
        return "error", f"Widerspruch: die Probe aus der Definition findet die Haufen {p}, das mex ergibt {wert}."
    if r["spiel"] == "Nim":
        return "info", (f"Ein Nim-Haufen hat den Wert seiner Größe: von {geprueft} geprüften Haufen macht genau h = {n} die Summe aus Haufen {n} und Haufen h zu P. "
                        "Die Zerlegung bringt hier nichts.")
    zusatz = "" if wert == n else f" Der Wert ist nicht die Größe der Reihe ({n} Pins)."
    return "success", f"Kayles-Reihe {n} hat den Grundy-Wert {wert}: von {geprueft} geprüften Haufen macht genau h = {wert} die Summe zu P.{zusatz}"


# ---------------------------------------------------------------------------------------------------------------- E2 Gleichwertig, nicht gleich
def e2_kontexte(mit_kayles):
    """Kontexte X: leer, ein Nim-Haufen 1..7, zwei Nim-Haufen 1..7 (36 Kontexte); mit Kayles: dazu je eine Kayles-Reihe 1..8 (36 + 8 * 36 = 324)."""
    fam = [()]
    haufen = [("N", h) for h in range(1, C.E2_NIM_BIS + 1)]
    for h in haufen:
        fam.append((h,))
    for i, h in enumerate(haufen):
        for h2 in haufen[i:]:
            fam.append(tuple(sorted((h, h2))))
    if mit_kayles:
        grund = list(fam)
        for r in range(1, C.E2_KAYLES_BIS + 1):
            for f in grund:
                fam.append(tuple(sorted(f + (("K", r),))))
    return fam


def e2_rechne(n, kontext, wahrheit):
    """Kayles-Reihe n gegen den Nim-Haufen g (ihr Grundy-Wert) in jedem Kontext X; Gegenprobe mit jedem anderen Haufen h′ = 0..8."""
    fam = e2_kontexte(kontext == C.E2_KONTEXTE[1])
    g = K.grundy_tabelle("K", max(n, 1))[n]
    gleich = sum(1 for x in fam if wahrheit.gewinnt(K.norm(*((("K", n),) + x))) == wahrheit.gewinnt(K.norm(*((("N", g),) + x))))
    gegenprobe = {}
    for h in range(C.E2_H_GEGENPROBE + 1):
        gegenprobe[h] = sum(1 for x in fam if wahrheit.gewinnt(K.norm(*((("K", n),) + x))) == wahrheit.gewinnt(K.norm(*((("N", h),) + x))))
    return {
        "n": n, "g": g, "kontexte": len(fam), "gleich": gleich, "gegenprobe": gegenprobe,
        "positionen_reihe": K.erreichbar(K.norm(("K", n))), "positionen_haufen": K.erreichbar(K.norm(("N", g))),
    }


def verdict_e2(r):
    n, g, kx, gleich = r["n"], r["g"], r["kontexte"], r["gleich"]
    ganz_gleich = sorted(h for h, c in r["gegenprobe"].items() if c == kx)
    pa, ph = r["positionen_reihe"], r["positionen_haufen"]
    if gleich != kx or ganz_gleich != [g]:
        return "error", (f"Widerspruch: Reihe {n} und Haufen {g} stimmen in {gleich} von {kx} Kontexten überein; in allen Kontexten gleich sind die Haufen {ganz_gleich}.")
    baum = f"{pa} gegen {ph} erreichbare Positionen: gleichwertig, nicht derselbe Spielbaum." if pa != ph else f"Beide haben {pa} erreichbare Positionen."
    return "success", (f"Kayles-Reihe {n} und Nim-Haufen {g}: in {gleich} von {kx} Kontexten gleicher Ausgang; ein anderer Haufen h′ ist nur für h′ = {g} in allen Kontexten gleich "
                       f"(geprüft h′ = 0 bis {C.E2_H_GEGENPROBE}). {baum}")


# ---------------------------------------------------------------------------------------------------------------- E3 Zerlegen gegen durchsuchen
def eingefrorene_zelle(k, T, start):
    """Die Läufe der Zelle (k, T) aus dem eingefrorenen Raster (Zufalls-Seed der Messreihe)."""
    for zelle in lade_eingefroren()["kayles_raster"]:
        if zelle["k"] == k and zelle["T"] == T:
            return zelle[start]
    raise KeyError((k, T))


def e3_zelle(k, T, start, seed, budget, grundy):
    """Die Läufe der Zelle (k, T) für den Start „P“ oder „N“. T <= 40: Suche F und Zustände jetzt gerechnet (Zufalls-Seed `seed`, Obergrenze = Budget), sonst aus den
    eingefrorenen Messungen. Die rohen Suchen (Baum ohne Tabelle, Tabelle auf Bitmaske) rechnet die App nie selbst: sie stammen aus dem eingefrorenen Raster
    (nur T <= 24 gemessen). Rückgabe: {"runs", "quelle", "roh" (Läufe des Rasters oder None), "roh_gleich" (gleiche Instanzen wie `runs`)}."""
    frozen = eingefrorene_zelle(k, T, start)
    if T <= C.E3_T_LIVE_MAX:
        z = M.kayles_zelle(k, T, grundy, 4, seed, roh=False, zustaende=T <= 32, cap_f=budget, klassen=(start,))
        runs, quelle = z[start], "jetzt gerechnet"
    else:
        runs, quelle = frozen, "eingefrorenes Raster"
    roh = frozen if frozen and frozen[0]["baum"] is not None else None
    return {"runs": runs, "quelle": quelle, "roh": roh, "roh_gleich": seed == I.BASIS_SEED or quelle == "eingefrorenes Raster"}


def _quotient(runs, methode):
    qs = [r[methode][0] / r["zustaende"] for r in runs if isinstance(r[methode], list) and r.get("zustaende")]
    return median(qs) if qs else None


def e3_zusammenfassung(runs, budget, roh=None):
    """Median je Methode über die Läufe einer Zelle; Läufe über dem Budget zählen nicht in den Median, sondern in `laeufe - im_budget`.
    `roh`: Läufe, aus denen die rohen Suchen (Baum, Bitmaske) gelesen werden (Standard: `runs` selbst)."""
    z = {"laeufe": len(runs), "budget": budget}
    for m in ("nat", "mitte", "maske", "baum"):
        quelle = runs if (roh is None or m in ("nat", "mitte")) else roh
        gemessen = [r[m] for r in quelle if r[m] is not None]
        z[m] = M.fasse(gemessen, budget) if gemessen else None
    z["optionspaare"] = M.median_ganz([r["optionspaare"] for r in runs]) if runs else None
    z["xor_ops"] = runs[0]["xor_ops"] if runs else None
    zust = [r["zustaende"] for r in runs if r.get("zustaende") is not None]
    z["zustaende"] = M.median_ganz(zust) if zust else None
    z["quot_nat"] = _quotient(runs, "nat")
    z["quot_mitte"] = _quotient(runs, "mitte")
    return z


def _such_satz(name, f, budget):
    if f["im_budget"] == f["laeufe"]:
        return f"{name} im Median {fmt_int(f['median'])} Knoten (kleinster {fmt_int(f['min'])}, größter {fmt_int(f['max'])})"
    if f["im_budget"] == 0:
        return f"{name}: alle {f['laeufe']} Läufe über dem Budget"
    return (f"{name}: {f['laeufe'] - f['im_budget']} von {f['laeufe']} Läufen über dem Budget, die übrigen im Median {fmt_int(f['median'])} Knoten")


def verdict_e3(k, T, start, z):
    """Verdikt des Kernexperiments (Kayles): Knoten der Suche F in beiden Ordnungen gegen Optionspaare und XOR-Operationen der Grundy-Rechnung."""
    kl = start[0]
    B = z["budget"]
    kopf = f"Kayles, {reihen_wort(k)} mit zusammen {T} Pins, Start {kl}, Budget {fmt_int(B)} Knoten"
    if z["laeufe"] == 0:
        return "info", (f"{kopf}: eine einzelne Reihe aus {T} Pins ist eine N-Position (Grundy-Wert ungleich 0), eine P-Stellung mit einer Reihe gibt es nicht; "
                        "für diesen Start ist nichts zu messen.")
    teile = [_such_satz("Suche F natürlich", z["nat"], B), _such_satz("Suche F Mitte-zuerst", z["mitte"], B)]
    xor_text = "0 XOR-Operationen" if z["xor_ops"] == 0 else (f"{z['xor_ops']} XOR-Operation" if z["xor_ops"] == 1 else f"{z['xor_ops']} XOR-Operationen")
    grundy = f"Grundy-Rechnung: im Median {fmt_int(z['optionspaare'])} Optionspaare (Reihen 0 bis zur längsten) und {xor_text}"
    art = "info" if z["nat"]["im_budget"] == z["nat"]["laeufe"] and z["mitte"]["im_budget"] == z["mitte"]["laeufe"] else "warning"
    return art, (f"{kopf}, Median über {z['laeufe']} Instanzen: {teile[0]}; {teile[1]}. {grundy}. "
                 "Die Einheiten sind verschieden (Knoten, Optionspaare, XOR-Operationen): kein Zeitvergleich.")


def nim_rechne(k, s, start):
    """Die Läufe der Nim-Zelle (k Haufen der Größe 1..s, Zufalls-Seed der Messreihe) für den Start „P“ oder „N“, jetzt gerechnet (Obergrenze 150 000 Knoten
    je Lauf). Die App liest dieselbe Zelle aus dem eingefrorenen Raster; tests/test_claims.py rechnet Zellen neu und vergleicht."""
    inst = I.nim_zelle(k, s, 5)
    return [M.nim_lauf(h) for h in inst[start]]


def e3_nim_zelle(k, s, start):
    """Die Läufe der Nim-Zelle (k, s) aus dem eingefrorenen Raster (s nur auf dem Raster 3, 7, 11, 15, 23)."""
    for zelle in lade_eingefroren()["nim_raster"]:
        if zelle["k"] == k and zelle["s"] == s:
            return zelle[start]
    raise KeyError((k, s))


def nim_zusammenfassung(runs, k, s):
    z = {"laeufe": len(runs), "k": k, "s": s, "zustaende": M.nim_zustaende(k, s)}
    for m in ("baum", "geordnet", "sortiert"):
        z[m] = M.fasse([r[m] for r in runs], C.NIM_BUDGET) if runs else None
    return z


def _nim_satz(name, f):
    if f["im_budget"] == f["laeufe"]:
        return f"{name} im Median {fmt_int(f['median'])} Knoten"
    if f["im_budget"] == 0:
        return f"{name}: alle {f['laeufe']} Läufe über dem Budget"
    return f"{name}: {f['laeufe'] - f['im_budget']} von {f['laeufe']} Läufen über dem Budget, die übrigen im Median {fmt_int(f['median'])} Knoten"


def verdict_nim(start, z):
    """Verdikt der Nim-Gegenprobe: Tabelle auf geordneten und auf sortierten Tupeln gegen die Grundy-Rechnung (Zählformeln: nim-summe-demo)."""
    k, s, zu = z["k"], z["s"], z["zustaende"]
    kopf = f"Nim, {k} Haufen der Größe 1 bis {s}, Start {start[0]}, Budget {fmt_int(C.NIM_BUDGET)} Knoten, Median über {z['laeufe']} Stellungen"
    if z["laeufe"] == 0:
        return "info", f"{kopf}: in dieser Zelle gibt es keine Stellung dieser Klasse."
    teile = [_nim_satz("Baum ohne Tabelle", z["baum"]), _nim_satz(f"Tabelle auf geordneten Tupeln ({fmt_int(zu['geordnet'])} Zustände)", z["geordnet"]),
             _nim_satz(f"Tabelle auf sortierten Tupeln ({fmt_int(zu['sortiert'])} Zustände)", z["sortiert"])]
    xor_text = "1 XOR-Operation" if zu["xor_ops"] == 1 else f"{zu['xor_ops']} XOR-Operationen"
    return "info", f"{kopf}: {'; '.join(teile)}. Grundy-Rechnung: {xor_text}, {zu['mex_aufrufe']} mex-Einträge (Haufen 0 bis {s}). Einheiten verschieden, kein Zeitvergleich."


@lru_cache(maxsize=1)
def alphabeta_familie():
    """Alpha-Beta mit Fenster (−1, +1) gegen Suche F auf einer festen kleinen Familie: (gleich viele Instanzen, alle Instanzen). Rein zur Kontrolle des Hinweises."""
    inst = [(n,) for n in (3, 5, 8, 12, 16, 20)] + [(n, n) for n in (3, 4, 5, 8, 12)] + [(2, 5, 9), (3, 7, 20), (4, 6, 10), (5, 10, 15)]
    gleich = 0
    for st in inst:
        a = S.suche_f(st, S.kinder_kayles_natuerlich)
        b = S.suche_alphabeta(st, S.kinder_kayles_natuerlich)
        gleich += 1 if (a.gewinnt, a.knoten, a.treffer, a.kinder) == (b.gewinnt, b.knoten, b.treffer, b.kinder) else 0
    return gleich, len(inst)


# ---------------------------------------------------------------------------------------------------------------- E4 Falle: „Die Suche wird unbrauchbar“
def e4_zeilen():
    return sorted(lade_eingefroren()["kayles_reihe"], key=lambda r: r["n"])


def e4_grenze(rows, methode, budget):
    """(letzter gemessener Punkt im Budget, erster gemessener Punkt darüber oder None). Die Reihenfolge der Punkte ist aufsteigend in n; ein Punkt ohne Messung beendet die Suche."""
    letzter = None
    for r in sorted(rows, key=lambda r: r["n"]):
        e = r[methode]
        if e is None:
            break
        if M.im_budget(e, budget):
            letzter = r["n"]
        else:
            return letzter, r["n"]
    return letzter, None


def e4_zustandsquotienten():
    """Knoten ÷ Zustände der Suche F auf den Zellen des Rasters mit T = 24 und 32 (je Zelle Median der Quotienten über die Instanzen): (min, max, Zahl der Zellen)
    für die natürliche und die Mitte-zuerst-Ordnung."""
    out = {"nat": [], "mitte": []}
    for zelle in lade_eingefroren()["kayles_raster"]:
        if zelle["T"] in (24, 32):
            for kl in ("P", "N"):
                if zelle[kl]:
                    out["nat"].append(_quotient(zelle[kl], "nat"))
                    out["mitte"].append(_quotient(zelle[kl], "mitte"))
    return {m: (min(v), max(v), len(v)) for m, v in out.items()}


def _grenz_satz(name, letzter, erster):
    if letzter is None:
        return f"{name} schon beim ersten gemessenen Punkt (n = {erster}) nicht mehr" if erster is not None else f"{name} nicht gemessen"
    if erster is None:
        return f"{name} bis n = {letzter} (letzter gemessener Punkt)"
    return f"{name} bis n = {letzter}, bei n = {erster} nicht mehr"


def verdict_e4(rows, budget, quot):
    """Verdikt der Falle: bis wohin reicht Suche F im Budget, und wo bricht die rohe Suche ab (Einzelreihe, Start N, nur die gemessenen Punkte)."""
    nat = e4_grenze(rows, "nat", budget)
    mitte = e4_grenze(rows, "mitte", budget)
    baum = e4_grenze(rows, "baum", budget)
    maske = e4_grenze(rows, "maske", budget)
    ns = [r["n"] for r in rows]
    satz = (f"Bei Budget {fmt_int(budget)} Knoten reicht Suche F (Einzelreihe, Start N, gemessene Punkte n = {ns[0]} bis {ns[-1]}): "
            f"{_grenz_satz('natürlich', *nat)}; {_grenz_satz('Mitte-zuerst', *mitte)}. ")
    roh = (f"Die rohe Suche bricht früher ab: Baum ohne Tabelle {_grenz_satz('', *baum).strip()}, Tabelle auf Bitmaske {_grenz_satz('', *maske).strip()}. ")
    qn, qm = quot["nat"], quot["mitte"]
    halb = (f"Knoten ÷ Zustände auf den {qn[2]} Raster-Zellen mit T = 24 und 32 (Summen aus 1 bis 4 Reihen): natürlich {fmt_dez(qn[0], 2)} bis {fmt_dez(qn[1], 2)}, "
            f"Mitte-zuerst {fmt_dez(qm[0], 2)} bis {fmt_dez(qm[1], 2)}: die Tabelle auf der Multimenge nutzt schon die Aufteilung in Reihen, öffnet aber (besonders in der natürlichen Ordnung) noch viele der Zustände.")
    if nat[1] is None and mitte[1] is None:
        art = "success"
        satz += "Auf allen gemessenen Punkten bleibt Suche F im Budget: die Erwartung „die Suche wird unbrauchbar“ bestätigt sich bei diesem Budget nicht. "
    else:
        art = "warning"
    return art, satz + roh + halb


# ---------------------------------------------------------------------------------------------------------------- E5 Graphenspiele
def nk_graphen_live(n, p, seed, anzahl=C.NK_GRAPHEN):
    """`anzahl` Graphen G(n, p) mit den Zufalls-Seeds seed + 100 000 n + 1000 · round(100 p) + i."""
    basis = seed + 100_000 * n + 1_000 * round(100 * p)
    return M.nk_graphen(n, p, [basis + i for i in range(anzahl)])


def nk_zusammenfassung(graphen):
    """Median über die Graphen: Zustände, Knoten und erzeugte Kinder der Suche F, Komponentenzustände, Optionen; Zahl der Graphen mit Optionen < Kindern."""
    def med(f):
        return M.median_ganz([f(g) for g in graphen])

    z = {
        "graphen": len(graphen),
        "zustaende": med(lambda g: g["zustaende"]),
        "knoten": med(lambda g: g["such"][0]),
        "kinder": med(lambda g: g["such"][2]),
        "komponentenzustaende": med(lambda g: g["komponentenzustaende"]),
        "optionen": med(lambda g: g["optionen"]),
        "optionen_vorn": sum(1 for g in graphen if g["optionen"] < g["such"][2]),
        "komponenten_vorn": sum(1 for g in graphen if g["komponentenzustaende"] < g["such"][0]),
    }
    quot = [g["zustaende"] / g["komponentenzustaende"] for g in graphen if g["komponentenzustaende"]]
    z["quot_zust_komp"] = median(quot) if quot else None
    return z


def verdict_nk(n, p, z):
    """Verdikt Node Kayles: Positionen (Komponentenzustände gegen Knoten der Suche F) und Züge (Optionen gegen erzeugte Kinder) getrennt, damit die Einheit stimmt."""
    kopf = f"Node Kayles, n = {n} Knoten, Kantenwahrscheinlichkeit {fmt_dez(p, 2)}, Median über {z['graphen']} Graphen"
    pos = z["komponentenzustaende"] < z["knoten"]
    zug = z["optionen"] < z["kinder"]
    f1 = z["knoten"] / z["komponentenzustaende"] if z["komponentenzustaende"] else 0
    f2 = z["kinder"] / z["optionen"] if z["optionen"] else 0
    a = f"{fmt_int(z['komponentenzustaende'])} Komponentenzustände gegen {fmt_int(z['knoten'])} Knoten der Suche F"
    b = f"{fmt_int(z['optionen'])} Optionen gegen {fmt_int(z['kinder'])} erzeugte Kinder"
    if pos and zug:
        return "info", f"{kopf}: Zerlegung vorn in beiden Einheiten: {a} ({fmt_dez(f1)}-fach), {b} ({fmt_dez(f2)}-fach); Optionen < Kinder in {z['optionen_vorn']} von {z['graphen']} Graphen."
    if pos:
        return "info", (f"{kopf}: Zerlegung vorn nur in Positionen: {a} ({fmt_dez(f1)}-fach), in Zügen nicht: {b}; "
                        f"Optionen < Kinder in {z['optionen_vorn']} von {z['graphen']} Graphen.")
    if zug:
        return "info", f"{kopf}: Suche vorn in Positionen ({a}), Zerlegung vorn in Zügen ({b}); Optionen < Kinder in {z['optionen_vorn']} von {z['graphen']} Graphen."
    return "info", f"{kopf}: Suche vorn in beiden Einheiten: {a}; {b}; Optionen < Kinder in {z['optionen_vorn']} von {z['graphen']} Graphen."


def geo_reihe(c, n_max, seed, anzahl=C.GEO_GRAPHEN):
    """Geography bei Ausgrad c: die Punkte n = 6, 8, ... bis n_max (und n_max selbst), je `anzahl` zufällige Digraphen, Zufalls-Seeds
    seed + 100 000 n + 1000 · round(10 c) + i. Rückgabe: Liste {n, zustaende_median, knoten_median, ...}."""
    ns = sorted({n for n in range(C.GEO_N_MIN, n_max + 1, 2)} | {n_max})
    zeilen = []
    for n in ns:
        basis = seed + 100_000 * n + 1_000 * round(10 * c)
        gr = [M.geo_lauf(n, c, basis + i) for i in range(anzahl)]
        zust = [g["zustaende"] for g in gr if g["zustaende"] != "ueber"]
        zeilen.append({
            "n": n, "graphen": len(gr), "zustaende": M.median_ganz(zust) if len(zust) == len(gr) else None,
            "knoten": M.median_ganz([g["such"][0] for g in gr if isinstance(g["such"], list)]),
            "erster_gewinnt": sum(1 for g in gr if g["erster_gewinnt"]),
        })
    return zeilen


def geo_wachstum(zeilen):
    """Faktor je zusätzlichem Knoten: (Knoten am letzten Punkt ÷ Knoten am ersten)^(1 ÷ Abstand); None bei einem einzigen Punkt oder Knoten 0."""
    a, b = zeilen[0], zeilen[-1]
    if b["n"] == a["n"] or a["knoten"] <= 0:
        return None
    return (b["knoten"] / a["knoten"]) ** (1.0 / (b["n"] - a["n"]))


def verdict_geo(c, zeilen):
    """Verdikt Geography: Wachstum der Knoten der Suche F je zusätzlichem Knoten; Geography hat keine Spielsumme."""
    a, b = zeilen[0], zeilen[-1]
    f = geo_wachstum(zeilen)
    kopf = f"Geography, zufällige Digraphen mit mittlerem Ausgrad {fmt_dez(c)}, Median über {a['graphen']} Graphen je Punkt"
    if f is None:
        return "info", f"{kopf}: bei n = {b['n']} im Median {fmt_int(b['knoten'])} Knoten der Suche F; mit einem einzigen Punkt gibt es keine Wachstumsaussage. Keine Komponenten, die man einzeln rechnen könnte."
    if f >= 1.3:
        return "info", (f"{kopf}: Knoten der Suche F von {fmt_int(a['knoten'])} (n = {a['n']}) auf {fmt_int(b['knoten'])} (n = {b['n']}), "
                        f"das ist ×{fmt_dez(f, 2)} je zusätzlichem Knoten. Keine Komponenten, die man einzeln rechnen könnte.")
    return "info", (f"{kopf}: Knoten der Suche F von {fmt_int(a['knoten'])} (n = {a['n']}) auf {fmt_int(b['knoten'])} (n = {b['n']}), "
                    f"×{fmt_dez(f, 2)} je zusätzlichem Knoten, also kaum Wachstum in diesem Bereich. Auch hier keine Komponenten, die man einzeln rechnen könnte.")


def nk_eingefroren(n, p, erste=5):
    """Die ersten `erste` Graphen der eingefrorenen Zelle (n, p) (Raster: 5, Nachmessung: 15)."""
    for z in lade_eingefroren()["nodekayles"]:
        if z["n"] == n and abs(z["p"] - p) < 1e-9:
            return z["graphen"][:erste]
    raise KeyError((n, p))


def geo_eingefroren(n, c):
    for z in lade_eingefroren()["geography"]:
        if z["n"] == n and abs(z["c"] - c) < 1e-9:
            return z["graphen"]
    raise KeyError((n, c))


# ---------------------------------------------------------------------------------------------------------------- Tabellen der eingefrorenen Messungen
def zelle_text(f):
    """Eine Zelle der Rastertabelle: Median (kleinster–größter) der Läufe im Budget, dazu „a von b über Budget“."""
    if f is None or f["laeufe"] == 0:
        return "nicht gemessen"
    if f["im_budget"] == 0:
        return f"alle {f['laeufe']} über Budget"
    s = f"{fmt_int(f['median'])} ({fmt_int(f['min'])}–{fmt_int(f['max'])})"
    if f["im_budget"] < f["laeufe"]:
        s += f", {f['laeufe'] - f['im_budget']} von {f['laeufe']} über Budget"
    return s


def kayles_raster_zeilen(budget):
    """Zeilen der Rastertabelle (Kayles-Summen): Zelle (k Reihen, T Pins, Start) mit Median je Methode; Einheit Knoten, Budget `budget`."""
    zeilen = []
    for zelle in lade_eingefroren()["kayles_raster"]:
        for kl in ("P", "N"):
            runs = zelle[kl]
            if not runs:
                continue
            z = e3_zusammenfassung(runs, budget)
            zeilen.append({
                "Reihen k": zelle["k"], "Pins T": zelle["T"], "Start": kl, "Instanzen": len(runs),
                "Baum ohne Tabelle": zelle_text(z["baum"]), "Tabelle auf Bitmaske": zelle_text(z["maske"]),
                "Suche F natürlich": zelle_text(z["nat"]), "Suche F Mitte-zuerst": zelle_text(z["mitte"]),
                "Zustände (Median)": "nicht gezählt" if z["zustaende"] is None else fmt_int(z["zustaende"]),
                "Grundy: Optionspaare (Median)": fmt_int(z["optionspaare"]), "XOR-Operationen": z["xor_ops"],
            })
    return zeilen


def nim_raster_zeilen():
    zeilen = []
    for zelle in lade_eingefroren()["nim_raster"]:
        for kl in ("P", "N"):
            runs = zelle[kl]
            if not runs:
                continue
            z = nim_zusammenfassung(runs, zelle["k"], zelle["s"])
            zeilen.append({
                "Haufen k": zelle["k"], "Größe bis s": zelle["s"], "Start": kl, "Stellungen": len(runs),
                "Baum ohne Tabelle": zelle_text(z["baum"]), "Tabelle auf geordneten Tupeln": zelle_text(z["geordnet"]),
                "Tabelle auf sortierten Tupeln": zelle_text(z["sortiert"]),
                "Zustände geordnet / sortiert": f"{fmt_int(z['zustaende']['geordnet'])} / {fmt_int(z['zustaende']['sortiert'])}",
                "XOR-Operationen": z["zustaende"]["xor_ops"],
            })
    return zeilen


def nk_raster_zeilen(erste=5):
    """Zeilen der Node-Kayles-Tabelle (Median über die ersten `erste` Graphen je Zelle)."""
    zeilen = []
    for zelle in lade_eingefroren()["nodekayles"]:
        z = nk_zusammenfassung(zelle["graphen"][:erste])
        zeilen.append({
            "n": zelle["n"], "p": fmt_dez(zelle["p"], 2), "Graphen": z["graphen"], "Zustände": fmt_int(z["zustaende"]), "Knoten Suche F": fmt_int(z["knoten"]),
            "erzeugte Kinder": fmt_int(z["kinder"]), "Komponentenzustände": fmt_int(z["komponentenzustaende"]), "Optionen": fmt_int(z["optionen"]),
            "Optionen < Kinder": f"{z['optionen_vorn']} von {z['graphen']}", "Zustände ÷ Komponentenzustände": fmt_dez(z["quot_zust_komp"]),
        })
    return zeilen


def geo_raster_zeilen():
    zeilen = []
    for zelle in lade_eingefroren()["geography"]:
        gr = zelle["graphen"]
        zust = [g["zustaende"] for g in gr if g["zustaende"] != "ueber"]
        kn = [g["such"][0] for g in gr if isinstance(g["such"], list)]
        zeilen.append({
            "n": zelle["n"], "Ausgrad c": fmt_dez(zelle["c"]), "Graphen": len(gr),
            "Zustände": ("alle über Budget" if not zust else fmt_int(M.median_ganz(zust)) + ("" if len(zust) == len(gr) else f", {len(gr) - len(zust)} von {len(gr)} über Budget")),
            "Knoten Suche F": "alle über Budget" if not kn else fmt_int(M.median_ganz(kn)) + ("" if len(kn) == len(gr) else f", {len(gr) - len(kn)} von {len(gr)} über Budget"),
        })
    return zeilen
