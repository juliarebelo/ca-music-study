"""Executa os experimentos principais, análise de transiente, testes estatísticos e geração de áudio."""

from __future__ import annotations

import csv
import math
import random
import statistics
import sys
from pathlib import Path

ROOT_DIR = Path(__file__).resolve().parent.parent
if str(ROOT_DIR) not in sys.path:
    sys.path.insert(0, str(ROOT_DIR))

try:
    import numpy as np
    HAS_NUMPY = True
except ImportError:
    np = None  # type: ignore[assignment]
    HAS_NUMPY = False

from src.metrics import (
    HAS_SCIPY,
    compute_psd,
    compute_sequence_metrics,
    run_group_tests,
)
from src.rule110 import simulate_history
from src.sonify import (
    BPM_DEFAULT,
    indices_to_midi,
    map_history,
    write_midi,
    write_wav_sine,
)

# Parâmetros experimentais fixos e reproduzíveis
WIDTH = 128
STEPS = 256
BOUNDARY = "periodic"
PRIMARY_BURN_IN = 128
BURN_IN_GRID = (0, 64, 128)
N_SEEDS = 30
SEEDS = list(range(N_SEEDS))
RULES = (250, 90, 30, 110)
MAPPINGS = ("window4", "density15")
GROUP_ORDER = ("rule_250", "rule_90", "rule_30", "rule_110", "uniform_random")

SINGLE_SEED_MODE = {
    250: "center",
    90: "center",
    30: "center",
    110: "right",
}

RESULTS_DIR = ROOT_DIR / "results"
AUDIO_DIR = ROOT_DIR / "audio"

TEST_METRICS = (
    "raw_h1",
    "raw_h2_cond",
    "raw_zlib_ratio",
    "raw_beta",
    "raw_mean_abs_interval",
    "raw_stepwise_frac",
    "raw_leap_frac",
    "midi_h1",
    "midi_h2_cond",
    "midi_zlib_ratio",
    "midi_beta",
    "midi_mean_abs_interval",
    "midi_repeat_frac",
    "midi_stepwise_frac",
    "midi_leap_frac",
)


def _uniform_index_sequence(length: int, seed: int) -> list[int]:
    rng = random.Random(10_000 + seed)
    return [rng.randint(0, 15) for _ in range(length)]


