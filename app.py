"""Grundy-Wert und Spielsumme: Zerlegen und fair suchen - interaktive Konzept-Demo
Sebastian Hanisch - Operations Research und Machine Learning

Fünf Experimente an Spielsummen (Nim, Kayles, Node Kayles, Geography): der Grundy-Wert aus der Definition, Gleichwertigkeit statt Gleichheit, Zerlegung gegen
faire Suche (in benannten Einheiten und mit Budget), die Falle „die Suche wird unbrauchbar“ und die Graphenspiele. Aufbau nach DEMO-PLAYBOOK §2.

Lauffähig mit: streamlit run app.py
"""

# ruff: noqa: E402  (die Hilfsimporte stehen absichtlich hinter dem ersten Aufruf von modul_frisch)
import modul_frisch

modul_frisch.aktualisieren(__file__)      # vor den Hilfsimporten: nach einem Update neu laden, bevor einzelne Namen importiert werden

import streamlit as st

import gru_constants as C
import gru_core as K
import gru_evaluation as E
import gru_visualization as V
from gru_layout import dunkles_design, kopf_css
from gru_presets import (
    bounds,
    init_session_state_defaults,
    load_permalink_settings,
    options,
    randomize_seed,
    sidebar_presets,
    sync_query_params,
)

modul_frisch.aktualisieren(__file__)      # zweiter Aufruf: Stand der eben erst geladenen Hilfsmodule merken

st.set_page_config(page_title="Grundy-Wert und Spielsumme – Sebastian Hanisch", layout="wide")


@st.cache_resource(show_spinner=False)
def _wahrheit():
    """Eine Rückwärtsinduktions-Tabelle für alle Läufe der Sitzung (reine Zwischenspeicherung der Wahrheit, kein Ergebnis hängt von der Reihenfolge ab)."""
    return K.Wahrheit()


@st.cache_data(show_spinner=False)
def _grundy():
    return K.grundy_tabelle("K", 60)


@st.cache_data(show_spinner=False)
def _e1(spiel, n):
    return E.e1_rechne(spiel, n, _wahrheit())


@st.cache_data(show_spinner="Rechnet alle Kontexte aus der Definition (einige Sekunden) …")
def _e2(n, kontext):
    return E.e2_rechne(n, kontext, _wahrheit())


@st.cache_data(show_spinner="Rechnet bis zu 4 Instanzen mit der Suche F in beiden Ordnungen (bei 40 Pins einige Sekunden) …")
def _e3(k, T, start, seed, budget):
    return E.e3_zelle(k, T, start, seed, budget, _grundy())


@st.cache_data(show_spinner=False)
def _nim(k, s, start):
    return E.e3_nim_zelle(k, s, start)


@st.cache_data(show_spinner=False)
def _nk(n, p, seed):
    return E.nk_graphen_live(n, p, seed)


@st.cache_data(show_spinner="Rechnet Geography auf zufälligen Digraphen (wenige Sekunden) …")
def _geo(c, n, seed):
    return E.geo_reihe(c, n, seed)


def _tabelle(zeilen):
    st.dataframe(zeilen, hide_index=True, width="stretch")


# Fester Kopf: nur der Titel bleibt beim Scrollen oben (Stylesheet in gru_layout.py).
st.html(kopf_css(dunkles_design()))
with st.container(key="kopf"):
    st.title("🧩 Grundy-Wert und Spielsumme: Zerlegen und fair suchen")
st.markdown(
    """
Bei **Summen unabhängiger Teile** (Nim-Haufen, Kayles-Reihen; Normalspiel, unparteiisch, endlich) genügt der **Grundy-Wert** jedes Teils und ein **XOR** über die Teile.
Die Demo zählt, was das gegenüber einer **fairen Suche** spart, in **benannten Einheiten** und mit **Budget**: rohe Suche gegen Zerlegung; eine Tabelle auf der Multimenge nutzt schon die Aufteilung in Reihen, öffnet aber noch viele der Zustände.
Die Spiele sind selbst das Vehikel, alle Instanzen (Zerlegungen, Graphen) sind **erfundene Zufallsdaten** (Zufalls-Seed sichtbar); die Demo berät nicht, sie rechnet Spiele.

Zum Einstieg gibt es den Expander **💬 In einfachen Worten** (ohne Fachwörter). Weiter unten: fünf Experimente (🔬), **🚧 Wo die Annahmen enden** und der Expander **📐 Mathematische Formulierung**.
"""
)

# erklaerseite:einfach:start (erzeugt von tools/set_demo_explainer.py (Website-Repo) aus tools/content/explainers/grundy-wert-erklaert.json, nicht von Hand ändern)
with st.expander("💬 In einfachen Worten"):
    st.markdown(
        """
Mehrere unabhängige Spielteile, etwa Reihen von Kegeln, werden zu einem Spiel zusammengelegt; wer nicht mehr ziehen kann, verliert. Der Satz von Sprague und Grundy sagt: Jeder Teil verhält sich in jeder solchen Summe wie ein einzelner Haufen beim Spiel Nim, und diese Haufengröße ist der Grundy-Wert des Teils. Aus den Werten aller Teile folgt, wer gewinnt, ohne die ganze Summe durchzurechnen. Die Demo stellt dem eine faire Suche gegenüber, die sich schon gesehene Stellungen merkt und beim ersten Gewinnzug abbricht, und zählt beide Wege in ihren eigenen Einheiten. Sie zeigt auch, wo die Suche an ihr Budget stößt und wo die Zerlegung nicht immer vorn liegt. Alle Spiele und Graphen sind erfunden.

[Ausführlich und verständlich erklärt, mit Fachteil](https://sebastianhanisch.net/grundy-wert-erklaert.html)
        """
    )
