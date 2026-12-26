# Autômatos Celulares 1D e Geração Simbólica Musical

Estudo reprodutível comparando as regras elementares **250**, **90**, **30** e **110** contra ruído uniforme discreto em `[0, 15]` sob dois mapeamentos determinísticos sem viés pentatônico (`window4` e `density15` projetados em Dó maior, C4–D6, voz única, 120 BPM, colcheias).

## Instalação explícita

Recomendado (Python 3.10+):

```bash
python3 -m venv .venv
source .venv/bin/activate   # Windows: .venv\Scripts\activate
pip install -r requirements.txt
```

Ou instalação manual das 4 dependências:

```bash
pip install numpy scipy matplotlib mido
```

### Fallbacks embutidos (caso algum pacote falte)
* **`mido` ausente:** `src/sonify.py` usa automaticamente um escritor Standard MIDI File (formato 0) em Python puro e exibe aviso com comando de instalação.
* **`numpy` ausente:** `src/sonify.py` gera `.wav` senoidal usando `math` + `struct` + `wave`, e `src/metrics.py` usa DFT em Python puro. (As figuras 300 dpi requerem `numpy` + `matplotlib`.)
* **`scipy` ausente:** o pipeline executa simulação, áudio e métricas descritivas normalmente, pulando os testes inferenciais (`kruskal_tests.csv` / `mannwhitney_tests.csv`) com aviso explícito (`pip install scipy`).
* **`matplotlib` ausente:** o pipeline pula a renderização das 4 figuras com aviso explícito (`pip install numpy matplotlib`).

## Execução em 1 comando

Reproduz **todos** os experimentos (`results/`), áudios MIDI e WAV (`audio/`) e as 4 figuras em 300 dpi (`figures/`):

```bash
python run_all.py
```

Para rodar os testes unitários e de compatibilidade de CLI:

```bash
python -m unittest discover -s tests -v
```

## Compatibilidade preservada do `src/rule110.py`

As funções `init_state` e `step_rule` e todas as flags da CLI original permanecem intactas:

```bash
python src/rule110.py --width 256 --steps 128 --rule 110 --init right --boundary fixed --out automaton.pbm
```

## Estrutura do repositório

```text
ca-music-study/
├── run_all.py                          # Execução completa em 1 comando
├── requirements.txt                    # numpy, scipy, matplotlib, mido
├── src/
│   ├── rule110.py                      # Simulador original evoluído (+ simulate_history)
│   ├── sonify.py                       # Mapeamentos window4/density15 + MIDI/WAV
│   ├── metrics.py                      # H1, H2 cond., zlib, β (1/f^β), intervalos, KW/MW
│   ├── run_experiments.py              # N=128, T=256, periódico, 30 seeds + burn_in + semente única
│   └── plot_figures.py                 # 4 figuras científicas em 300 dpi
├── tests/
│   └── test_pipeline.py                # Testes unitários e regressão da CLI
├── audio/                              # Exemplos .mid e .wav (voz única, 120 BPM, colcheias)
├── figures/                            # fig1..fig4 em 300 dpi
├── results/                            # metrics.csv, summary.csv, transient_analysis.csv, testes
└── paper/
    ├── article_scientific_reports.md   # Artigo completo (formato Scientific Reports)
    └── article_scientific_reports.tex  # Versão LaTeX pronta para compilar (Overleaf/pdflatex)
```

## Principais arquivos gerados

* `results/metrics.csv` — 308 registros (`burn_in = 128`: 30 seeds × 5 grupos × 2 mapeamentos + 4 sementes únicas × 2 mapeamentos), contendo métricas tanto no **índice bruto `[0, 15]`** quanto em **alturas MIDI**.
* `results/summary.csv` — médias, desvios padrão, medianas, IQR, mínimos e máximos.
* `results/transient_analysis.csv` — comparação `burn_in ∈ {0, 64, 128}` documentando o colapso algébrico da Regra 90 em $N=128$ periódico e a saturação da Regra 250.
* `results/kruskal_tests.csv` e `results/mannwhitney_tests.csv` — testes Kruskal-Wallis e Mann-Whitney U bicaudais com correção Holm-Bonferroni e Bonferroni + correlação rank-biserial.
* `audio/` — pares `.mid` e `.wav` da semente 0 (`burn_in = 128`), transientes de R250/R90 (`burn_in = 0`), semente única (`burn_in = 0`) e controle uniforme.
* `figures/` — `fig1_spacetime_and_pianoroll.png`, `fig2_spectral_psd.png`, `fig3_complexity_and_intervals.png`, `fig4_transient_and_mapping_sensitivity.png`.
