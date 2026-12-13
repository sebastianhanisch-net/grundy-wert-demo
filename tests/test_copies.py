"""Eigene Kopien gemeinsamer Module (die Demo ist in sich geschlossen): gespeicherter Hash der Quelle, Vergleich mit der Vorlage, bekannte Zufallswerte."""

import hashlib
from pathlib import Path

import pytest

from gru_rng import SplitMix64

ROOT = Path(__file__).resolve().parent.parent
HASHES = {
    "gru_rng.py": "d69b2b2fd67c1234cc0d79249676a662a2189d02803eea7d2edfb04b7a505a3f",
    "modul_frisch.py": "68af7784ee3c1774c48837c5764a4981691c04bd89dad833c2528fae61f68b2f",
}
VORLAGE = ROOT.parent / "sebastianhanisch-website" / "tools" / "templates" / "rng_splitmix64_exact.py"


def _sha(pfad):
    return hashlib.sha256(pfad.read_bytes().replace(b"\r\n", b"\n")).hexdigest()


@pytest.mark.parametrize("name", list(HASHES))
def test_kopie_ist_unveraendert(name):
    assert _sha(ROOT / name) == HASHES[name], f"{name} wurde verändert: Kopien gemeinsamer Module werden nur durch eine neue Kopie ersetzt"


def test_rng_ist_die_vorlage_wenn_sie_da_ist():
    if not VORLAGE.exists():
        pytest.skip("Vorlage nicht im Arbeitsbaum (z. B. in der CI): der gespeicherte Hash prüft die Kopie")
    assert _sha(ROOT / "gru_rng.py") == _sha(VORLAGE)


def test_splitmix64_bekannter_erster_wert():
    # Referenzwert des SplitMix64-Verfahrens (Vigna) für den Zustand 0: 0xE220A8397B1DCDAF
    assert SplitMix64(0).next_u64() == 0xE220A8397B1DCDAF


def test_gleicher_zufalls_seed_gleiche_folge_und_below_bleibt_im_bereich():
    a, b = SplitMix64(20261213), SplitMix64(20261213)
    folge = [a.below(1000) for _ in range(50)]
    assert folge == [b.below(1000) for _ in range(50)]
    assert all(0 <= x < 1000 for x in folge)
    assert SplitMix64(20261213).random() == pytest.approx(0.6037613257583531, abs=0)
    assert [SplitMix64(0).below(100) for _ in range(1)] == [35]