# erklaerseite:einfach:end

with st.expander("So funktioniert die Grundy-Rechnung", expanded=True):
    st.markdown(
        """
1. **Das Spiel:** Eine Position besteht aus unabhängigen Teilen (Nim-Haufen, Kayles-Reihen). Wer am Zug ist, wählt **einen** Teil und zieht dort; wer nicht mehr ziehen kann, verliert (**Normalspiel**). Eine Position ist **P**, wenn der Spieler am Zug verliert, sonst **N**.
2. **Grundy-Wert eines Teils** (Nim-Wert): das **mex** der Werte seiner Optionen, also die kleinste Zahl ab 0, die unter ihnen fehlt. Ein Nim-Haufen der Größe n hat den Wert n. Eine Kayles-Reihe (ein Pin oder zwei benachbarte Pins entfernen; die Reihe zerfällt in null, eine oder zwei Reihen) hat den Wert 0, 1, 2, 3, 1, 4, 3, 2, 1, 4, 2, 6 für 0 bis 11 Pins.
3. **Die Summe:** Eine Summe ist P genau dann, wenn das **XOR** der Grundy-Werte der Teile 0 ist (Satz von Sprague–Grundy). Ein Teil mit Wert g ist in jeder Summe **gleichwertig** zu einem Nim-Haufen der Größe g, aber nicht derselbe Spielbaum.
4. **Die Wahrheit** in dieser Demo ist nie das mex: Die Aussagen werden gegen eine **Rückwärtsinduktion** ohne mex und ohne XOR geprüft (N, wenn eine Option P ist); bei Nim und Kayles bricht sie beim ersten Gewinnzug ab und besucht nicht alle Positionen, bei Node Kayles und Geography läuft sie über alle erreichbaren Zustände. Der Grundy-Wert eines Teils ist der **eine** Nim-Haufen h, für den „Teil + Haufen h“ eine P-Position ist.
5. **Die faire Suche (Suche F)** ist der Gegner der Zerlegung: Sie bricht beim **ersten Gewinnzug** ab, merkt sich Ergebnisse in einer **Tabelle** auf der sortierten Multimenge der Reihen (gleiche Stellungen zählen einmal) und zieht in einer festen, von der Instanz unabhängigen Reihenfolge ohne Tabelle der Lösung (**natürlich** oder **Mitte-zuerst**; Mitte-zuerst nutzt die Spiegelsymmetrie von Kayles und ist eine Heuristik mit Strukturwissen). Alpha-Beta bringt auf zwei Werten nichts Eigenes (Experiment 3).
6. **Zähleinheiten, nie vermischt:** **Knoten** (aufgeklappte Positionen einer Suche), **Treffer** (aus der Tabelle beantwortet), **erzeugte Kinder** (Züge, die die Suche ansieht), **Zustände** (alle erreichbaren Positionen, die eine vollständige Rückwärtsinduktion besuchen müsste), **Optionspaare** und **XOR-Operationen** (Grundy-Rechnung; die XOR-Operationen zählen das Verknüpfen der Reihenwerte, je Optionspaar kommt beim mex ein weiteres XOR hinzu, mitgezählt in den Optionspaaren). Das **Budget** zählt Knoten. Sekunden sind keine Messgröße.

*Literatur: Satz von Sprague–Grundy (Sprague 1935/36, Grundy 1939); aus der Literatur, Zusammenfassung gelesen, vor Veröffentlichung am Original prüfen.*
        """
    )

st.caption("🔗 Die Adresszeile oben spiegelt Ihre aktuelle Konfiguration wider – einfach kopieren, um ein Szenario zu teilen.")

load_permalink_settings()
init_session_state_defaults()

