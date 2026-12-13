"""Permalink (Begrenzen), Presets und Zufalls-Seed-Button (Standardmuster aus dem Demo-Portfolio).

Jeder Regler hat einen Eintrag in SETTING_SPECS (Schlüssel = Schlüssel im Session State = Adressparameter). Ein Preset setzt JEDEN Regler
(fehlender Eintrag = Standardwert); `aktives_preset` ist zustandslos und vergleicht jeden Regler mit dem Preset."""

import math
import random
from dataclasses import dataclass

import streamlit as st

import gru_constants as C


@dataclass(frozen=True)
class SettingSpec:
    caster: type
    default: object
    lo: float | None = None
    hi: float | None = None
    options: tuple | None = None


SETTING_SPECS = {
    "e1_spiel": SettingSpec(str, "Kayles", options=C.E1_SPIELE),
    "e1_n": SettingSpec(int, C.E1_N_DEFAULT, C.E1_N_MIN, C.E1_N_MAX),
    "e2_n": SettingSpec(int, C.E2_N_DEFAULT, C.E2_N_MIN, C.E2_N_MAX),
    "e2_kontext": SettingSpec(str, C.E2_KONTEXTE[1], options=C.E2_KONTEXTE),
    "seed": SettingSpec(int, C.DEFAULT_SEED, 0, C.SEED_MAX),
    "budget": SettingSpec(int, C.DEFAULT_BUDGET, options=C.BUDGETS),
    "e3_k": SettingSpec(int, C.E3_K_DEFAULT, C.E3_K_MIN, C.E3_K_MAX),
    "e3_T": SettingSpec(int, C.E3_T_DEFAULT, options=C.E3_T_WERTE),
    "e3_start": SettingSpec(str, C.E3_STARTS[0], options=C.E3_STARTS),
    "nim_k": SettingSpec(int, C.NIM_K_DEFAULT, C.NIM_K_MIN, C.NIM_K_MAX),
    "nim_s": SettingSpec(int, C.NIM_S_DEFAULT, options=C.NIM_S_WERTE),
    "nim_start": SettingSpec(str, C.E3_STARTS[0], options=C.E3_STARTS),
    "e4_n": SettingSpec(int, C.E4_N_DEFAULT, options=C.E4_N_WERTE),
    "nk_n": SettingSpec(int, C.NK_N_DEFAULT, C.NK_N_MIN, C.NK_N_MAX),
    "nk_p": SettingSpec(float, C.NK_P_DEFAULT, options=C.NK_P_WERTE),
    "geo_n": SettingSpec(int, C.GEO_N_DEFAULT, C.GEO_N_MIN, C.GEO_N_MAX),
    "geo_c": SettingSpec(float, C.GEO_C_DEFAULT, options=C.GEO_C_WERTE),
}


def init_session_state_defaults():
    for state_key, spec in SETTING_SPECS.items():
        if state_key not in st.session_state:
            st.session_state[state_key] = spec.default


def bounds(state_key):
    spec = SETTING_SPECS[state_key]
    return spec.lo, spec.hi


def options(state_key):
    return list(SETTING_SPECS[state_key].options)


def _passende_option(spec, value):
    """Der Eintrag aus `spec.options`, der `value` entspricht (Gleitkommazahlen mit Toleranz), sonst None."""
    for o in spec.options:
        if o == value or (isinstance(o, float) and isinstance(value, float) and math.isclose(o, value, abs_tol=1e-9)):
            return o
    return None


def load_permalink_settings():
    """Einmal je Sitzung: Werte aus der Adresszeile übernehmen, auf die Reglergrenzen begrenzt bzw. nur gültige Auswahlwerte."""
    if "permalink_loaded" in st.session_state:
        return
    qp = st.query_params
    for state_key, spec in SETTING_SPECS.items():
        if state_key in qp:
            try:
                value = spec.caster(qp[state_key])
            except (ValueError, TypeError):
                continue
            if spec.options is not None:
                value = _passende_option(spec, value)
                if value is None:
                    continue
            else:
                if spec.lo is not None:
                    value = max(spec.lo, value)
                if spec.hi is not None:
                    value = min(spec.hi, value)
            st.session_state[state_key] = value
    st.session_state["permalink_loaded"] = True


def sync_query_params(values):
    """`values`: {state_key: aktueller Wert}; die Adresszeile spiegelt die Konfiguration."""
    try:
        for state_key, value in values.items():
            st.query_params[state_key] = str(value)
    except Exception:
        pass


def apply_preset(name):
    """Setzt JEDEN Regler: den Eintrag des Presets oder, wo es nichts sagt, den Standardwert."""
    for state_key, spec in SETTING_SPECS.items():
        st.session_state[state_key] = C.PRESETS[name].get(state_key, spec.default)


def aktives_preset():
    """Name des Presets, dessen Werte GENAU den aktuellen Einstellungen entsprechen, sonst None (zustandslos)."""
    for name, preset in C.PRESETS.items():
        if all(st.session_state.get(state_key, spec.default) == preset.get(state_key, spec.default) for state_key, spec in SETTING_SPECS.items()):
            return name
    return None


def sidebar_presets():
    """Schnellstart oben in der Seitenleiste; das aktive Preset ist hervorgehoben (`type="primary"`)."""
    if not C.PRESETS:
        return
    st.header("🎯 Schnellstart")
    st.caption("Ein Beispielszenario laden:")
    aktiv = aktives_preset()
    for name in C.PRESETS:
        st.button(
            name, width="stretch", on_click=apply_preset, args=(name,), help=C.PRESET_HELP.get(name, ""), key=f"preset_{name}",
            type="primary" if aktiv == name else "secondary",
        )


def randomize_seed():
    st.session_state["seed"] = random.randint(0, C.SEED_MAX)
