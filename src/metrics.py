"""Métricas de complexidade, estrutura espectral (1/f^β), intervalos e testes estatísticos."""

from __future__ import annotations

import itertools
import math
import zlib
from collections import Counter
from typing import Sequence

try:
    import numpy as np
    HAS_NUMPY = True
except ImportError:
    np = None  # type: ignore[assignment]
    HAS_NUMPY = False

try:
    from scipy import stats as scipy_stats
    HAS_SCIPY = True
except ImportError:
    scipy_stats = None  # type: ignore[assignment]
    HAS_SCIPY = False


def shannon_entropy_h1(seq: Sequence[int]) -> float:
    """Entropia de Shannon de 1ª ordem H1 (bits) da distribuição empírica de símbolos."""
    n = len(seq)
    if n == 0:
        return 0.0
    counts = Counter(seq)
    h = 0.0
    for c in counts.values():
        p = c / n
        if p > 0.0:
            h -= p * math.log2(p)
    return h


def conditional_entropy_h2(seq: Sequence[int]) -> float:
    """Entropia condicional de 2ª ordem H2 = H(X_t | X_{t-1}) = H(X_{t-1}, X_t) - H(X_{t-1})."""
    if len(seq) < 2:
        return 0.0
    bigrams = list(zip(seq[:-1], seq[1:]))
    prev_symbols = seq[:-1]
    h_joint = shannon_entropy_h1(bigrams)  # type: ignore[arg-type]
    h_prev = shannon_entropy_h1(prev_symbols)
    return max(0.0, h_joint - h_prev)


def zlib_compression_ratio(seq: Sequence[int]) -> float:
    """Razão entre tamanho comprimido (zlib nível 9) e tamanho bruto em bytes (1 byte/símbolo)."""
    if not seq:
        return 0.0
    raw = bytes(int(x) for x in seq)
    compressed = zlib.compress(raw, level=9)
    return len(compressed) / len(raw)


def _ols_slope_r2(xs: Sequence[float], ys: Sequence[float]) -> tuple[float, float]:
    """Regressão linear simples em Python puro -> (slope, r2)."""
    n = len(xs)
    if n < 2:
        return float("nan"), float("nan")
    mx = sum(xs) / n
    my = sum(ys) / n
    sxx = sum((x - mx) ** 2 for x in xs)
    syy = sum((y - my) ** 2 for y in ys)
    sxy = sum((x - mx) * (y - my) for x, y in zip(xs, ys))
    if sxx == 0.0:
        return float("nan"), float("nan")
    slope = sxy / sxx
    r2 = (sxy * sxy) / (sxx * syy) if syy > 0.0 else float("nan")
    return slope, r2


def compute_psd(seq: Sequence[int]) -> tuple[list[float], list[float]]:
    """Calcula periodograma FFT unilateral após remoção da média (exclui DC k=0)."""
    n = len(seq)
    if n < 4:
        return [], []
    if HAS_NUMPY:
        arr = np.asarray(seq, dtype=np.float64)
        arr = arr - arr.mean()
        if np.allclose(arr, 0.0):
            return [], []
        fft_vals = np.fft.rfft(arr)
        power = (np.abs(fft_vals) ** 2) / n
        freqs = np.fft.rfftfreq(n, d=1.0)
        return freqs[1:].tolist(), power[1:].tolist()

    mean_val = sum(seq) / n
    centered = [x - mean_val for x in seq]
    if all(abs(x) < 1e-12 for x in centered):
        return [], []
    k_max = n // 2
    freqs_list: list[float] = []
    power_list: list[float] = []
    for k in range(1, k_max + 1):
        re = 0.0
        im = 0.0
        angle_step = -2.0 * math.pi * k / n
        for t, val in enumerate(centered):
            ang = angle_step * t
            re += val * math.cos(ang)
            im += val * math.sin(ang)
        freqs_list.append(k / n)
        power_list.append((re * re + im * im) / n)
    return freqs_list, power_list