with st.sidebar:
    sidebar_presets()  # Schnellstart oben, das aktive Preset ist hervorgehoben
    st.header("⚙️ Zufalls-Seed und Budget")
    seed = st.number_input("Zufalls-Seed der Instanzen", *bounds("seed"), key="seed", step=1,
                           help="Bestimmt die Zerlegungen der Kayles-Summen (Experiment 3) und die Graphen (Experiment 5). Der Standard ist der Zufalls-Seed der eingefrorenen Messreihen.")
    st.button("🎲 Neue Instanzen generieren", width="stretch", on_click=randomize_seed)
    budget = st.radio("Budget (Knoten der Suche F)", options("budget"), key="budget", format_func=E.fmt_int,
                      help="Eine Suche, die mehr Knoten braucht, gilt als abgebrochen. Experimente 3 und 4; das Raster wurde mit 300 000 gemessen, die Einzelreihen mit 2 000 000.")
    st.header("1 · Wert aus der Definition")
    e1_spiel = st.radio("Spiel", options("e1_spiel"), key="e1_spiel", horizontal=True)
    e1_n = st.slider("Größe n (Pins bzw. Steine)", *bounds("e1_n"), key="e1_n")
    st.header("2 · Gleichwertig, nicht gleich")
    e2_n = st.slider("Kayles-Reihe A mit n Pins", *bounds("e2_n"), key="e2_n")
    e2_kontext = st.radio("Kontexte X", options("e2_kontext"), key="e2_kontext")
    st.header("3 · Zerlegen gegen durchsuchen")
    st.markdown("**Kayles-Summe**")
    e3_k = st.slider("Zahl der Reihen k", *bounds("e3_k"), key="e3_k")
    e3_T = st.select_slider("Pins insgesamt T", options("e3_T"), key="e3_T", help="Bis 40 Pins wird jetzt gerechnet, 48 Pins stehen nur im eingefrorenen Raster.")
    e3_start = st.radio("Start", options("e3_start"), key="e3_start")
    st.markdown("**Nim-Gegenprobe**")
    nim_k = st.slider("Zahl der Haufen k", *bounds("nim_k"), key="nim_k")
    nim_s = st.select_slider("Haufengröße bis s", options("nim_s"), key="nim_s", help="Die Nim-Messreihe steht auf diesem Raster (eingefroren).")
    nim_start = st.radio("Start", options("nim_start"), key="nim_start")
    st.header("4 · Falle: „Die Suche wird unbrauchbar“")
    e4_n = st.select_slider("Einzelreihe aus n Pins", options("e4_n"), key="e4_n")
    st.header("5 · Graphenspiele")
    st.markdown("**Node Kayles**")
    nk_n = st.slider("Knoten n", *bounds("nk_n"), key="nk_n")
    nk_p = st.select_slider("Kantenwahrscheinlichkeit p", options("nk_p"), key="nk_p", format_func=lambda x: E.fmt_dez(x, 2))
    st.markdown("**Geography**")
    geo_n = st.slider("Knoten n", *bounds("geo_n"), key="geo_n")
    geo_c = st.select_slider("Mittlerer Ausgrad c (Pfeilwahrscheinlichkeit c ÷ (n − 1))", options("geo_c"), key="geo_c", format_func=lambda x: E.fmt_dez(x, 1))

sync_query_params({k: st.session_state[k] for k in (
    "e1_spiel", "e1_n", "e2_n", "e2_kontext", "seed", "budget", "e3_k", "e3_T", "e3_start", "nim_k", "nim_s", "nim_start", "e4_n", "nk_n", "nk_p", "geo_n", "geo_c")})

seed = int(seed)
budget = int(budget)

# --- Experiment 1 --------------------------------------------------------------------------------------------------------------------------

st.markdown("---")
st.subheader("🔬 Experiment 1: Der Grundy-Wert aus der Definition")
st.caption(
    "Gezeigt wird, wie das mex entsteht, und die Probe aus der Definition: Welche Nim-Haufen h machen die Summe „Position + Haufen h“ zu einer P-Position? "
    "Die Probe rechnet eine Rückwärtsinduktion ohne mex und ohne XOR (sie bricht beim ersten Gewinnzug ab)."
)
r1 = _e1(e1_spiel, int(e1_n))
c1, c2 = st.columns([3, 2])
with c1:
    if e1_spiel == "Kayles":
        zeilen = [{"Pins entfernt": z["pins"], "Rest (Reihen)": f"({z['rest'][0]}, {z['rest'][1]})", "Wert der Option (Wert a ⊕ Wert b)": z["wert"]} for z in r1["optionen"]]
    else:
        zeilen = [{"Neue Größe": z["rest"][0], "Wert der Option": z["wert"]} for z in r1["optionen"]]
    if zeilen:
        _tabelle(zeilen)
    else:
        st.info("Die leere Position hat keine Optionen: ihr Wert ist 0 (mex der leeren Menge).")
with c2:
    st.metric("Wert über das mex", r1["mex"])
    st.metric("Haufen h, die die Summe zu P machen", ", ".join(str(h) for h in r1["p_haufen"]) or "keiner",
              help=f"Geprüft wurden die Haufen h = 0 bis {r1['h_max']} ({r1['geprueft']} Haufen).")
st.plotly_chart(V.build_e1(r1), width="stretch", key="e1_chart")
st.caption(f"Jede Säule: Position + Nim-Haufen h (h = 0 bis {r1['h_max']}); P grün, N grau. Normalspiel, der Spieler am Zug beginnt.")
kind, text = E.verdict_e1(r1)
getattr(st, kind)(text)

# --- Experiment 2 --------------------------------------------------------------------------------------------------------------------------

