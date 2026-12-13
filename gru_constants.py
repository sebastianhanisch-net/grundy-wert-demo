"""Konstanten: Regler-Grenzen, feste Annahmen, Farben und Presets.

Komplexität am Regler-Maximum (Playbook 1c): E1 Kayles/Nim n <= 24 mit Haufen bis n + 2 (Rückwärtsinduktion über alle Multimengen: p(25) = 1958 Positionen mal
höchstens 27 Haufen); E2 324 Kontexte; E3 Kayles bis T = 40 live (4 Instanzen mal 2 Ordnungen, bis rund 10^5 Knoten je Lauf), T = 48 nur aus dem
eingefrorenen Raster; Nim bis k = 6, s = 23 (Obergrenze 150 000 Knoten je Lauf); E4 und das Raster eingefroren; E5 Node Kayles n <= 16 (2^16 Restmengen),
Geography n <= 14 (Zustände bis rund 10^5)."""

DEFAULT_SEED = 20261213
SEED_MAX = 999_999_999

# E1 Wert aus der Definition
E1_SPIELE = ("Kayles", "Nim")
E1_N_MIN, E1_N_MAX, E1_N_DEFAULT = 1, 24, 6
E1_H_KAYLES = 8            # Kayles: geprüft werden die Nim-Haufen h = 0..8 (der größte Kayles-Wert bis n = 24 ist 7)

# E2 Gleichwertig, nicht gleich
E2_N_MIN, E2_N_MAX, E2_N_DEFAULT = 0, 10, 6
E2_KONTEXTE = ("nur Nim-Haufen (36 Kontexte)", "mit einer Kayles-Reihe dazu (324 Kontexte)")
E2_H_GEGENPROBE = 8        # Gegenprobe: Nim-Haufen h' = 0..8
E2_NIM_BIS = 7             # Kontexte: bis zu zwei Nim-Haufen der Größe 1..7
E2_KAYLES_BIS = 8          # und höchstens eine Kayles-Reihe der Länge 1..8

# Budget (Knoten der Suche F)
BUDGETS = (300_000, 2_000_000)
DEFAULT_BUDGET = 300_000

# E3 Zerlegen gegen durchsuchen
E3_K_MIN, E3_K_MAX, E3_K_DEFAULT = 1, 4, 4
E3_T_WERTE = (12, 16, 20, 24, 32, 40, 48)
E3_T_DEFAULT = 32
E3_T_LIVE_MAX = 40
E3_STARTS = ("P (der Beginner verliert)", "N (der Beginner gewinnt)")
NIM_K_MIN, NIM_K_MAX, NIM_K_DEFAULT = 2, 6, 4
NIM_S_WERTE = (3, 7, 11, 15, 23)
NIM_S_DEFAULT = 15
NIM_BUDGET = 150_000

# E4 Falle: „Die Suche wird unbrauchbar“
E4_N_WERTE = (4, 8, 12, 16, 20, 24, 28, 32, 40, 44, 48, 52, 56, 60)
E4_N_DEFAULT = 52

# E5 Graphenspiele
NK_N_MIN, NK_N_MAX, NK_N_DEFAULT = 8, 16, 14
NK_P_WERTE = (0.10, 0.15, 0.20, 0.25, 0.30, 0.35, 0.40, 0.50, 0.60)
NK_P_DEFAULT = 0.30
NK_GRAPHEN = 5
GEO_N_MIN, GEO_N_MAX, GEO_N_DEFAULT = 6, 14, 10
GEO_C_WERTE = (1.5, 2.5, 4.0, 6.0)
GEO_C_DEFAULT = 4.0
GEO_GRAPHEN = 5

COLOR_NAT = "#2F6B65"
COLOR_MITTE = "#4c78a8"
COLOR_MASKE = "#e08a3c"
COLOR_BAUM = "#b04a4a"
COLOR_GRUNDY = "#6b4c9a"
COLOR_GRAU = "rgba(150,150,150,0.55)"

# Presets: jeder setzt jeden Regler (fehlende Einträge = Standardwert, siehe gru_presets.apply_preset)
PRESETS = {
    "Standardfall: Kayles-Summe, Start P": {},
    "Kayles-Reihe 5: der Wert 4": {"e1_n": 5, "e2_n": 5},
    "Nim-Haufen: die Zerlegung bringt nichts": {"e1_spiel": "Nim", "e1_n": 7, "e2_n": 3},
    "Rand des Budgets 300 000": {"e3_T": 48, "e3_k": 4, "budget": 300_000, "e4_n": 52},
    "Großes Budget 2 Mio.": {"e3_T": 48, "e3_k": 4, "budget": 2_000_000, "e4_n": 60},
    "Node Kayles, dünner Graph": {"nk_n": 16, "nk_p": 0.15},
    "Node Kayles, dichter Graph": {"nk_n": 16, "nk_p": 0.50},
    "Geography: keine Summe": {"geo_n": 12, "geo_c": 6.0},
}
PRESET_HELP = {
    "Standardfall: Kayles-Summe, Start P": "Alle Regler auf Standard: vier Kayles-Reihen mit 32 Pins, Start P, Budget 300 000 Knoten, Node Kayles und Geography mit den Standardgraphen.",
    "Kayles-Reihe 5: der Wert 4": "Experiment 1 und 2 mit der Reihe aus fünf Pins: ihr Grundy-Wert ist 4, nicht 5.",
    "Nim-Haufen: die Zerlegung bringt nichts": "Experiment 1 mit einem Nim-Haufen: sein Wert ist seine Größe, der Fall ohne Effekt der Zerlegung.",
    "Rand des Budgets 300 000": "Vier Reihen mit 48 Pins und die Einzelreihe aus 52 Pins bei 300 000 Knoten: die natürliche Ordnung der Suche F ist an der Grenze.",
    "Großes Budget 2 Mio.": "Dieselben Fälle bei 2 000 000 Knoten, Einzelreihe aus 60 Pins: beide Ordnungen bleiben im Budget.",
    "Node Kayles, dünner Graph": "Node Kayles auf 16 Knoten mit Kantenwahrscheinlichkeit 0,15: wenige Kanten, viele Komponenten.",
    "Node Kayles, dichter Graph": "Node Kayles auf 16 Knoten mit Kantenwahrscheinlichkeit 0,5: dichter Graph, die Suche braucht wenig.",
    "Geography: keine Summe": "Geography auf 12 Knoten mit mittlerem Ausgrad 6: die Marke gehört beiden Seiten, es gibt keine Komponenten.",
}