def spectral_slope_beta(seq: Sequence[int], min_power: float = 1e-12) -> tuple[float, float]:
    """Estima β na lei S(f) ∝ 1/f^β via regressão log10-log10 do periodograma FFT.

    Retorna (beta, r2). Sequências constantes ou degeneradas retornam (nan, nan).
    """
    freqs, power = compute_psd(seq)
    if len(freqs) < 2:
        return float("nan"), float("nan")
    xs: list[float] = []
    ys: list[float] = []
    for f, p in zip(freqs, power):
        if f > 0.0 and p > min_power:
            xs.append(math.log10(f))
            ys.append(math.log10(p))
    if len(xs) < 2:
        return float("nan"), float("nan")
    slope, r2 = _ols_slope_r2(xs, ys)
    return -slope, r2


def interval_metrics(seq: Sequence[int], is_midi: bool = False) -> dict[str, float]:
    """Calcula estatísticas dos intervalos absolutos |x_t - x_{t-1}|.

    Para MIDI (semitons):
      - stepwise_frac: 1 <= |Δ| <= 2 (movimento por grau conjunto, exclui repetição Δ=0)
      - leap_frac: |Δ| >= 7 (salto >= quinta justa)
    Para índice bruto [0, 15] (passos de índice):
      - stepwise_frac: |Δ| == 1 (grau adjacente)
      - leap_frac: |Δ| >= 4 (salto >= 4 graus)
    """
    if len(seq) < 2:
        return {
            "mean_abs_interval": 0.0,
            "repeat_frac": 0.0,
            "stepwise_frac": 0.0,
            "leap_frac": 0.0,
        }
    diffs = [abs(b - a) for a, b in zip(seq[:-1], seq[1:])]
    m = len(diffs)
    step_max = 2 if is_midi else 1
    leap_min = 7 if is_midi else 4
    return {
        "mean_abs_interval": sum(diffs) / m,
        "repeat_frac": sum(1 for d in diffs if d == 0) / m,
        "stepwise_frac": sum(1 for d in diffs if 1 <= d <= step_max) / m,
        "leap_frac": sum(1 for d in diffs if d >= leap_min) / m,
    }


def compute_sequence_metrics(
    raw_indices: Sequence[int],
    midi_notes: Sequence[int],
) -> dict[str, float]:
    """Calcula conjunto completo de métricas no índice bruto [0,15] e na altura MIDI."""
    beta_raw, r2_raw = spectral_slope_beta(raw_indices)
    beta_midi, r2_midi = spectral_slope_beta(midi_notes)

    int_raw = interval_metrics(raw_indices, is_midi=False)
    int_midi = interval_metrics(midi_notes, is_midi=True)

    return {
        "n_steps": float(len(raw_indices)),
        "unique_symbols": float(len(set(raw_indices))),
        # Métricas no índice bruto [0, 15]
        "raw_h1": shannon_entropy_h1(raw_indices),
        "raw_h2_cond": conditional_entropy_h2(raw_indices),
        "raw_zlib_ratio": zlib_compression_ratio(raw_indices),
        "raw_beta": beta_raw,
        "raw_beta_r2": r2_raw,
        "raw_mean_abs_interval": int_raw["mean_abs_interval"],
        "raw_repeat_frac": int_raw["repeat_frac"],
        "raw_stepwise_frac": int_raw["stepwise_frac"],
        "raw_leap_frac": int_raw["leap_frac"],
        # Métricas na escala MIDI (Dó maior, C4–D6)
        "midi_h1": shannon_entropy_h1(midi_notes),
        "midi_h2_cond": conditional_entropy_h2(midi_notes),
        "midi_zlib_ratio": zlib_compression_ratio(midi_notes),
        "midi_beta": beta_midi,
        "midi_beta_r2": r2_midi,
        "midi_mean_abs_interval": int_midi["mean_abs_interval"],
        "midi_repeat_frac": int_midi["repeat_frac"],
        "midi_stepwise_frac": int_midi["stepwise_frac"],
        "midi_leap_frac": int_midi["leap_frac"],
    }