st.markdown("---")
st.subheader("🔬 Experiment 2: Gleichwertig, nicht gleich")
st.caption(
    "Eine Kayles-Reihe A mit Wert g wird in jedem Kontext X (leer, ein oder zwei Nim-Haufen der Größe 1 bis 7, wahlweise dazu eine Kayles-Reihe der Länge 1 bis 8) gegen den Nim-Haufen g ausgetauscht; "
    "verglichen wird der Ausgang (P oder N) jeder Summe, beide aus der Rückwärtsinduktion. Die Gegenprobe tauscht gegen jeden anderen Haufen h′ = 0 bis 8."
)
r2 = _e2(int(e2_n), e2_kontext)
m1, m2, m3, m4 = st.columns(4)
m1.metric("Grundy-Wert g von A", r2["g"])
m2.metric("Kontexte mit gleichem Ausgang", f"{r2['gleich']} von {r2['kontexte']}")
m3.metric("Positionen von A", r2["positionen_reihe"], help="Von der Reihe aus erreichbare Positionen einschließlich der Startposition.")
m4.metric("Positionen des Haufens g", r2["positionen_haufen"])
_tabelle([{"Anderer Haufen h′": h, "Kontexte mit gleichem Ausgang": f"{c} von {r2['kontexte']}", "gleichwertig": "ja" if c == r2["kontexte"] else "nein"}
          for h, c in r2["gegenprobe"].items()])
kind, text = E.verdict_e2(r2)
getattr(st, kind)(text)

# --- Experiment 3 --------------------------------------------------------------------------------------------------------------------------

st.markdown("---")
st.subheader("🔬 Experiment 3 (Kern): Zerlegen gegen durchsuchen")
start_buchstabe = e3_start[0]
st.caption(
    f"Kayles-Summe aus {E.reihen_wort(int(e3_k))} mit zusammen {int(e3_T)} Pins, Start {start_buchstabe}: {'der Beginner verliert' if start_buchstabe == 'P' else 'der Beginner gewinnt'}; Normalspiel. "
    f"Budget: {E.fmt_int(budget)} Knoten. Die Zerlegungen sind erfundene Zufallsdaten (Zufalls-Seed {seed}, bis zu 4 Instanzen je Zelle); "
    "die Klasse P oder N wird nach dem Grundy-XOR gewählt und danach von der Suche bestätigt."
)
e3 = _e3(int(e3_k), int(e3_T), start_buchstabe, seed, budget)
runs, quelle = e3["runs"], e3["quelle"]
z3 = E.e3_zusammenfassung(runs, budget, e3["roh"])
st.caption(
    f"Quelle von Suche F und Zuständen: {quelle}" + (f" (Zufalls-Seed {seed})." if quelle == "jetzt gerechnet" else " (aus `gru_frozen.json`; bei 48 Pins rechnet die App nicht selbst).")
    + (" Die rohen Suchen (Baum ohne Tabelle, Tabelle auf Bitmaske) stehen nur im eingefrorenen Raster (Zufalls-Seed 20261213, T bis 24)"
       + ("." if e3["roh_gleich"] else "; sie gehören zu anderen Instanzen als die jetzt gerechneten.") if e3["roh"] is not None else
       " Die rohen Suchen sind für diese Zelle nicht gemessen (nur T bis 24).")
)
if z3["laeufe"]:
    cm = st.columns(4)
    cm[0].metric("Suche F natürlich (Knoten)", "—" if z3["nat"]["median"] is None else E.fmt_int(z3["nat"]["median"]), help="Median der Läufe im Budget.")
    cm[1].metric("Suche F Mitte-zuerst (Knoten)", "—" if z3["mitte"]["median"] is None else E.fmt_int(z3["mitte"]["median"]))
    cm[2].metric("Grundy: Optionspaare", E.fmt_int(z3["optionspaare"]), help="Ungeordnete Optionspaare der Reihen 0 bis zur längsten Reihe, Median über die Instanzen (bei gerader Zahl der Instanzen das Mittel der beiden mittleren Werte, abgerundet; der Wert muss keine Instanz sein).")
    cm[3].metric("Grundy: XOR-Operationen", z3["xor_ops"], help="Zum Verknüpfen der Reihenwerte (k − 1 bei k Reihen); je Optionspaar kommt beim mex ein weiteres XOR hinzu, mitgezählt in den Optionspaaren.")
    cc1, cc2 = st.columns([3, 2])
    with cc1:
        st.plotly_chart(V.build_e3_knoten(z3, budget), width="stretch", key="e3_chart")
    with cc2:
        _tabelle([{"Verfahren": name, "Einheit": "Knoten", "Median (kleinster–größter)": E.zelle_text(z3[key])}
                  for key, name in (("baum", "Baum ohne Tabelle"), ("maske", "Tabelle auf Bitmaske"), ("nat", "Suche F natürlich"), ("mitte", "Suche F Mitte-zuerst"))]
                 + [{"Verfahren": "Alle erreichbaren Positionen (vollständige Rückwärtsinduktion)", "Einheit": "Zustände", "Median (kleinster–größter)": "nicht gezählt" if z3["zustaende"] is None else E.fmt_int(z3["zustaende"])}])
    if z3["nat"]["median"] is not None and z3["quot_nat"] is not None:
        st.caption(
            f"Knoten ÷ Zustände (Median der Quotienten): natürlich {E.fmt_dez(z3['quot_nat'], 2)}, Mitte-zuerst {'—' if z3['quot_mitte'] is None else E.fmt_dez(z3['quot_mitte'], 2)}: "
            "die Tabelle auf der Multimenge nutzt schon die Aufteilung in Reihen, öffnet aber (besonders in der natürlichen Ordnung) noch viele der Zustände."
        )
