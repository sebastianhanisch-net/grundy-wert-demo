"""Instanzen der Messreihen: Zerlegungen einer Pinzahl T in k Kayles-Reihen und Nim-Haufen-Tupel, je Klasse (P oder N) nach dem Grundy-XOR gewählt.

Alles Zufällige kommt aus SplitMix64 (gru_rng) mit dem Zufalls-Seed `basis + Zellenzahl`: gleiche Zufalls-Seeds geben auf jeder Plattform dieselben Instanzen.
Die Klasse einer Instanz wird nach dem Grundy-XOR (Kayles) bzw. dem XOR der Haufen (Nim) gewählt; die Suche prüft sie danach gegen die Rückwärtsinduktion
(tests/test_claims.py, tools/gru_make_tables.py), das XOR ist hier nur ein Auswahlwerkzeug und nie der Beleg."""

from gru_rng import SplitMix64

BASIS_SEED = 20261213
MAX_VERSUCHE_KAYLES = 600
MAX_VERSUCHE_NIM = 400


def kayles_instanzen(k, T, rng, je_klasse, grundy):
    """Bis zu `je_klasse` verschiedene Zerlegungen von T Pins in k Reihen (sortierte Tupel) je Klasse. Rückgabe {"P": [...], "N": [...]}.
    k = 1: nur die Reihe (T,) (immer N für T >= 1). `grundy`: Grundy-Werte der Einzelreihen (Liste, mindestens bis T)."""
    gefunden = {"P": [], "N": []}
    gesehen = set()
    for _ in range(MAX_VERSUCHE_KAYLES):
        if k == 1:
            reihen = (T,)
        else:
            schnitte = set()
            while len(schnitte) < k - 1:
                schnitte.add(1 + rng.below(T - 1))
            sl = sorted(schnitte)
            reihen = tuple(b - a for a, b in zip([0] + sl, sl + [T]))
        key = tuple(sorted(reihen))
        if key in gesehen:
            continue
        x = 0
        for r in key:
            x ^= grundy[r]
        kl = "P" if x == 0 else "N"
        if len(gefunden[kl]) < je_klasse:
            gesehen.add(key)
            gefunden[kl].append(key)
        if k == 1 or all(len(v) >= je_klasse for v in gefunden.values()):
            break
    return gefunden


def kayles_zelle(k, T, je_klasse, grundy, basis=BASIS_SEED):
    """Die Instanzen der Zelle (k, T) mit dem Zufalls-Seed basis + 100 k + T."""
    return kayles_instanzen(k, T, SplitMix64(basis + 100 * k + T), je_klasse, grundy)


def nim_instanzen(k, s, rng, je_klasse):
    """Bis zu `je_klasse` verschiedene Nim-Stellungen aus k Haufen der Größen 1..s (Reihenfolge der Haufen wie gezogen), je Klasse."""
    gefunden = {"P": [], "N": []}
    gesehen = set()
    for _ in range(MAX_VERSUCHE_NIM):
        h = tuple(1 + rng.below(s) for _ in range(k))
        key = tuple(sorted(h))
        if key in gesehen:
            continue
        x = 0
        for e in h:
            x ^= e
        kl = "P" if x == 0 else "N"
        if len(gefunden[kl]) < je_klasse:
            gesehen.add(key)
            gefunden[kl].append(h)
        if all(len(v) >= je_klasse for v in gefunden.values()):
            break
    return gefunden


def nim_zelle(k, s, je_klasse, basis=BASIS_SEED):
    """Die Instanzen der Zelle (k, s) mit dem Zufalls-Seed basis + 1000 k + s."""
    return nim_instanzen(k, s, SplitMix64(basis + 1000 * k + s), je_klasse)