def _write_csv(path: Path, rows: list[dict[str, object]]) -> None:
    if not rows:
        return
    path.parent.mkdir(parents=True, exist_ok=True)
    fieldnames = list(rows[0].keys())
    with open(path, "w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=fieldnames)
        writer.writeheader()
        writer.writerows(rows)


def _calc_summary_stats(values: list[float]) -> dict[str, float | int]:
    clean = [v for v in values if not math.isnan(v)]
    if not clean:
        return {
            "n_total": len(values),
            "n_valid": 0,
            "mean": float("nan"),
            "std": float("nan"),
            "median": float("nan"),
            "q25": float("nan"),
            "q75": float("nan"),
            "iqr": float("nan"),
            "min": float("nan"),
            "max": float("nan"),
        }
    clean_sorted = sorted(clean)
    n = len(clean_sorted)
    mean_v = statistics.fmean(clean_sorted)
    std_v = statistics.stdev(clean_sorted) if n > 1 else 0.0
    med_v = statistics.median(clean_sorted)

    def _percentile(p: float) -> float:
        pos = p * (n - 1)
        lo = int(math.floor(pos))
        hi = int(math.ceil(pos))
        if lo == hi:
            return clean_sorted[lo]
        frac = pos - lo
        return clean_sorted[lo] * (1.0 - frac) + clean_sorted[hi] * frac

    q25 = _percentile(0.25)
    q75 = _percentile(0.75)
    return {
        "n_total": len(values),
        "n_valid": n,
        "mean": mean_v,
        "std": std_v,
        "median": med_v,
        "q25": q25,
        "q75": q75,
        "iqr": q75 - q25,
        "min": clean_sorted[0],
        "max": clean_sorted[-1],
    }


def _row_density(row: list[int]) -> float:
    return sum(row) / len(row)


def run_all_experiments() -> None:
    RESULTS_DIR.mkdir(parents=True, exist_ok=True)
    AUDIO_DIR.mkdir(parents=True, exist_ok=True)

    # 1. Pré-computa trajetórias completas (T + max_burn_in = 384 passos) para as 30 seeds
    max_burn_in = max(BURN_IN_GRID)
    total_steps = STEPS + max_burn_in

    density_traces: dict[str, list[list[float]]] = {f"rule_{r}": [] for r in RULES}
    activity_traces: dict[str, list[list[float]]] = {f"rule_{r}": [] for r in RULES}

    primary_rows: list[dict[str, object]] = []
    transient_rows: list[dict[str, object]] = []

    # Acumula PSDs (burn_in=PRIMARY_BURN_IN) para Figura 2
    psd_store: dict[tuple[str, str], list[list[float]]] = {
        (m, g): [] for m in MAPPINGS for g in GROUP_ORDER
    }
    psd_freqs: list[float] | None = None

    print(
        f"Iniciando experimentos: N={WIDTH}, T={STEPS}, contorno={BOUNDARY}, "
        f"burn_in_primario={PRIMARY_BURN_IN}, seeds={N_SEEDS}"
    )

    # 1A. Regras do autômato celular (30 seeds aleatórias)
    midi_backend = None
    wav_backend = None
    for rule in RULES:
        group = f"rule_{rule}"
        for seed in SEEDS:
            full_hist = simulate_history(
                width=WIDTH,
                steps=total_steps,
                rule=rule,
                init_mode="random",
                boundary=BOUNDARY,
                seed=seed,
                burn_in=0,
            )

            dens_t = [_row_density(r) for r in full_hist]
            act_t = [
                sum(a != b for a, b in zip(full_hist[t - 1], full_hist[t])) / WIDTH
                for t in range(1, total_steps)
            ]
            density_traces[group].append(dens_t)
            activity_traces[group].append(act_t)

            for burn_in in BURN_IN_GRID:
                seg = full_hist[burn_in : burn_in + STEPS]
                seg_density = sum(_row_density(r) for r in seg) / STEPS
                seg_activity = (
                    sum(
                        sum(a != b for a, b in zip(seg[t - 1], seg[t])) / WIDTH
                        for t in range(1, STEPS)
                    )
                    / (STEPS - 1)
                )

                for mapping in MAPPINGS:
                    raw_idx = map_history(seg, mapping)
                    midi_notes = indices_to_midi(raw_idx)
                    m = compute_sequence_metrics(raw_idx, midi_notes)

                    record: dict[str, object] = {
                        "group": group,
                        "rule": rule,
                        "init_condition": "random",
                        "seed": seed,
                        "width": WIDTH,
                        "steps": STEPS,
                        "boundary": BOUNDARY,
                        "burn_in": burn_in,
                        "mapping": mapping,
                        "ca_avg_density": seg_density,
                        "ca_avg_activity": seg_activity,
                        **m,
                    }
                    transient_rows.append(record)
                    if burn_in == PRIMARY_BURN_IN:
                        primary_rows.append(record)
                        freqs, power = compute_psd(raw_idx)
                        if freqs and power:
                            if psd_freqs is None:
                                psd_freqs = freqs
                            psd_store[(mapping, group)].append(power)

                        # Salva áudio de exemplo (seed 0) para cada regra e mapeamento
                        if seed == 0:
                            base = AUDIO_DIR / f"{group}_seed0_{mapping}_b{PRIMARY_BURN_IN}"
                            midi_backend = write_midi(midi_notes, base.with_suffix(".mid"), bpm=BPM_DEFAULT)
                            wav_backend = write_wav_sine(midi_notes, base.with_suffix(".wav"), bpm=BPM_DEFAULT)

                    # Exemplos adicionais em burn_in=0 para regras 90 e 250 (capturar transiente)
                    if seed == 0 and burn_in == 0 and rule in (90, 250):
                        base = AUDIO_DIR / f"{group}_seed0_{mapping}_b0_transient"
                        write_midi(midi_notes, base.with_suffix(".mid"), bpm=BPM_DEFAULT)
                        write_wav_sine(midi_notes, base.with_suffix(".wav"), bpm=BPM_DEFAULT)

    # 1B. Controle: ruído uniforme discreto em [0, 15] (30 seeds)
    for seed in SEEDS:
        raw_idx = _uniform_index_sequence(STEPS, seed=seed)
        midi_notes = indices_to_midi(raw_idx)
        m = compute_sequence_metrics(raw_idx, midi_notes)
        freqs, power = compute_psd(raw_idx)
        if freqs and power:
            if psd_freqs is None:
                psd_freqs = freqs

        for mapping in MAPPINGS:
            for burn_in in BURN_IN_GRID:
                rec: dict[str, object] = {
                    "group": "uniform_random",
                    "rule": -1,
                    "init_condition": "uniform_baseline",
                    "seed": seed,
                    "width": WIDTH,
                    "steps": STEPS,
                    "boundary": "na",
                    "burn_in": burn_in,
                    "mapping": mapping,
                    "ca_avg_density": float("nan"),
                    "ca_avg_activity": float("nan"),
                    **m,
                }
                transient_rows.append(rec)
                if burn_in == PRIMARY_BURN_IN:
                    primary_rows.append(rec)
                    if power:
                        psd_store[(mapping, "uniform_random")].append(power)

        if seed == 0:
            base = AUDIO_DIR / "uniform_random_seed0_c_major"
            write_midi(midi_notes, base.with_suffix(".mid"), bpm=BPM_DEFAULT)
            write_wav_sine(midi_notes, base.with_suffix(".wav"), bpm=BPM_DEFAULT)

    # 1C. Condições iniciais clássicas de semente única (right para 110; center para 250, 90, 30)
    single_seed_rows: list[dict[str, object]] = []
    for rule in RULES:
        group = f"rule_{rule}"
        init_mode = SINGLE_SEED_MODE[rule]
        full_hist = simulate_history(
            width=WIDTH,
            steps=total_steps,
            rule=rule,
            init_mode=init_mode,
            boundary=BOUNDARY,
            seed=None,
            burn_in=0,
        )
        for burn_in in (0, PRIMARY_BURN_IN):
            seg = full_hist[burn_in : burn_in + STEPS]
            seg_density = sum(_row_density(r) for r in seg) / STEPS
            seg_activity = (
                sum(
                    sum(a != b for a, b in zip(seg[t - 1], seg[t])) / WIDTH
                    for t in range(1, STEPS)
                )
                / (STEPS - 1)
            )
            for mapping in MAPPINGS:
                raw_idx = map_history(seg, mapping)
                midi_notes = indices_to_midi(raw_idx)
                m = compute_sequence_metrics(raw_idx, midi_notes)
                rec = {
                    "group": group,
                    "rule": rule,
                    "init_condition": f"single_{init_mode}",
                    "seed": -1,
                    "width": WIDTH,
                    "steps": STEPS,
                    "boundary": BOUNDARY,
                    "burn_in": burn_in,
                    "mapping": mapping,
                    "ca_avg_density": seg_density,
                    "ca_avg_activity": seg_activity,
                    **m,
                }
                single_seed_rows.append(rec)
                if burn_in == PRIMARY_BURN_IN:
                    primary_rows.append(rec)

                # Áudio de semente única (burn_in=0 para preservar o cone inicial dos slides)
                if burn_in == 0 and rule in (30, 90, 110):
                    base = AUDIO_DIR / f"{group}_single_{init_mode}_{mapping}_b0"
                    write_midi(midi_notes, base.with_suffix(".mid"), bpm=BPM_DEFAULT)
                    write_wav_sine(midi_notes, base.with_suffix(".wav"), bpm=BPM_DEFAULT)

    # 2. Salva CSVs principais
    _write_csv(RESULTS_DIR / "metrics.csv", primary_rows)
    _write_csv(RESULTS_DIR / "single_seed_metrics.csv", single_seed_rows)

    # 3. Resumo descritivo (burn_in primário, apenas seeds aleatórias + uniforme)
    summary_rows: list[dict[str, object]] = []
    rand_primary = [r for r in primary_rows if r["init_condition"] in ("random", "uniform_baseline")]
    for mapping in MAPPINGS:
        for group in GROUP_ORDER:
            sub = [r for r in rand_primary if r["mapping"] == mapping and r["group"] == group]
            for metric in TEST_METRICS:
                vals = [float(r[metric]) for r in sub]
                st = _calc_summary_stats(vals)
                summary_rows.append(
                    {
                        "mapping": mapping,
                        "group": group,
                        "metric": metric,
                        **st,
                    }
                )
    _write_csv(RESULTS_DIR / "summary.csv", summary_rows)

    # 4. Resumo da análise de transiente (burn_in = 0, 64, 128)
    transient_summary_rows: list[dict[str, object]] = []
    for burn_in in BURN_IN_GRID:
        for mapping in MAPPINGS:
            for group in GROUP_ORDER:
                sub = [
                    r
                    for r in transient_rows
                    if r["burn_in"] == burn_in and r["mapping"] == mapping and r["group"] == group
                ]
                for metric in ("ca_avg_density", "ca_avg_activity", "raw_h1", "raw_h2_cond", "raw_zlib_ratio", "raw_beta", "midi_stepwise_frac"):
                    vals = [float(r[metric]) for r in sub]
                    st = _calc_summary_stats(vals)
                    transient_summary_rows.append(
                        {
                            "burn_in": burn_in,
                            "mapping": mapping,
                            "group": group,
                            "metric": metric,
                            "n_valid": st["n_valid"],
                            "mean": st["mean"],
                            "std": st["std"],
                            "median": st["median"],
                            "iqr": st["iqr"],
                        }
                    )
    _write_csv(RESULTS_DIR / "transient_analysis.csv", transient_summary_rows)

    # 5. Testes estatísticos inferenciais: Kruskal-Wallis + Mann-Whitney U (Holm e Bonferroni)
    kruskal_rows: list[dict[str, object]] = []
    mw_rows: list[dict[str, object]] = []
    for mapping in MAPPINGS:
        for metric in TEST_METRICS:
            grp_data = {
                g: [
                    float(r[metric])
                    for r in rand_primary
                    if r["mapping"] == mapping and r["group"] == g
                ]
                for g in GROUP_ORDER
            }
            res = run_group_tests(grp_data, metric_name=metric)
            if res["available"] and res["kruskal"] is not None:
                kruskal_rows.append({"mapping": mapping, **res["kruskal"]})
                for pair in res["pairwise"]:
                    mw_rows.append({"mapping": mapping, **pair})

    if HAS_SCIPY:
        _write_csv(RESULTS_DIR / "kruskal_tests.csv", kruskal_rows)
        _write_csv(RESULTS_DIR / "mannwhitney_tests.csv", mw_rows)
    else:
        print("AVISO: scipy não instalado — testes Kruskal-Wallis/Mann-Whitney pulados.")
        print("Para executar os testes estatísticos: pip install scipy")

    # 6. Salva curvas PSD e trajetórias de densidade/atividade para plot_figures.py
    if HAS_NUMPY and psd_freqs is not None:
        save_dict: dict[str, object] = {"psd_freqs": np.asarray(psd_freqs, dtype=np.float64)}
        for m in MAPPINGS:
            for g in GROUP_ORDER:
                curves = psd_store[(m, g)]
                if curves:
                    save_dict[f"psd_{m}_{g}"] = np.asarray(curves, dtype=np.float64)
        for r in RULES:
            g = f"rule_{r}"
            save_dict[f"density_{g}"] = np.asarray(density_traces[g], dtype=np.float64)
            save_dict[f"activity_{g}"] = np.asarray(activity_traces[g], dtype=np.float64)
        np.savez_compressed(RESULTS_DIR / "curves_cache.npz", **save_dict)

    print(
        f"Concluído! metrics.csv={len(primary_rows)} linhas | "
        f"summary.csv={len(summary_rows)} | transient={len(transient_summary_rows)} | "
        f"kruskal={len(kruskal_rows)} | mannwhitney={len(mw_rows)}"
    )
    print(f"Backends de áudio: MIDI={midi_backend} | WAV={wav_backend}")


if __name__ == "__main__":
    run_all_experiments()
