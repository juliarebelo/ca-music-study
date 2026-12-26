"""Gera as 4 figuras científicas em 300 dpi a partir dos dados reais em results/."""

from __future__ import annotations

import csv
import math
import sys
from pathlib import Path

ROOT_DIR = Path(__file__).resolve().parent.parent
if str(ROOT_DIR) not in sys.path:
    sys.path.insert(0, str(ROOT_DIR))

try:
    import numpy as np
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    from matplotlib.gridspec import GridSpec
except ImportError as exc:
    raise SystemExit(
        f"Dependência ausente para gerar figuras ({exc}). "
        "Instale com: pip install numpy matplotlib"
    ) from exc

from src.rule110 import simulate_history
from src.sonify import indices_to_midi, map_history

RESULTS_DIR = ROOT_DIR / "results"
FIGURES_DIR = ROOT_DIR / "figures"

# Paleta Okabe-Ito (segura para daltonismo)
COLORS = {
    "rule_250": "#0072B2",       # azul
    "rule_90": "#E69F00",        # laranja
    "rule_30": "#D55E00",        # vermelho-alaranjado
    "rule_110": "#009E73",       # verde-azulado
    "uniform_random": "#666666", # cinza escuro
}

LABELS = {
    "rule_250": "Regra 250",
    "rule_90": "Regra 90",
    "rule_30": "Regra 30",
    "rule_110": "Regra 110",
    "uniform_random": "Uniforme [0,15]",
}

SHORT_LABELS = {
    "rule_250": "R250",
    "rule_90": "R90",
    "rule_30": "R30",
    "rule_110": "R110",
    "uniform_random": "Unif.",
}

GROUP_ORDER = ("rule_250", "rule_90", "rule_30", "rule_110", "uniform_random")


def _configure_style() -> None:
    plt.rcParams.update(
        {
            "font.family": "DejaVu Sans",
            "font.size": 8.5,
            "axes.titlesize": 9.5,
            "axes.titleweight": "bold",
            "axes.labelsize": 8.5,
            "xtick.labelsize": 7.5,
            "ytick.labelsize": 7.5,
            "legend.fontsize": 7.3,
            "axes.spines.top": False,
            "axes.spines.right": False,
            "axes.linewidth": 0.8,
            "figure.facecolor": "white",
            "savefig.facecolor": "white",
            "savefig.dpi": 300,
        }
    )


def _read_csv(path: Path) -> list[dict[str, str]]:
    with open(path, "r", encoding="utf-8") as f:
        return list(csv.DictReader(f))


def _panel_label(ax: plt.Axes, text: str, x: float = -0.14, y: float = 1.07) -> None:
    ax.text(
        x, y, text,
        transform=ax.transAxes,
        fontsize=10.5,
        fontweight="bold",
        va="bottom",
        ha="left",
    )