kind, text = E.verdict_e3(int(e3_k), int(e3_T), e3_start, z3)
getattr(st, kind)(text)
gleich_ab, alle_ab = E.alphabeta_familie()
st.caption(
    f"Alpha-Beta mit Fenster (−1, +1) hat auf den zwei Werten Gewinn und Verlust nichts Eigenes: auf {gleich_ab} von {alle_ab} festen kleinen Kayles-Instanzen "
    "(Reihen bis 20 Pins, natürliche Ordnung) zählt es dieselben Knoten, Treffer und Kinder wie Suche F. Darum gibt es dafür keine eigene Spalte."
)

st.markdown("**Nim-Gegenprobe** (die Zählformeln der Nim-Zustände stehen in `nim-summe-demo`; hier nur die Leiter der Suche auf Nim)")
nim_runs = _nim(int(nim_k), int(nim_s), nim_start[0])
zn = E.nim_zusammenfassung(nim_runs, int(nim_k), int(nim_s))
st.caption(
    f"Nim mit {int(nim_k)} Haufen der Größe 1 bis {int(nim_s)}, Start {nim_start[0]}, Budget {E.fmt_int(C.NIM_BUDGET)} Knoten (festes Budget der Nim-Messreihe, unabhängig vom Budget-Regler), "
    "bis zu 5 Stellungen (erfundene Zufallsdaten). Quelle: eingefrorene Messreihe (Zufalls-Seed 20261213), nicht jetzt gerechnet."
)
if zn["laeufe"]:
    _tabelle([
        {"Verfahren": "Baum ohne Tabelle", "Einheit": "Knoten", "Median (kleinster–größter)": E.zelle_text(zn["baum"])},
        {"Verfahren": "Tabelle auf geordneten Tupeln", "Einheit": "Knoten", "Median (kleinster–größter)": E.zelle_text(zn["geordnet"])},
        {"Verfahren": "Tabelle auf sortierten Tupeln", "Einheit": "Knoten", "Median (kleinster–größter)": E.zelle_text(zn["sortiert"])},
        {"Verfahren": "Zustände geordnet / sortiert", "Einheit": "Zustände", "Median (kleinster–größter)": f"{E.fmt_int(zn['zustaende']['geordnet'])} / {E.fmt_int(zn['zustaende']['sortiert'])}"},
        {"Verfahren": "Grundy-Rechnung", "Einheit": "XOR-Operationen", "Median (kleinster–größter)": str(zn["zustaende"]["xor_ops"])},
    ])
kind, text = E.verdict_nim(nim_start, zn)
getattr(st, kind)(text)

with st.expander("Eingefrorenes Raster: Kayles-Summen und Nim-Stellungen, alle Zellen"):
    st.caption(
        f"Kayles: Zeilen je Zelle (k Reihen, T Pins, Start), Einheit Knoten, Median (kleinster–größter) der Läufe im Budget von {E.fmt_int(budget)} Knoten; bis zu 4 Instanzen je Zelle. "
        "Die rohen Suchen sind nur bis T = 24 gemessen, die Zustände nur bis T = 32. Median bei gerader Instanzzahl: Mittel der beiden mittleren Werte, abgerundet. Erzeugt von `tools/gru_make_tables.py`."
    )
    _tabelle(E.kayles_raster_zeilen(budget))
    st.caption(f"Nim: Einheit Knoten, Budget {E.fmt_int(C.NIM_BUDGET)} Knoten, bis zu 5 Stellungen je Zelle.")
    _tabelle(E.nim_raster_zeilen())

# --- Experiment 4 --------------------------------------------------------------------------------------------------------------------------

st.markdown("---")
st.subheader("🔬 Experiment 4 (Falle): „Die Suche wird unbrauchbar“")
st.caption(
    "Einzelreihe aus n Pins (Kayles, Start N), eingefroren gemessen: Baum ohne Tabelle, Tabelle auf Bitmaske (rohe Bretter), Suche F mit Tabelle auf der Multimenge in beiden "
    "Ordnungen, dazu die Grundy-Rechnung (andere Einheit, eigenes Diagramm). Ob die Suche „unbrauchbar“ wird, hängt am Budget."
)
rows4 = E.e4_zeilen()
quot4 = E.e4_zustandsquotienten()
st.plotly_chart(V.build_e4(rows4, budget), width="stretch", key="e4_chart")
zeile = next(r for r in rows4 if r["n"] == int(e4_n))
def _kn(e):
    return "nicht gemessen" if e is None else ("über der Obergrenze" if e == "ueber" else (E.fmt_int(e[0]) if e[0] <= budget else f"{E.fmt_int(e[0])} (über Budget)"))