def holm_bonferroni(p_values: Sequence[float]) -> list[float]:
    """Correção step-down de Holm-Bonferroni para comparações múltiplas."""
    m = len(p_values)
    if m == 0:
        return []
    indexed = sorted(enumerate(p_values), key=lambda pair: pair[1])
    adjusted = [0.0] * m
    running_max = 0.0
    for rank, (orig_idx, p) in enumerate(indexed):
        factor = m - rank
        val = min(1.0, p * factor)
        running_max = max(running_max, val)
        adjusted[orig_idx] = running_max
    return adjusted


def bonferroni(p_values: Sequence[float]) -> list[float]:
    """Correção de Bonferroni (p_adj = min(1, m * p))."""
    m = len(p_values)
    return [min(1.0, p * m) for p in p_values]


def run_group_tests(
    groups: dict[str, Sequence[float]],
    metric_name: str,
) -> dict[str, object]:
    """Executa Kruskal-Wallis omnibus e Mann-Whitney U par a par (Holm e Bonferroni)."""
    if not HAS_SCIPY:
        return {
            "metric": metric_name,
            "available": False,
            "message": "scipy não instalado; execute: pip install scipy",
            "kruskal": None,
            "pairwise": [],
        }

    # Filtra NaNs preservando grupos válidos
    clean_groups: dict[str, list[float]] = {}
    for name, vals in groups.items():
        valid = [float(v) for v in vals if v is not None and not math.isnan(float(v))]
        if len(valid) > 0:
            clean_groups[name] = valid

    if len(clean_groups) < 2:
        return {
            "metric": metric_name,
            "available": True,
            "kruskal": {"H": float("nan"), "p_value": float("nan"), "k_groups": len(clean_groups)},
            "pairwise": [],
        }

    all_vals = [v for vals in clean_groups.values() for v in vals]
    if len(set(all_vals)) <= 1:
        kw_h, kw_p = 0.0, 1.0
    else:
        kw_res = scipy_stats.kruskal(*clean_groups.values())
        kw_h, kw_p = float(kw_res.statistic), float(kw_res.pvalue)

    pair_records: list[dict[str, object]] = []
    raw_ps: list[float] = []
    group_names = list(clean_groups.keys())

    for g1, g2 in itertools.combinations(group_names, 2):
        v1 = clean_groups[g1]
        v2 = clean_groups[g2]
        if len(set(v1 + v2)) <= 1:
            u_stat, p_val, r_rb = (len(v1) * len(v2)) / 2.0, 1.0, 0.0
        else:
            mw = scipy_stats.mannwhitneyu(v1, v2, alternative="two-sided")
            u_stat = float(mw.statistic)
            p_val = float(mw.pvalue)
            # Correlação rank-biserial (efeito em [-1, 1]; positivo indica g1 > g2)
            r_rb = (2.0 * u_stat) / (len(v1) * len(v2)) - 1.0

        raw_ps.append(p_val)
        pair_records.append(
            {
                "metric": metric_name,
                "group_a": g1,
                "group_b": g2,
                "n_a": len(v1),
                "n_b": len(v2),
                "U": u_stat,
                "rank_biserial_r": r_rb,
                "p_raw": p_val,
            }
        )

    p_holm = holm_bonferroni(raw_ps)
    p_bonf = bonferroni(raw_ps)
    for rec, ph, pb in zip(pair_records, p_holm, p_bonf):
        rec["p_holm"] = ph
        rec["p_bonf"] = pb
        rec["significant_holm_005"] = ph < 0.05
        rec["significant_bonf_005"] = pb < 0.05

    return {
        "metric": metric_name,
        "available": True,
        "kruskal": {
            "metric": metric_name,
            "H": kw_h,
            "p_value": kw_p,
            "k_groups": len(clean_groups),
            "n_total": len(all_vals),
        },
        "pairwise": pair_records,
    }
