"""Testes unitários e de compatibilidade de CLI para o projeto."""

from __future__ import annotations

import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT_DIR = Path(__file__).resolve().parent.parent
if str(ROOT_DIR) not in sys.path:
    sys.path.insert(0, str(ROOT_DIR))

from src.metrics import (
    bonferroni,
    conditional_entropy_h2,
    holm_bonferroni,
    interval_metrics,
    shannon_entropy_h1,
    spectral_slope_beta,
    zlib_compression_ratio,
)
from src.rule110 import init_state, simulate_history, step_rule
from src.sonify import (
    C_MAJOR_16_MIDI,
    indices_to_midi,
    map_density15,
    map_window4,
    write_midi,
    write_wav_sine,
)


class TestRule110AndCLI(unittest.TestCase):
    def test_init_state_modes(self) -> None:
        r = init_state(16, mode="right")
        self.assertEqual(sum(r), 1)
        self.assertEqual(r[-1], 1)

        c = init_state(16, mode="center")
        self.assertEqual(sum(c), 1)
        self.assertEqual(c[8], 1)

        rnd1 = init_state(32, mode="random", seed=7)
        rnd2 = init_state(32, mode="random", seed=7)
        self.assertEqual(rnd1, rnd2)
        self.assertTrue(set(rnd1).issubset({0, 1}))

    def test_step_rule_known_cases(self) -> None:
        # Regra 90 com 1 célula central -> dois vizinhos acesos
        s = init_state(9, mode="center")
        nxt = step_rule(s, rule=90, boundary="fixed")
        self.assertEqual(nxt, [0, 0, 0, 1, 0, 1, 0, 0, 0])

        # Regra 110 = 01101110_2 (bits 7..0): zero apenas em 111, 100 e 000
        expected_110 = {
            (1, 1, 1): 0,
            (1, 1, 0): 1,
            (1, 0, 1): 1,
            (1, 0, 0): 0,
            (0, 1, 1): 1,
            (0, 1, 0): 1,
            (0, 0, 1): 1,
            (0, 0, 0): 0,
        }
        for pattern, out in expected_110.items():
            self.assertEqual(step_rule(list(pattern), rule=110, boundary="fixed")[1], out)

    def test_rule90_periodic_power_of_two_collapses(self) -> None:
        hist = simulate_history(width=128, steps=128, rule=90, init_mode="random", boundary="periodic", seed=0, burn_in=64)
        self.assertTrue(all(sum(row) == 0 for row in hist))

    def test_rule250_random_saturates(self) -> None:
        hist = simulate_history(width=128, steps=64, rule=250, init_mode="random", boundary="periodic", seed=0, burn_in=128)
        self.assertTrue(all(sum(row) == 128 for row in hist))

    def test_cli_backward_compatibility(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            pbm = Path(tmp) / "test.pbm"
            proc = subprocess.run(
                [
                    sys.executable,
                    str(ROOT_DIR / "src" / "rule110.py"),
                    "--width", "32",
                    "--steps", "16",
                    "--rule", "110",
                    "--init", "right",
                    "--boundary", "fixed",
                    "--out", str(pbm),
                ],
                capture_output=True,
                text=True,
                check=True,
            )
            self.assertIn("Regra 110", proc.stdout)
            self.assertTrue(pbm.exists())
            header = pbm.read_text(encoding="utf-8").splitlines()[:2]
            self.assertEqual(header, ["P1", "32 16"])


class TestSonifyAndMetrics(unittest.TestCase):
    def test_mappings_range_and_bijection(self) -> None:
        self.assertEqual(len(C_MAJOR_16_MIDI), 16)
        self.assertEqual(len(set(C_MAJOR_16_MIDI)), 16)
        hist = simulate_history(width=128, steps=32, rule=30, init_mode="random", boundary="periodic", seed=1)
        w4 = map_window4(hist)
        d15 = map_density15(hist)
        self.assertTrue(all(0 <= v <= 15 for v in w4))
        self.assertTrue(all(0 <= v <= 15 for v in d15))
        self.assertEqual(len(indices_to_midi(w4)), 32)

    def test_audio_writers(self) -> None:
        notes = indices_to_midi([0, 4, 7, 15])
        with tempfile.TemporaryDirectory() as tmp:
            mid = Path(tmp) / "t.mid"
            wav = Path(tmp) / "t.wav"
            write_midi(notes, mid, bpm=120)
            write_wav_sine(notes, wav, bpm=120)
            self.assertEqual(mid.read_bytes()[:4], b"MThd")
            self.assertEqual(wav.read_bytes()[:4], b"RIFF")

    def test_metrics_sanity(self) -> None:
        const_seq = [15] * 256
        self.assertAlmostEqual(shannon_entropy_h1(const_seq), 0.0)
        self.assertAlmostEqual(conditional_entropy_h2(const_seq), 0.0)
        beta_c, _ = spectral_slope_beta(const_seq)
        self.assertTrue(beta_c != beta_c)  # NaN
        self.assertEqual(interval_metrics(const_seq, is_midi=True)["repeat_frac"], 1.0)
        self.assertLess(zlib_compression_ratio(const_seq), 0.1)

        # Holm e Bonferroni
        ps = [0.001, 0.02, 0.04]
        self.assertEqual(holm_bonferroni(ps), [0.003, 0.04, 0.04])
        self.assertEqual(bonferroni(ps), [0.003, 0.06, 0.12])


if __name__ == "__main__":
    unittest.main()