_tabelle([
    {"Verfahren (n = " + str(zeile["n"]) + ")": "Baum ohne Tabelle (Bitmaske)", "Einheit": "Knoten", "Wert": _kn(zeile["baum"])},
    {"Verfahren (n = " + str(zeile["n"]) + ")": "Tabelle auf Bitmaske", "Einheit": "Knoten", "Wert": _kn(zeile["maske"])},
    {"Verfahren (n = " + str(zeile["n"]) + ")": "Suche F natürlich", "Einheit": "Knoten", "Wert": _kn(zeile["nat"])},
    {"Verfahren (n = " + str(zeile["n"]) + ")": "Suche F Mitte-zuerst", "Einheit": "Knoten", "Wert": _kn(zeile["mitte"])},
    {"Verfahren (n = " + str(zeile["n"]) + ")": "Zustände der Rückwärtsinduktion p(n + 1)", "Einheit": "Zustände", "Wert": E.fmt_int(zeile["zustaende"])},
    {"Verfahren (n = " + str(zeile["n"]) + ")": "Grundy-Rechnung: Optionspaare der Reihen 0 bis n", "Einheit": "Optionspaare", "Wert": E.fmt_int(zeile["optionspaare"])},
    {"Verfahren (n = " + str(zeile["n"]) + ")": "Grundy-Rechnung: mex-Einträge", "Einheit": "Einträge", "Wert": E.fmt_int(zeile["mex_aufrufe"])},
])
st.plotly_chart(V.build_e4_grundy(rows4), width="stretch", key="e4_grundy_chart")
kind, text = E.verdict_e4(rows4, budget, quot4)
getattr(st, kind)(text)

# --- Experiment 5 --------------------------------------------------------------------------------------------------------------------------

st.markdown("---")
st.subheader("🔬 Experiment 5: Graphenspiele: Node Kayles zerfällt, Geography nicht")
st.caption(
    "**Node Kayles** (Knoten wählen; er und seine Nachbarn werden entfernt) zerfällt in Zusammenhangskomponenten, die eine Spielsumme bilden. "
    "**Geography** (gerichteter Graph, Startknoten 0, die Marke wandert entlang eines Pfeils, kein Knoten zweimal) hat keine Summe: die Marke gehört beiden Seiten. "
    "Alle Graphen sind erfundene Zufallsgraphen (fünf je Zelle, Zufalls-Seed sichtbar in der Seitenleiste); Normalspiel."
)
nk = _nk(int(nk_n), float(nk_p), seed)
znk = E.nk_zusammenfassung(nk)
st.markdown(f"**Node Kayles**, n = {int(nk_n)}, p = {E.fmt_dez(float(nk_p), 2)} (Median über {znk['graphen']} Graphen)")
cn1, cn2 = st.columns(2)
with cn1:
    st.plotly_chart(V.build_nk_positionen(znk), width="stretch", key="nk_pos_chart")
with cn2:
    st.plotly_chart(V.build_nk_zuege(znk), width="stretch", key="nk_zug_chart")
kind, text = E.verdict_nk(int(nk_n), float(nk_p), znk)
getattr(st, kind)(text)

geo = _geo(float(geo_c), int(geo_n), seed)
st.markdown(f"**Geography**, mittlerer Ausgrad c = {E.fmt_dez(float(geo_c), 1)} (Median über {geo[0]['graphen']} Graphen je Punkt, n = {geo[0]['n']} bis {geo[-1]['n']})")
st.plotly_chart(V.build_geo(geo), width="stretch", key="geo_chart")
kind, text = E.verdict_geo(float(geo_c), geo)
getattr(st, kind)(text)

with st.expander("Eingefrorene Zellen: Node Kayles (n bis 22) und Geography (n bis 20)"):
    st.caption(
        "Node Kayles: Median über die ersten 5 Graphen je Zelle (Zufalls-Seed 20261213 + 10000 · Zellennummer + i), Budget 300 000 Knoten. Spalten in zwei Einheiten: Positionen (Zustände, Knoten, Komponentenzustände) "
        "und Züge (erzeugte Kinder, Optionen)."
    )
    _tabelle(E.nk_raster_zeilen())
    st.caption("Geography: je Zelle 5 Graphen, Obergrenze 300 000 Zustände bzw. Knoten.")
    _tabelle(E.geo_raster_zeilen())

st.markdown("---")

# --- Grenzen -------------------------------------------------------------------------------------------------------------------------------

