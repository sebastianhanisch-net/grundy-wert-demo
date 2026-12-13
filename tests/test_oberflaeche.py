"""End-to-end-Test mit Streamlits AppTest: Standardlauf, jedes Preset, jede Ansicht, jeder Regler an seinen Grenzen und in jeder Auswahl.

Prüft, dass kein Python-Fehler auftritt, insbesondere `StreamlitDuplicateElementId` (mehrere st.plotly_chart ohne eindeutiges key=) und
`StreamlitAPIException` bei Reglern mit berechneten Grenzen; dazu die Verdikte im Standardlauf, die Adresszeile (Permalink) und den Aufbau der Seite."""

import os
from pathlib import Path

import pytest
from streamlit.testing.v1 import AppTest

import gru_constants as C
import gru_presets as P

APP_PATH = str(Path(__file__).resolve().parent.parent / "app.py")
TIMEOUT = int(os.environ.get("APPTEST_TIMEOUT", "300"))   # unter Last (parallele Läufe) reichen 180 s nicht immer


def _fresh(**state) -> AppTest:
    at = AppTest.from_file(APP_PATH, default_timeout=TIMEOUT)
    for k, v in state.items():
        at.session_state[k] = v
    at.run(timeout=TIMEOUT)
    assert not at.exception, (state, [str(e.value) for e in at.exception])
    return at


def _verdikte(at):
    return [e.value for art in ("success", "info", "warning", "error") for e in getattr(at, art)]


def test_standardlauf_ohne_ausnahme_mit_allen_fuenf_experimenten_und_sieben_diagrammen():
    at = _fresh()
    ueberschriften = [s.value for s in at.subheader]
    assert [u for u in ueberschriften if u.startswith("🔬 Experiment")] == [
        "🔬 Experiment 1: Der Grundy-Wert aus der Definition",
        "🔬 Experiment 2: Gleichwertig, nicht gleich",
        "🔬 Experiment 3 (Kern): Zerlegen gegen durchsuchen",
        "🔬 Experiment 4 (Falle): „Die Suche wird unbrauchbar“",
        "🔬 Experiment 5: Graphenspiele: Node Kayles zerfällt, Geography nicht",
    ]
    assert "🚧 Wo die Annahmen enden" in ueberschriften
    assert [e.label for e in at.expander][-1] == "📐 Mathematische Formulierung"
    erklaer = [e for e in at.expander if e.label == "So funktioniert die Grundy-Rechnung"]
    assert len(erklaer) == 1 and erklaer[0].proto.expanded
    assert [c.key for c in at.get("plotly_chart")] == ["e1_chart", "e3_chart", "e4_chart", "e4_grundy_chart", "nk_pos_chart", "nk_zug_chart", "geo_chart"]
    assert not at.error


def test_standardlauf_verdikte_nennen_einheit_budget_und_start():
    texte = _verdikte(_fresh())
    gesamt = "\n".join(texte)
    assert "Kayles-Reihe 6 hat den Grundy-Wert 3" in gesamt
    assert "Kayles-Reihe 6 und Nim-Haufen 3: in 324 von 324 Kontexten gleicher Ausgang" in gesamt
    assert "Kayles, 4 Reihen mit zusammen 32 Pins, Start P, Budget 300 000 Knoten" in gesamt
    assert "Nim, 4 Haufen der Größe 1 bis 15, Start P, Budget 150 000 Knoten" in gesamt
    assert "Bei Budget 300 000 Knoten reicht Suche F (Einzelreihe, Start N" in gesamt
    assert "Node Kayles, n = 14 Knoten, Kantenwahrscheinlichkeit 0,30" in gesamt
    assert "Geography, zufällige Digraphen mit mittlerem Ausgrad 4,0" in gesamt
    assert "Spielwert" not in gesamt and "Sekunde" not in gesamt


def test_adresszeile_spiegelt_die_konfiguration_und_wird_wieder_gelesen():
    at = AppTest.from_file(APP_PATH, default_timeout=TIMEOUT)
    at.query_params["e3_k"] = "99"            # über der Grenze: auf 4 begrenzt
    at.query_params["e3_T"] = "13"             # nicht im Raster: ignoriert
    at.query_params["budget"] = "2000000"
    at.query_params["nk_p"] = "0.5"
    at.query_params["e1_spiel"] = "Nim"
    at.run(timeout=TIMEOUT)
    assert not at.exception
    assert at.session_state["e3_k"] == 4 and at.session_state["e3_T"] == C.E3_T_DEFAULT
    assert at.session_state["budget"] == 2_000_000 and at.session_state["nk_p"] == 0.5 and at.session_state["e1_spiel"] == "Nim"
    for key in P.SETTING_SPECS:
        assert key in at.query_params


@pytest.mark.parametrize("name", list(C.PRESETS))
def test_jedes_preset_laeuft_ohne_ausnahme_und_zeigt_alle_verdikte(name):
    at = _fresh()
    at.sidebar.button(key=f"preset_{name}").click().run(timeout=TIMEOUT)
    assert not at.exception, (name, [str(e.value) for e in at.exception])
    assert len(_verdikte(at)) >= 6
    assert not at.error


def test_jeder_knopf_der_seitenleiste_laeuft_ohne_ausnahme():
    labels = [b.label for b in _fresh().sidebar.button]
    assert labels
    for index in range(len(labels)):
        at = _fresh()
        at.sidebar.button[index].click().run(timeout=TIMEOUT)
        assert not at.exception, (labels[index], [str(e.value) for e in at.exception])


def _grenzwerte(spec):
    return list(spec.options) if spec.options is not None else [spec.lo, spec.hi]


@pytest.mark.parametrize("key", list(P.SETTING_SPECS))
def test_jeder_regler_an_seinen_grenzen_und_in_jeder_auswahl(key):
    spec = P.SETTING_SPECS[key]
    for wert in _grenzwerte(spec):
        _fresh(**{key: wert})


def test_regler_der_kern_zelle_alle_kombinationen_ohne_ausnahme():
    for k, T, start in [(1, 12, C.E3_STARTS[0]), (1, 40, C.E3_STARTS[1]), (4, 12, C.E3_STARTS[0]), (4, 40, C.E3_STARTS[1]), (2, 48, C.E3_STARTS[1]), (1, 48, C.E3_STARTS[0])]:
        for budget in C.BUDGETS:
            at = _fresh(e3_k=k, e3_T=T, e3_start=start, budget=budget)
            if k == 1 and start == C.E3_STARTS[0]:
                assert any("nichts zu messen" in v for v in _verdikte(at))


def test_eine_reihe_start_p_zeigt_den_hinweis_und_keine_zahlen():
    at = _fresh(e3_k=1, e3_start=C.E3_STARTS[0])
    assert any("eine P-Stellung mit einer Reihe gibt es nicht" in v for v in _verdikte(at))


def test_nim_start_n_und_p_in_jeder_groesse():
    for k in (C.NIM_K_MIN, C.NIM_K_MAX):
        for s in (C.NIM_S_WERTE[0], C.NIM_S_WERTE[-1]):
            for start in C.E3_STARTS:
                _fresh(nim_k=k, nim_s=s, nim_start=start)