def make_fig1() -> None:
    """Fig. 1: Diagramas espaço-tempo (seed 0, N=128) + recorte piano-roll (Dó maior)."""
    fig = plt.figure(figsize=(10.2, 5.4))
    gs = GridSpec(2, 4, height_ratios=[1.25, 1.0], hspace=0.45, wspace=0.28)

    rules = (250, 90, 30, 110)
    hist_map: dict[int, list[list[int]]] = {}

    for col, rule in enumerate(rules):
        hist = simulate_history(
            width=128, steps=256, rule=rule, init_mode="random",
            boundary="periodic", seed=0, burn_in=0,
        )
        hist_map[rule] = hist
        ax = fig.add_subplot(gs[0, col])
        ax.imshow(np.asarray(hist), cmap="binary", aspect="auto", interpolation="nearest")
        ax.axhline(128, color="#D55E00", linestyle="--", linewidth=1.0, label="Corte t=128")
        ax.set_title(f"Regra {rule} ({rule:08b}₂)")
        ax.set_xlabel("Célula (i)")
        if col == 0:
            ax.set_ylabel("Tempo (t)")
        else:
            ax.set_yticklabels([])
        ax.set_yticks([0, 64, 128, 192, 255])
        ax.set_xticks([0, 64, 127])
        # Marca a janela central de 15 células (density15)
        ax.axvline(64 - 7, color="#009E73", linestyle=":", linewidth=0.8, alpha=0.85)
        ax.axvline(64 + 7, color="#009E73", linestyle=":", linewidth=0.8, alpha=0.85)
        _panel_label(ax, chr(ord("a") + col), x=-0.12 if col == 0 else -0.05, y=1.05)

    # Painéis inferiores: piano-roll de 64 colcheias (após t=128 para R30/R110; t=0..63 para R90 transiente)
    pr_specs = [
        (30, 128, "Regra 30 (t = 128–191)"),
        (110, 128, "Regra 110 (t = 128–191)"),
    ]
    for idx, (rule, start_t, title) in enumerate(pr_specs):
        seg = hist_map[rule][start_t : start_t + 64]
        ax = fig.add_subplot(gs[1, idx * 2 : idx * 2 + 2])
        midi_w4 = indices_to_midi(map_history(seg, "window4"))
        midi_d15 = indices_to_midi(map_history(seg, "density15"))
        xs = np.arange(len(seg))
        ax.step(xs, midi_w4, where="post", color="#0072B2", linewidth=1.2, label="window4 (4 bits)")
        ax.step(xs, midi_d15, where="post", color="#D55E00", linewidth=1.2, linestyle="-", alpha=0.9, label="density15 (soma 15)")
        ax.set_ylim(58, 88)
        ax.set_yticks([60, 67, 72, 79, 86])
        ax.set_yticklabels(["C4", "G4", "C5", "G5", "D6"])
        ax.set_xlim(0, 63)
        ax.set_xlabel("Colcheia (índice temporal)")
        if idx == 0:
            ax.set_ylabel("Altura MIDI (Dó maior)")
        ax.set_title(f"Piano-roll — {title}")
        ax.grid(axis="y", linestyle=":", alpha=0.4)
        if idx == 0:
            ax.legend(loc="lower right", frameon=True, framealpha=0.9)
        _panel_label(ax, chr(ord("e") + idx), x=-0.09 if idx == 0 else -0.05, y=1.06)

    fig.subplots_adjust(left=0.07, right=0.985, top=0.91, bottom=0.095)
    out = FIGURES_DIR / "fig1_spacetime_and_pianoroll.png"
    fig.savefig(out, dpi=300)
    plt.close(fig)
    print(f"Salvo: {out}")