st.subheader("🚧 Wo die Annahmen enden")
st.markdown(
    """
| Annahme | Was passiert, wenn sie verletzt ist | Wer setzt an |
|---|---|---|
| **Normalspiel** (wer nicht ziehen kann, verliert) | Die Regel „XOR 0 ist P“ gilt nur im Normalspiel; in der Misère-Variante (wer nicht ziehen kann, gewinnt) braucht es eine andere Theorie. Hier nicht gemessen. | `misere-demo` |
| **Unparteiisch** (beide Seiten haben dieselben Züge) | Partizane Spiele haben im Allgemeinen keinen Grundy-Wert; dort kommen Zahlen und Temperaturen ins Spiel. | `partizane-spiele-demo` |
| **Endlich, ohne Schleifen** | Für Schleifenspiele braucht man eine andere Theorie. Geography terminiert, weil kein Knoten zweimal besucht wird. | Literatur |
| **Unabhängige Teile** (jeder Zug betrifft genau einen Teil) | Bei Geography gibt es keine Komponenten: die Marke gehört beiden Seiten. Dort gibt es keine Zerlegung in unabhängige Teile; gerechnet werden nur der Zustandsraum und die Suche (Experiment 5, Knoten wachsen mit n beim gemessenen mittleren Ausgrad 6). | in dieser Demo |
| **Zerlegung ist billiger** | Gilt in der gemessenen Einheit und gegen die gemessene Suche: bei Node Kayles hängt es an der Dichte; die Einheit (Positionen gegen Züge) kippt das Ergebnis nur bei einzelnen Graphen und in einer Zelle mit 5 Graphen (Experiment 5). Nicht in jeder Einheit ist die Zerlegung vorn. | in dieser Demo |
| **„Die Suche wird unbrauchbar“** | Hängt am Budget: bei 300 000 Knoten bricht Suche F in der natürlichen Ordnung beim gemessenen Punkt n = 52 ab (n = 48 ist der letzte gemessene Punkt im Budget), bei 2 000 000 Knoten bleiben beide Ordnungen bis n = 60 im Budget (Experiment 4). Gemessen nur Kayles, Einzelreihen bis 60 Pins, Summen bis 48 Pins mit 1 bis 4 Reihen. | in dieser Demo |
| **Eine feste Ordnung der Suche** | Die zwei Ordnungen (natürlich, Mitte-zuerst) unterscheiden sich in den Einzelreihen n = 44 bis 60 um den Faktor 1,7 bis 1,9 (Knoten natürlich ÷ Knoten Mitte-zuerst), auf den Rastersummen liegen die Mediane der Quotienten je Zelle zwischen 1,15 und 2,78. Eine Ordnung mit Tabelle der Lösung wäre kein faires Verfahren und ist nicht gemessen; Mitte-zuerst nutzt die Spiegelsymmetrie (in Einzelreihen gerader Länge ist ihr erstes Kind ein Gewinnzug). | in dieser Demo |
| **Gemessene Instanzen** | Nur zufällige Zerlegungen (bis zu 4 je Zelle), Nim mit Zufallsstellungen, G(n, p) und zufällige Digraphen (5 Graphen je Zelle). Strukturierte Graphen, Kayles mit mehr als 4 Reihen und Summen über 48 Pins sind nicht gemessen. | offen |
| **Rechenzeit** | Es werden nur Zählungen verglichen. Die Zählungen sind verschiedene Einheiten (Knoten, Optionspaare, XOR-Operationen); ein Zeitvergleich ist nicht gemessen. | offen |
| **Komplexität im schlechtesten Fall** | Dass die Frage „gewinnt der Beginner?“ für Node Kayles und für gerichtete Geography auf allgemeinen Graphen PSPACE-vollständig ist (Schaefer 1978; den Härtebeweis für Geography schreiben die Quellen verschieden Schaefer 1978 oder Lichtenstein–Sipser 1980 zu; aus der Literatur, Zusammenfassung gelesen, vor Veröffentlichung am Original prüfen), sagt nichts über zufällige Graphen mit 6 bis 22 Knoten. | Literatur |
"""
)

st.markdown("---")

