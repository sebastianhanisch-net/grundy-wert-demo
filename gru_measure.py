"""Messläufe der Zellen (Kayles-Summen, Einzelreihen, Nim, Node Kayles, Geography). Dieselben Funktionen rechnen live in der App, im Erzeuger
`tools/gru_make_tables.py` (eingefrorene Tabellen `gru_frozen.json`) und in `tests/test_claims.py`.

Ergebnisformat einer Suche: `[knoten, treffer, kinder]` (fertig), `"ueber"` (über der Obergrenze abgebrochen), `None` (nicht gemessen).
Zähleinheiten (nie vermischen): Knoten, Treffer, erzeugte Kinder, Zustände (vollständige Rückwärtsinduktion), Komponentenzustände, Optionspaare,
Optionen, XOR-Operationen. Sekunden kommen nie vor."""

from math import comb
from statistics import median

import gru_core as K
import gru_graph as G
import gru_instanzen as I
import gru_search as S
from gru_rng import SplitMix64

CAP_F = 2_000_000          # Obergrenze der Suche F in den eingefrorenen Messungen (das große der beiden Budgets)
CAP_ROH = 2_000_000        # Obergrenze der rohen Suchen (Baum ohne Tabelle, Tabelle auf Bitmaske)
CAP_NIM = 150_000          # Budget der Nim-Messreihe (Knoten)
CAP_GRAPH = 300_000        # Budget der Graphenspiele (Knoten bzw. Zustände)


def ergebnis(r):
    """`Suche` -> Listenformat der eingefrorenen Messungen."""
    return "ueber" if r.abgebrochen else [r.knoten, r.treffer, r.kinder]


def im_budget(erg, budget):
    """Wahr, wenn die Messung fertig wurde und höchstens `budget` Knoten brauchte (None und „ueber“ zählen nicht)."""
    return isinstance(erg, list) and erg[0] <= budget


def median_ganz(werte):
    """Median, bei gerader Anzahl das Mittel der beiden mittleren Werte, abgerundet (wie in den Messreihen des Plans). Der Wert muss darum keine
    Instanz sein (Standardzelle: Optionspaare 190, 120, 153, 136 geben 144,5, angezeigt 144); README und App nennen das."""
    return int(median(werte))


def fasse(ergebnisse, budget, index=0):
    """Zusammenfassung einer Zelle: Zahl der Läufe, Zahl im Budget, Median und Spanne der Läufe im Budget (Eintrag `index` des Listenformats)."""
    gemessen = [e for e in ergebnisse if e is not None]
    fertig = [e[index] for e in gemessen if isinstance(e, list) and e[0] <= budget]
    return {
        "laeufe": len(gemessen),
        "im_budget": len(fertig),
        "median": median_ganz(fertig) if fertig else None,
        "min": min(fertig) if fertig else None,
        "max": max(fertig) if fertig else None,
    }


# ---------------------------------------------------------------------------------------------------------------- Kayles
def zustaende_kayles(reihen):
    """Zahl der von der Summe aus Kayles-Reihen erreichbaren Multimengen (einschließlich des Starts): Positionen der Rückwärtsinduktion."""
    start = tuple(sorted(r for r in reihen if r > 0))
    gesehen = {start}
    stapel = [start]
    while stapel:
        s = stapel.pop()
        for c in S.kinder_kayles_natuerlich(s):
            if c not in gesehen:
                gesehen.add(c)
                stapel.append(c)
    return len(gesehen)