def make_fig2(metrics_rows: list[dict[str, str]], cache: np.lib.npyio.NpzFile) -> None:
    """Fig. 2: PSD log-log (1/f^β) e distribuições de β em regime estacionário (burn_in=128)."""
    freqs = cache["psd_freqs"]
    fig = plt.figure(figsize=(9.6, 6.2))
    gs = GridSpec(2, 2, hspace=0.40, wspace=0.25)

    mappings = ("window4", "density15")
    map_titles = {
        "window4": "Mapeamento window4 (4 bits centrais)",
        "density15": "Mapeamento density15 (soma 15 células)",
    }

    for col, mapping in enumerate(mappings):
        ax = fig.add_subplot(gs[0, col])
        for g in GROUP_ORDER:
            key = f"psd_{mapping}_{g}"
            if key not in cache.files:
                continue
            mat = cache[key]
            med = np.median(mat, axis=0)
            q25 = np.percentile(mat, 25, axis=0)
            q75 = np.percentile(mat, 75, axis=0)
            mask = (freqs > 0) & (med > 1e-12)
            ax.loglog(freqs[mask], med[mask], color=COLORS[g], linewidth=1.35, label=LABELS[g])
            ax.fill_between(freqs[mask], np.maximum(q25[mask], 1e-12), np.maximum(q75[mask], 1e-12), color=COLORS[g], alpha=0.14)

        # Linhas de referência: β=0 (branco) e β=1 (rosa)
        f_ref = np.array([freqs[0], freqs[-1]])
        ax.loglog(f_ref, np.array([20.0, 20.0]), color="black", linestyle=":", linewidth=0.9, label="Ref. β = 0")
        c_pink = 0.8
        ax.loglog(f_ref, c_pink * (f_ref ** -1.0), color="black", linestyle="--", linewidth=0.9, label="Ref. β = 1 (1/f)")

        ax.set_title(map_titles[mapping])
        ax.set_xlabel("Frequência normalizada (ciclos/passo)")
        if col == 0:
            ax.set_ylabel("PSD mediana (IQR)")
        ax.grid(True, which="both", linestyle=":", alpha=0.35)
        ax.set_ylim(8e-2, 4e3)
        if col == 1:
            ax.legend(loc="upper center", ncol=2, frameon=True, framealpha=0.92, fontsize=6.6)
        _panel_label(ax, chr(ord("a") + col), x=-0.13, y=1.05)

    # Painéis inferiores: boxplots de raw_beta e pontos individuais (burn_in=128)
    rand_rows = [r for r in metrics_rows if r["init_condition"] in ("random", "uniform_baseline")]
    rng = np.random.default_rng(42)

    for col, mapping in enumerate(mappings):
        ax = fig.add_subplot(gs[1, col])
        positions = []
        data_list = []
        labels_list = []
        colors_list = []
        missing_notes = []

        for idx, g in enumerate(GROUP_ORDER):
            vals = [
                float(r["raw_beta"])
                for r in rand_rows
                if r["mapping"] == mapping and r["group"] == g and r["raw_beta"].lower() != "nan"
            ]
            positions.append(idx)
            labels_list.append(f"{SHORT_LABELS[g]}\n(n={len(vals)})")
            colors_list.append(COLORS[g])
            if vals:
                data_list.append(vals)
            else:
                data_list.append([])
                missing_notes.append(idx)

        valid_pos = [p for p, d in zip(positions, data_list) if d]
        valid_data = [d for d in data_list if d]
        valid_cols = [c for c, d in zip(colors_list, data_list) if d]

        bp = ax.boxplot(
            valid_data,
            positions=valid_pos,
            widths=0.55,
            patch_artist=True,
            showfliers=False,
            medianprops={"color": "black", "linewidth": 1.3},
        )
        for patch, c in zip(bp["boxes"], valid_cols):
            patch.set_facecolor(c)
            patch.set_alpha(0.45)
            patch.set_edgecolor(c)

        for p, d, c in zip(valid_pos, valid_data, valid_cols):
            jitter = rng.uniform(-0.14, 0.14, size=len(d))
            ax.scatter(np.full(len(d), p) + jitter, d, s=14, color=c, alpha=0.8, linewidths=0.2, edgecolor="white")

        for idx in missing_notes:
            ax.text(idx, 0.1, "const.\n(n=0)", ha="center", va="bottom", fontsize=6.8, color="#555555")

        ax.axhline(0.0, color="#666666", linestyle=":", linewidth=0.9, label="β = 0 (branco)")
        ax.axhline(1.0, color="black", linestyle="--", linewidth=0.9, label="β = 1 (rosa)")
        ax.set_xticks(positions)
        ax.set_xticklabels(labels_list)
        ax.set_title(f"Inclinação espectral β bruto — {mapping}")
        if col == 0:
            ax.set_ylabel("Expoente β (S(f) ∝ 1/f^β)")
        ax.set_ylim(-1.10, 1.35)
        ax.grid(axis="y", linestyle=":", alpha=0.4)
        if col == 0:
            ax.legend(loc="upper left", frameon=True, framealpha=0.9)
        _panel_label(ax, chr(ord("c") + col), x=-0.13, y=1.05)

    fig.subplots_adjust(left=0.085, right=0.985, top=0.93, bottom=0.105)
    out = FIGURES_DIR / "fig2_spectral_psd.png"
    fig.savefig(out, dpi=300)
    plt.close(fig)
    print(f"Salvo: {out}")


