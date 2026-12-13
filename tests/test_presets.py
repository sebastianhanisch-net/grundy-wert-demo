"""Presets: Vollständigkeit, gültige Werte, Standard-Preset = Standardeinstellungen, jede Konfiguration nur einmal erkennbar; Adresszeile (Permalink)."""

from types import SimpleNamespace

import gru_constants as C
import gru_evaluation as E
import gru_presets as P


def _gueltig(key, value):
    spec = P.SETTING_SPECS[key]
    if spec.options is not None:
        return P._passende_option(spec, value) is not None
    return (spec.lo is None or value >= spec.lo) and (spec.hi is None or value <= spec.hi)


def test_jedes_preset_hat_eine_hilfe_und_nur_bekannte_regler():
    assert set(C.PRESETS) == set(C.PRESET_HELP)
    for name, preset in C.PRESETS.items():
        assert set(preset) <= set(P.SETTING_SPECS), name
        assert C.PRESET_HELP[name]


def test_alle_werte_der_presets_und_die_standardwerte_liegen_in_den_reglergrenzen():
    for name, preset in C.PRESETS.items():
        for key, value in preset.items():
            assert _gueltig(key, value), (name, key, value)
    for key, spec in P.SETTING_SPECS.items():
        assert _gueltig(key, spec.default), key


def test_das_erste_preset_ist_der_standardfall():
    erstes = next(iter(C.PRESETS))
    assert C.PRESETS[erstes] == {}
    assert {k: C.PRESETS[erstes].get(k, s.default) for k, s in P.SETTING_SPECS.items()} == {k: s.default for k, s in P.SETTING_SPECS.items()}


def _voll(preset):
    return {k: preset.get(k, s.default) for k, s in P.SETTING_SPECS.items()}


def test_keine_zwei_presets_setzen_dieselbe_konfiguration():
    # sonst wäre „aktives Preset“ nicht eindeutig
    konfigurationen = [tuple(sorted(_voll(p).items())) for p in C.PRESETS.values()]
    assert len(set(konfigurationen)) == len(konfigurationen)


def test_aktives_preset_ist_zustandslos_und_hebt_bei_jeder_aenderung_auf(monkeypatch):
    for name in C.PRESETS:
        state = _voll(C.PRESETS[name])
        monkeypatch.setattr(P, "st", SimpleNamespace(session_state=dict(state)))
        assert P.aktives_preset() == name
        for key, spec in P.SETTING_SPECS.items():
            geaendert = dict(state)
            alternativen = list(spec.options) if spec.options is not None else [spec.lo, spec.hi]
            geaendert[key] = next(a for a in alternativen if a != state[key])
            monkeypatch.setattr(P, "st", SimpleNamespace(session_state=geaendert))
            assert P.aktives_preset() != name, (name, key)
            monkeypatch.setattr(P, "st", SimpleNamespace(session_state=dict(state)))


def test_apply_preset_setzt_jeden_regler_auch_die_vom_preset_nicht_genannten(monkeypatch):
    state = {k: (s.options[-1] if s.options else s.hi) for k, s in P.SETTING_SPECS.items()}
    monkeypatch.setattr(P, "st", SimpleNamespace(session_state=state))
    P.apply_preset(next(iter(C.PRESETS)))
    assert state == {k: s.default for k, s in P.SETTING_SPECS.items()}
    P.apply_preset("Großes Budget 2 Mio.")
    assert state["budget"] == 2_000_000 and state["e3_T"] == 48 and state["e4_n"] == 60 and state["nk_n"] == C.NK_N_DEFAULT


def test_passende_option_vergleicht_gleitkommazahlen_mit_toleranz():
    spec = P.SETTING_SPECS["nk_p"]
    assert P._passende_option(spec, 0.15) == 0.15
    assert P._passende_option(spec, 0.1 + 0.05) == 0.15
    assert P._passende_option(spec, 0.16) is None
    assert P._passende_option(P.SETTING_SPECS["e1_spiel"], "Go") is None


def test_options_und_bounds():
    assert P.options("budget") == [300_000, 2_000_000]
    assert P.bounds("e3_k") == (1, 4) and P.bounds("e1_n") == (1, 24) and P.bounds("seed") == (0, C.SEED_MAX)
    assert P.options("e3_T") == [12, 16, 20, 24, 32, 40, 48]


def test_der_standard_seed_ist_der_der_messreihen():
    assert C.DEFAULT_SEED == 20261213 and P.SETTING_SPECS["seed"].default == 20261213


# ---------------------------------------------------------------------------------------------------------------- inhaltliche Aussagen der Presets
def test_preset_rand_des_budgets_300000_liegt_wirklich_am_rand():
    rows = E.e4_zeilen()
    assert C.PRESETS["Rand des Budgets 300 000"]["e4_n"] == 52
    assert E.e4_grenze(rows, "nat", 300_000) == (48, 52)          # natürlich: bei n = 52 über dem Budget
    assert E.e4_grenze(rows, "mitte", 300_000)[0] == 52          # Mitte-zuerst: n = 52 gerade noch im Budget
    assert C.PRESETS["Rand des Budgets 300 000"]["e3_T"] == 48 and C.PRESETS["Rand des Budgets 300 000"]["e3_k"] == 4


def test_preset_grosses_budget_haelt_beide_ordnungen_bis_60():
    assert C.PRESETS["Großes Budget 2 Mio."]["e4_n"] == 60 and C.PRESETS["Großes Budget 2 Mio."]["budget"] == 2_000_000
    assert E.e4_grenze(E.e4_zeilen(), "nat", 2_000_000) == (60, None)


def test_preset_reihe_5_hat_den_wert_4_und_das_nim_preset_zeigt_nim(wahrheit):
    assert E.e1_rechne("Kayles", C.PRESETS["Kayles-Reihe 5: der Wert 4"]["e1_n"], wahrheit)["mex"] == 4
    nim = C.PRESETS["Nim-Haufen: die Zerlegung bringt nichts"]
    assert nim["e1_spiel"] == "Nim" and E.e1_rechne("Nim", nim["e1_n"], wahrheit)["mex"] == nim["e1_n"]


def test_dichten_presets_der_node_kayles_unterscheiden_sich_im_verdikt():
    duenn = E.verdict_nk(16, 0.15, E.nk_zusammenfassung(E.nk_graphen_live(16, 0.15, C.DEFAULT_SEED)))[1]
    dicht = E.verdict_nk(16, 0.5, E.nk_zusammenfassung(E.nk_graphen_live(16, 0.5, C.DEFAULT_SEED)))[1]
    assert "Zerlegung vorn in beiden Einheiten" in duenn
    assert "Zerlegung vorn in beiden Einheiten" not in dicht