def kayles_lauf(reihen, grundy, roh=False, zustaende=False, cap_f=CAP_F, cap_roh=CAP_ROH):
    """Eine Kayles-Summe: Suche F in beiden Ordnungen (Obergrenze `cap_f`), optional die rohen Suchen (Baum ohne Tabelle und Tabelle auf Bitmaske,
    Obergrenze `cap_roh`), optional die Zahl der Zustände. Dazu die Zählungen der Grundy-Rechnung (Optionspaare der Reihen 0..max, XOR)."""
    reihen = tuple(sorted(reihen))
    nat = S.suche_f(reihen, S.kinder_kayles_natuerlich, budget_knoten=cap_f)
    mitte = S.suche_f(reihen, S.kinder_kayles_mitte, budget_knoten=cap_f)
    x = K.grundy_xor(reihen, grundy)
    klasse = "P" if x == 0 else "N"
    for r in (nat, mitte):
        if not r.abgebrochen and r.gewinnt != (klasse == "N"):
            raise AssertionError(f"Suche F und Grundy-XOR widersprechen sich bei {reihen}")
    out = {
        "reihen": list(reihen),
        "klasse": klasse,
        "nat": ergebnis(nat),
        "mitte": ergebnis(mitte),
        "maske": None,
        "baum": None,
        "zustaende": zustaende_kayles(reihen) if zustaende else None,
        "optionspaare": K.kayles_optionspaare(max(reihen)),
        "mex_aufrufe": max(reihen) + 1,
        "xor_ops": len(reihen) - 1,
    }
    if roh:
        m = S.suche_f(S.brett(reihen), S.kinder_kayles_maske, None, True, cap_roh)
        b = S.suche_f(S.brett(reihen), S.kinder_kayles_maske, None, False, cap_roh)
        for r in (m, b):
            if not r.abgebrochen and r.gewinnt != (klasse == "N"):
                raise AssertionError(f"rohe Suche und Grundy-XOR widersprechen sich bei {reihen}")
        out["maske"] = ergebnis(m)
        out["baum"] = ergebnis(b)
    return out


def kayles_zelle(k, T, grundy, je_klasse=4, basis=I.BASIS_SEED, roh=False, zustaende=False, cap_f=CAP_F, cap_roh=CAP_ROH, klassen=("P", "N")):
    """Alle Instanzen der Zelle (k, T), getrennt nach Klasse: {"P": [Lauf, ...], "N": [...]}; `klassen` begrenzt, welche Klassen gerechnet werden."""
    inst = I.kayles_zelle(k, T, je_klasse, grundy, basis)
    return {kl: ([kayles_lauf(r, grundy, roh, zustaende, cap_f, cap_roh) for r in liste] if kl in klassen else []) for kl, liste in inst.items()}


def kayles_reihe(n):
    """Einzelreihe aus n Pins (Start N): Suche F in beiden Ordnungen, die rohen Suchen bis zu ihrer Obergrenze, Zustände p(n + 1)."""
    out = {"n": n, "nat": ergebnis(S.suche_f((n,), S.kinder_kayles_natuerlich, budget_knoten=CAP_F)),
           "mitte": ergebnis(S.suche_f((n,), S.kinder_kayles_mitte, budget_knoten=CAP_F))}
    out["maske"] = ergebnis(S.suche_f(S.brett((n,)), S.kinder_kayles_maske, None, True, CAP_ROH)) if n <= 32 else None
    out["baum"] = ergebnis(S.suche_f(S.brett((n,)), S.kinder_kayles_maske, None, False, CAP_ROH)) if n <= 20 else None
    out["zustaende"] = K.partitionen(n + 1)[n + 1]
    out["optionspaare"] = K.kayles_optionspaare(n)
    out["mex_aufrufe"] = n + 1
    return out


# ---------------------------------------------------------------------------------------------------------------- Nim
def nim_lauf(h):
    """Eine Nim-Stellung (Tupel der Haufen): Baum ohne Tabelle, Tabelle auf geordneten Tupeln, Tabelle auf sortierten Tupeln (Budget CAP_NIM)."""
    klasse = "P" if _xor(h) == 0 else "N"
    out = {"haufen": list(h), "klasse": klasse}
    for name, r in (
        ("baum", S.suche_f(h, S.kinder_nim_geordnet, None, False, CAP_NIM)),
        ("geordnet", S.suche_f(h, S.kinder_nim_geordnet, None, True, CAP_NIM)),
        ("sortiert", S.suche_f(tuple(sorted(h)), S.kinder_nim_sortiert, None, True, CAP_NIM)),
    ):
        if not r.abgebrochen and r.gewinnt != (klasse == "N"):
            raise AssertionError(f"Nim: Suche und XOR widersprechen sich bei {h}")
        out[name] = ergebnis(r)
    return out