def make_fig3(metrics_rows: list[dict[str, str]], kw_rows: list[dict[str, str]]) -> None:
    """Fig. 3: Métricas de complexidade informacional e intervalos melódicos (burn_in=128)."""
    rand_rows = [r for r in metrics_rows if r["init_condition"] in ("random", "uniform_baseline")]
    kw_map = {(r["mapping"], r["metric"]): float(r["p_value"]) for r in kw_rows}

    panels = [
        ("raw_h1", "H1 bruto (bits)", (0.0, 4.3), 4.0, "máx. = 4 bits"),
        ("raw_h2_cond", "H2 condicional bruto (bits)", (0.0, 4.2), None, None),
        ("raw_zlib_ratio", "Razão de compressão zlib (bruto)", (0.0, 0.72), None, None),
        ("midi_mean_abs_interval", "Intervalo médio |Δ| (semitons)", (-0.5, 13.0), None, None),
        ("midi_stepwise_frac", "Graus conjuntos (1≤|Δ|≤2 st)", (-0.03, 0.55), None, None),
        ("midi_leap_frac", "Saltos grandes (|Δ|≥7 st)", (-0.03, 0.85), None, None),
    ]

    fig, axes = plt.subplots(2, 3, figsize=(11.0, 6.4))
    axes_flat = axes.ravel()
    rng = np.random.default_rng(123)

    offset_w4 = -0.18
    offset_d15 = 0.18
    box_w = 0.30

    for idx, (metric, ylabel, ylim, ref_line, ref_label) in enumerate(panels):
        ax = axes_flat[idx]
        for g_i, g in enumerate(GROUP_ORDER):
            vals_w4 = [float(r[metric]) for r in rand_rows if r["mapping"] == "window4" and r["group"] == g]
            vals_d15 = [float(r[metric]) for r in rand_rows if r["mapping"] == "density15" and r["group"] == g]

            bp1 = ax.boxplot(
                [vals_w4], positions=[g_i + offset_w4], widths=box_w,
                patch_artist=True, showfliers=False,
                medianprops={"color": "black", "linewidth": 1.1},
            )
            bp1["boxes"][0].set_facecolor(COLORS[g])
            bp1["boxes"][0].set_edgecolor(COLORS[g])
            bp1["boxes"][0].set_alpha(0.75)

            bp2 = ax.boxplot(
                [vals_d15], positions=[g_i + offset_d15], widths=box_w,
                patch_artist=True, showfliers=False,
                medianprops={"color": "black", "linewidth": 1.1},
            )
            bp2["boxes"][0].set_facecolor("white")
            bp2["boxes"][0].set_edgecolor(COLORS[g])
            bp2["boxes"][0].set_hatch("///")
            bp2["boxes"][0].set_linewidth(1.0)

            ax.scatter(
                np.full(len(vals_w4), g_i + offset_w4) + rng.uniform(-0.07, 0.07, len(vals_w4)),
                vals_w4, s=7, color=COLORS[g], alpha=0.55, linewidths=0,
            )
            ax.scatter(
                np.full(len(vals_d15), g_i + offset_d15) + rng.uniform(-0.07, 0.07, len(vals_d15)),
                vals_d15, s=7, color=COLORS[g], alpha=0.55, linewidths=0,
            )

        if ref_line is not None:
            ax.axhline(ref_line, color="#555555", linestyle="--", linewidth=0.9, label=ref_label)
            ax.legend(loc="lower right", frameon=False, fontsize=7.0)

        p_w4 = kw_map.get(("window4", metric), float("nan"))
        p_d15 = kw_map.get(("density15", metric), float("nan"))
        p_txt = f"KW p(w4)={p_w4:.1e}, p(d15)={p_d15:.1e}" if not math.isnan(p_w4) else ""
        ax.set_title(ylabel, pad=12)
        if p_txt:
            ax.text(0.5, 1.005, p_txt, transform=ax.transAxes, ha="center", va="bottom", fontsize=6.6, color="#444444")

        ax.set_xticks(range(len(GROUP_ORDER)))
        ax.set_xticklabels([SHORT_LABELS[g] for g in GROUP_ORDER])
        ax.set_ylim(*ylim)
        ax.grid(axis="y", linestyle=":", alpha=0.4)
        _panel_label(ax, chr(ord("a") + idx), x=-0.12, y=1.08)

    # Legenda global para window4 (preenchido) vs density15 (hachurado)
    from matplotlib.patches import Patch
    legend_handles = [
        Patch(facecolor="#444444", edgecolor="#444444", alpha=0.75, label="window4 (4 bits)"),
        Patch(facecolor="white", edgecolor="#444444", hatch="///", label="density15 (soma 15)"),
    ]
    fig.legend(handles=legend_handles, loc="upper center", ncol=2, bbox_to_anchor=(0.5, 0.995), frameon=False, fontsize=8.5)
    fig.subplots_adjust(left=0.065, right=0.985, top=0.89, bottom=0.08, hspace=0.42, wspace=0.25)
    out = FIGURES_DIR / "fig3_complexity_and_intervals.png"
    fig.savefig(out, dpi=300)
    plt.close(fig)
    print(f"Salvo: {out}")