with st.expander("📐 Mathematische Formulierung"):
    # erklaerseite:lesehilfe:start (erzeugt von tools/set_demo_explainer.py (Website-Repo) aus tools/content/explainers/grundy-wert-erklaert.json, nicht von Hand ändern)
    st.markdown(
        r"""
**Lesehilfe.** Gegeben ist eine endliche Summe $G = G_1 + \dots + G_k$ unabhängiger Teile (jeder Zug betrifft genau einen Teil; Normalspiel, unparteiisch). Gesucht ist, ob die Position $P$ ist (der Spieler am Zug verliert) oder $N$ (er gewinnt).

| Symbol | Bedeutung |
|---|---|
| $G_i$ | ein Teil: Nim-Haufen $\ast n$ oder Kayles-Reihe $K_n$ |
| $\mathrm{opt}(G)$ | Menge der Positionen, die ein Zug aus $G$ erreicht |
| $\mathrm{mex}\,M$ | kleinste ganze Zahl $\ge 0$, die nicht in $M$ liegt |
| $\mathcal{G}(G)$ | Grundy-Wert (Nim-Wert) von $G$ |
| $a \oplus b$ | XOR (Nim-Summe) von $a$ und $b$ |
| $T$, $k$, $n$ | Pins insgesamt, Zahl der Reihen, Pins einer Reihe |

[Schritt für Schritt erklärt, mit Herleitung und Literatur](https://sebastianhanisch.net/grundy-wert-erklaert.html#fachleute)
        """
    )
    # erklaerseite:lesehilfe:end
    st.markdown(
        r"""
**Gegeben und gesucht.** Gegeben ist eine endliche Summe $G = G_1 + \dots + G_k$ unabhängiger Teile (jeder Zug betrifft genau einen Teil; Normalspiel, unparteiisch). Gesucht: ist die Position $P$ (der Spieler am Zug verliert) oder $N$?

| Symbol | Bedeutung |
|---|---|
| $G_i$ | ein Teil: Nim-Haufen $\ast n$ oder Kayles-Reihe $K_n$ |
| $\mathrm{opt}(G)$ | Menge der Positionen, die ein Zug aus $G$ erreicht |
| $\mathrm{mex}\,M$ | kleinste ganze Zahl $\ge 0$, die nicht in $M$ liegt |
| $\mathcal{G}(G)$ | Grundy-Wert (Nim-Wert) von $G$ |
| $a \oplus b$ | XOR (Nim-Summe) von $a$ und $b$ |
| $T$, $k$, $n$ | Pins insgesamt, Zahl der Reihen, Pins einer Reihe |

**Wahrheit (Rückwärtsinduktion, ohne mex und ohne XOR; bei Nim und Kayles mit Abbruch beim ersten Gewinnzug).** Eine Position ist $N$, wenn eine Option $P$ ist; die leere Optionsmenge ist $P$:
$$ \mathrm{Ausgang}(G) = N \iff \exists\, G' \in \mathrm{opt}(G):\ \mathrm{Ausgang}(G') = P. $$

**Grundy-Wert.**
$$ \mathcal{G}(G) = \mathrm{mex}\,\{\, \mathcal{G}(G') : G' \in \mathrm{opt}(G) \,\}, \qquad \mathcal{G}(\ast n) = n. $$

**Kayles-Reihe.** Ein Zug entfernt $j \in \{1, 2\}$ benachbarte Pins; der Rest zerfällt in Reihen der Längen $a$ und $b$ mit $a + b = n - j$ und $0 \le a \le b$:
$$ \mathcal{G}(K_n) = \mathrm{mex}\,\{\, \mathcal{G}(K_a) \oplus \mathcal{G}(K_b) : a + b = n - j,\ j \in \{1, 2\},\ 0 \le a \le b \,\}. $$

**Summe (Sprague–Grundy).**
$$ \mathcal{G}(G_1 + \dots + G_k) = \mathcal{G}(G_1) \oplus \dots \oplus \mathcal{G}(G_k), \qquad G \text{ ist } P \iff \mathcal{G}(G) = 0. $$

**Gleichwertigkeit.** Für jeden Kontext $X$ hat $K_n + X$ denselben Ausgang wie $\ast g + X$ mit $g = \mathcal{G}(K_n)$; der Haufen $\ast g$ ist der **einzige** Haufen $h$ mit $\mathrm{Ausgang}(K_n + \ast h) = P$.

**Zählung der Grundy-Rechnung.** Für die Reihen $0, \dots, n$ gibt es je Länge $m$ und Pinzahl $j$ genau $\lfloor (m - j)/2 \rfloor + 1$ ungeordnete Optionspaare; insgesamt
$$ \sum_{m=1}^{n} \sum_{j \in \{1, 2\},\, j \le m} \left( \left\lfloor \tfrac{m - j}{2} \right\rfloor + 1 \right) = \frac{n(n+1)}{2}. $$
Das Verknüpfen der Werte einer Summe aus $k$ Reihen braucht $k - 1$ XOR-Operationen; je Optionspaar kommt beim mex ein weiteres XOR hinzu (in den Optionspaaren mitgezählt). Die von einer Reihe aus $n$ Pins erreichbaren Multimengen sind die Partitionen von $n + 1$ (Zustände der Rückwärtsinduktion: $p(n+1)$).

**Faire Suche (Suche F).** Rekursion $\mathrm{gewinnt}(s) = \exists\, c \in \mathrm{kinder}(s):\ \lnot\,\mathrm{gewinnt}(c)$ mit Abbruch beim ersten Gewinnzug, Tabelle auf dem Schlüssel „sortierte Multimenge der Reihen“ und fester, von der Instanz unabhängiger Reihenfolge von $\mathrm{kinder}(s)$ ohne Tabelle der Lösung (Mitte-zuerst nutzt die Spiegelsymmetrie von Kayles); gezählt werden Knoten (aufgeklappte Positionen), Treffer und erzeugte Kinder. Das Budget ist eine Obergrenze der Knoten.

**Node Kayles und Geography.** Node Kayles: ein Zug wählt einen Knoten $v$ und entfernt ihn mit allen Nachbarn, $S \mapsto S \setminus N[v]$; die Restmenge zerfällt in Zusammenhangskomponenten, ihr Grundy-Wert ist das XOR der Komponentenwerte. Geography: die Position ist (Marke $v$, besuchte Menge $B$), ein Zug folgt einem Pfeil $v \to w$ mit $w \notin B$; es gibt keine Zerlegung.

**Literatur** (aus der Literatur, Zusammenfassung gelesen, vor Veröffentlichung am Original prüfen): Sprague (1935/36), Tôhoku Math. J. 41; Grundy (1939), Eureka 2; Bouton (1901/02), Annals of Mathematics 3.
        """
    )

st.markdown("---")
st.caption(
    "Diese Demo ist Teil des Portfolios von [Sebastian Hanisch](https://sebastianhanisch.net) – "
    "Operations Research und Machine Learning ([Über mich](https://sebastianhanisch.net/ueber-mich.html)). "
    "Mehr zu den Demos: [Interaktive Demos](https://sebastianhanisch.net/demos.html)."
)