def _xor(h):
    x = 0
    for e in h:
        x ^= e
    return x


def nim_zelle(k, s, je_klasse=5, basis=I.BASIS_SEED):
    """Alle Instanzen der Zelle (k, s) mit Zählungen: {"P": [Lauf, ...], "N": [...]}; Zustände (s + 1)^k geordnet, C(s + k, k) sortiert."""
    inst = I.nim_zelle(k, s, je_klasse, basis)
    return {kl: [nim_lauf(h) for h in liste] for kl, liste in inst.items()}


def nim_zustaende(k, s):
    return {"geordnet": (s + 1) ** k, "sortiert": comb(s + k, k), "komponenten": k * (s + 1), "xor_ops": k - 1, "mex_aufrufe": s + 1}


# ---------------------------------------------------------------------------------------------------------------- Node Kayles
def nk_lauf(n, p, seed):
    """Ein Graph G(n, p) mit Zufalls-Seed `seed`: Zustände, Suche F (Knoten, Treffer, erzeugte Kinder), Komponentenzustände, Optionen."""
    lst = G.zufallsgraph(n, p, SplitMix64(seed))
    adj, nb = G.nk_graph(lst)
    voll = (1 << n) - 1
    mw = {}
    wahr = G.nk_wahrheit(voll, nb, mw)
    such = S.suche_f(voll, G.nk_kinder_fn(nb), budget_knoten=CAP_GRAPH)
    gr = G.NkGrundy(adj, nb)
    wert = gr.wert(voll)
    if wahr != (wert != 0) or (not such.abgebrochen and such.gewinnt != wahr):
        raise AssertionError(f"Node Kayles: Rückwärtsinduktion, Suche und Grundy-Wert widersprechen sich bei n={n}, p={p}, Zufalls-Seed {seed}")
    return {
        "seed": seed,
        "kanten": sum(len(x) for x in lst),
        "zustaende": len(mw),
        "such": ergebnis(such),
        "komponentenzustaende": len(gr.tabelle),
        "optionen": gr.optionen,
        "komponenten_start": len(G.nk_komponenten(voll, adj)),
        "wert": wert,
        "erster_gewinnt": wahr,
    }


def nk_graphen(n, p, seeds):
    return [nk_lauf(n, p, s) for s in seeds]


# ---------------------------------------------------------------------------------------------------------------- Geography
def geo_lauf(n, c, seed):
    """Ein zufälliger Digraph (Pfeilwahrscheinlichkeit c / (n - 1)), Startknoten 0: Zustände (bis CAP_GRAPH) und Suche F."""
    out = G.zufalls_digraph(n, c, SplitMix64(seed))
    mw = {}
    try:
        wahr = G.geo_wahr(out, 0, 1, mw, CAP_GRAPH)
        zust = len(mw)
    except G.ZuVieleZustaende:
        wahr, zust = None, "ueber"
    such = S.suche_f((0, 1), G.geo_kinder_fn(out), budget_knoten=CAP_GRAPH)
    if wahr is not None and not such.abgebrochen and wahr != such.gewinnt:
        raise AssertionError(f"Geography: Suche und Rückwärtsinduktion widersprechen sich bei n={n}, c={c}, Zufalls-Seed {seed}")
    return {"seed": seed, "zustaende": zust, "such": ergebnis(such), "erster_gewinnt": such.gewinnt, "pfeile": sum(bin(x).count("1") for x in out)}