def make_fig4(
    metrics_rows: list[dict[str, str]],
    transient_rows: list[dict[str, str]],
    cache: np.lib.npyio.NpzFile,
) -> None:
    """Fig. 4: Evolução temporal (colapso de R90/R250), efeito de burn-in e espaço H1 vs zlib."""
    fig = plt.figure(figsize=(10.6, 5.8))
    gs = GridSpec(2, 2, hspace=0.42, wspace=0.25)

    # (a) Densidade ao longo do tempo (0..383)
    ax_a = fig.add_subplot(gs[0, 0])
    t_dens = np.arange(cache["density_rule_110"].shape[1])
    for r in (250, 90, 30, 110):
        g = f"rule_{r}"
        mat = cache[f"density_{g}"]
        mean = mat.mean(axis=0)
        std = mat.std(axis=0)
        ax_a.plot(t_dens, mean, color=COLORS[g], linewidth=1.35, label=LABELS[g])
        ax_a.fill_between(t_dens, np.clip(mean - std, 0, 1), np.clip(mean + std, 0, 1), color=COLORS[g], alpha=0.14)
    ax_a.axvline(64, color="#888888", linestyle=":", linewidth=0.9)
    ax_a.axvline(128, color="#D55E00", linestyle="--", linewidth=1.0, label="burn_in = 128")
    ax_a.set_title("Densidade média ± DP (30 seeds, N = 128)")
    ax_a.set_xlabel("Passo temporal (t)")
    ax_a.set_ylabel("Fração de células vivas")
    ax_a.set_xlim(0, 383)
    ax_a.set_ylim(-0.04, 1.05)
    ax_a.grid(axis="y", linestyle=":", alpha=0.4)
    ax_a.legend(loc="center right", frameon=True, framealpha=0.9, fontsize=6.8)
    _panel_label(ax_a, "a", x=-0.12, y=1.06)

    # (b) Atividade ao longo do tempo (0..382)
    ax_b = fig.add_subplot(gs[0, 1])
    t_act = np.arange(1, cache["activity_rule_110"].shape[1] + 1)
    for r in (250, 90, 30, 110):
        g = f"rule_{r}"
        mat = cache[f"activity_{g}"]
        mean = mat.mean(axis=0)
        std = mat.std(axis=0)
        ax_b.plot(t_act, mean, color=COLORS[g], linewidth=1.35, label=LABELS[g])
        ax_b.fill_between(t_act, np.clip(mean - std, 0, 1), np.clip(mean + std, 0, 1), color=COLORS[g], alpha=0.14)
    ax_b.axvline(64, color="#888888", linestyle=":", linewidth=0.9)
    ax_b.axvline(128, color="#D55E00", linestyle="--", linewidth=1.0)
    ax_b.set_title("Atividade média ± DP (células alteradas/passo)")
    ax_b.set_xlabel("Passo temporal (t)")
    ax_b.set_ylabel("Fraç. células alteradas")
    ax_b.set_xlim(0, 383)
    ax_b.set_ylim(-0.03, 0.60)
    ax_b.grid(axis="y", linestyle=":", alpha=0.4)
    _panel_label(ax_b, "b", x=-0.12, y=1.06)

    # (c) Efeito de burn_in (0, 64, 128) em H1 bruto (window4 sólida, density15 tracejada)
    ax_c = fig.add_subplot(gs[1, 0])
    burn_ins = [0, 64, 128]
    for g in GROUP_ORDER:
        for mapping, ls, marker in (("window4", "-", "o"), ("density15", "--", "s")):
            ys = []
            for bi in burn_ins:
                row = next(
                    r for r in transient_rows
                    if int(r["burn_in"]) == bi and r["mapping"] == mapping and r["group"] == g and r["metric"] == "raw_h1"
                )
                ys.append(float(row["mean"]))
            lbl = LABELS[g] if mapping == "window4" else None
            ax_c.plot(burn_ins, ys, linestyle=ls, marker=marker, markersize=4.5, color=COLORS[g], linewidth=1.3, label=lbl)
    ax_c.set_xticks(burn_ins)
    ax_c.set_title("Sensibilidade ao corte de transiente (H1 bruto)")
    ax_c.set_xlabel("burn_in descartado (passos)")
    ax_c.set_ylabel("H1 médio (bits)")
    ax_c.set_ylim(-0.15, 4.35)
    ax_c.grid(axis="y", linestyle=":", alpha=0.4)
    ax_c.text(0.98, 0.36, "Sólida: window4\nTracejada: density15", transform=ax_c.transAxes, ha="right", va="center", fontsize=6.7, color="#333333", bbox={"facecolor": "white", "alpha": 0.85, "edgecolor": "#cccccc", "boxstyle": "round,pad=0.25"})
    _panel_label(ax_c, "c", x=-0.12, y=1.06)

    # (d) Espaço de estado raw_h1 vs raw_zlib_ratio (seeds aleatórias + semente única)
    ax_d = fig.add_subplot(gs[1, 1])
    for g in GROUP_ORDER:
        for mapping, marker, face_alpha in (("window4", "o", 0.7), ("density15", "^", 0.7)):
            sub = [
                r for r in metrics_rows
                if r["init_condition"] in ("random", "uniform_baseline") and r["mapping"] == mapping and r["group"] == g
            ]
            xs = [float(r["raw_h1"]) for r in sub]
            ys = [float(r["raw_zlib_ratio"]) for r in sub]
            ax_d.scatter(xs, ys, s=22, marker=marker, color=COLORS[g], alpha=face_alpha, edgecolors="white", linewidths=0.25)

    # Semente única (marcador estrela grande)
    single_sub = [r for r in metrics_rows if r["init_condition"].startswith("single_") and r["mapping"] == "window4"]
    for r in single_sub:
        g = r["group"]
        ax_d.scatter(
            [float(r["raw_h1"])], [float(r["raw_zlib_ratio"])],
            s=110, marker="*", color=COLORS[g], edgecolors="black", linewidths=0.7, zorder=5,
        )

    ax_d.set_title("Espaço entropia H1 × compressão zlib (burn_in=128)")
    ax_d.set_xlabel("H1 bruto (bits)")
    ax_d.set_ylabel("Razão zlib (bruto)")
    ax_d.set_xlim(-0.15, 4.2)
    ax_d.set_ylim(0.0, 0.70)
    ax_d.grid(True, linestyle=":", alpha=0.4)
    ax_d.text(0.02, 0.91, "○ window4   △ density15   ★ semente única (window4)", transform=ax_d.transAxes, fontsize=6.7, color="#333333")
    _panel_label(ax_d, "d", x=-0.12, y=1.06)

    fig.subplots_adjust(left=0.075, right=0.985, top=0.92, bottom=0.105)
    out = FIGURES_DIR / "fig4_transient_and_mapping_sensitivity.png"
    fig.savefig(out, dpi=300)
    plt.close(fig)
    print(f"Salvo: {out}")


def main() -> None:
    FIGURES_DIR.mkdir(parents=True, exist_ok=True)
    _configure_style()

    metrics_rows = _read_csv(RESULTS_DIR / "metrics.csv")
    transient_rows = _read_csv(RESULTS_DIR / "transient_analysis.csv")
    kw_path = RESULTS_DIR / "kruskal_tests.csv"
    kw_rows = _read_csv(kw_path) if kw_path.exists() else []
    cache = np.load(RESULTS_DIR / "curves_cache.npz")

    make_fig1()
    make_fig2(metrics_rows, cache)
    make_fig3(metrics_rows, kw_rows)
    make_fig4(metrics_rows, transient_rows, cache)


if __name__ == "__main__":
    main()
