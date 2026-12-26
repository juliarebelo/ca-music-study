# Registro de Uso de Inteligência Artificial (`prompts.md`)

Este documento registra de forma transparente como ferramentas de Inteligência Artificial generativa foram utilizadas no desenvolvimento deste projeto para a disciplina de **Fundamentos de Autômatos Celulares**, incluindo os prompts enviados nesta conversa e o resumo do que foi gerado e verificado.

* **Ferramenta utilizada:** Antigravity (assistente de IA)
* **Data da conversa:** 26/12/2026
* **Material base fornecido pelo estudante:**
  1. Slides `Lecture P4: Cellular Automata` (Princeton University, COS 126, Fall 2002);
  2. Código-fonte inicial `rule110.py` (com `init_state`, `step_rule`, exportação PBM e CLI).

---

## Histórico de prompts e resumo da assistência

### 1. Definição de tema e plano de ação (16:50)

**Prompt enviado:**
> Atue como um especialista em sistemas complexos, autômatos celulares e Python. Usando como referência o documento anexado me recomende temas utéis com um plano de ação validável mas que seja prático e simples. Esse projeto está sendo desenvolvido para a entrega final da disciplina de fundamentos de autômatos celulares e será necessário um código executável no github e um artigo científico de 2 a 6 páginas no formato Scientific Reports

**Anexo:** PDF *Lecture P4: Cellular Automata* (Princeton University, COS 126, Fall 2002).

**Como a IA ajudou:**
* Analisou os tópicos dos slides (ECAs 1D, regras 250/90/30/110, autômato 2D de ativação-inibição, Jogo da Vida de Conway, propagação de incêndios, matrizes esparsas e otimização algorítmica).
* Propôs 4 temas viáveis com métricas quantitativas de validação, um plano de execução em 4 fases, estrutura de repositório GitHub e organização de artigo no formato *Scientific Reports* (Abstract, Introduction, Results, Discussion, Methods, Data and Code Availability, References).

---

### 2. Análise de viabilidade do tema escolhido (16:59)

**Prompt enviado:**
> Durante minha pesquisa sobre o assunto eu encontrei um tema de meu interesse mas eu não sei a complexidade exata dele. Seria possível a gerar músicas apartir da regra 110 ou 30? Levando em consideração que eu devo fazer isso em um curto prazo

**Como a IA ajudou:**
* Avaliou a complexidade técnica e o prazo (estimativa de 5 a 7 dias para música simbólica MIDI, evitando síntese complexa ou *machine learning*).
* Sugeriu transformar o tema em um estudo científico objetivo comparando as Regras 250, 90, 30 e 110 (e ruído aleatório) usando métricas quantitativas: inclinação espectral $1/f^\beta$, entropia de Shannon, taxa de compressão `zlib` e distribuição de intervalos melódicos.
* Alertou sobre armadilhas metodológicas: viés da escala pentatônica, subjetividade estética, efeitos de contorno fixo vs. periódico e necessidade de múltiplas sementes aleatórias.

---

### 3. Evolução do código, execução dos experimentos, figuras e rascunho do artigo (17:12)

**Prompt enviado:**
> Estou anexando meu arquivo que já simula qualquer autômato celular elementar 1D. Evolua meu rule110.py reaproveitando init_state e step_rule sem quebrar a CLI, e rode primeiro todos os experimentos antes de escrever o artigo (3–5 páginas estilo Scientific Reports, com base só nos números reais, sem forçar a Regra 110 a vencer e evitando termos subjetivos de beleza). Gere áudio simples de voz única em MIDI (120 BPM, colcheias) e .wav senoidal de exemplo usando dois mapeamentos sem viés pentatônico (janela de 4 bits em 2 oitavas de Dó maior e densidade/soma local em [0, 15], salvando também métricas no índice bruto). No run_experiments.py, rode N=128, T=256 com contorno periódico (avaliando corte de transiente e documentando em Methods), 30 seeds aleatórias para regras 250, 90, 30, 110 e ruído uniforme em [0, 15] mais semente única, salvando results/metrics.csv e exemplos em audio/. Calcule β (1/f^β), H1, H2, compressão zlib, intervalos e testes Kruskal-Wallis/Mann-Whitney com Bonferroni ou Holm, salve 4 figuras a 300 dpi em figures/, organize tudo em src/, audio/, figures/ e results/ com README.md de 1 comando e fallback/instalação explícita se faltar numpy, scipy, matplotlib ou mido.

**Anexo:** Arquivo original `rule110.py` implementado pelo estudante.

**Como a IA ajudou:**
* Criou um ambiente virtual Python (`.venv`) e instalou `numpy`, `scipy`, `matplotlib` e `mido`.
* Estruturou o projeto em `src/`, `tests/`, `results/`, `audio/`, `figures/` e `paper/`:
  * `src/rule110.py`: preservou `init_state`, `step_rule`, `format_pbm_row`, `simulate_to_pbm` e a CLI original, adicionando `simulate_history(..., burn_in=...)`.
  * `src/sonify.py`: implementou os mapeamentos `window4` e `density15` sobre 16 graus diatônicos de Dó maior (`C4–D6`) e escritores MIDI/WAV (com *fallbacks* em Python puro).
  * `src/metrics.py`: implementou `H1`, `H2` condicional, razão `zlib`, inclinação espectral `β` ($1/f^\beta$) e $R^2$, métricas intervalares, Kruskal-Wallis e Mann-Whitney U com correção Holm-Bonferroni e Bonferroni (+ correlação rank-biserial).
  * `src/run_experiments.py`: executou os experimentos (`N=128`, `T=256`, contorno periódico, 30 *seeds* + semente única + ruído uniforme, `burn_in ∈ {0, 64, 128}`) e gerou `results/*.csv` e exemplos em `audio/`.
  * `src/plot_figures.py`: gerou 4 figuras em 300 dpi em `figures/`, inspecionadas e ajustadas para evitar sobreposição de legendas e corte de eixo.
  * `tests/test_pipeline.py`: adicionou 8 testes unitários (incluindo regressão da CLI e correção de um erro inicial na própria asserção de teste da Regra 110).
  * `run_all.py`, `requirements.txt` e `README.md`: documentação de instalação e execução em 1 comando, além de verificação dos *fallbacks* em Python puro.
* Redigiu os rascunhos do artigo em `paper/article_scientific_reports.md` e `paper/article_scientific_reports.tex` estritamente com base nos números obtidos nos CSVs (reportando o colapso das Regras 250 e 90 em `N=128` periódico, a ausência de ruído rosa $\beta = 1$ na Regra 110, a inclinação negativa da Regra 30 e a dependência do perfil intervalar em relação ao mapeamento).

---

### 4. Solicitação deste registro de prompts (18:47)

**Prompt enviado:**
> eu fiz algumas alteraçoes no código e está funcionando bem. O professor orientou que colocassémos o texto prompt IA que foi utilizado. Modifique nada mais no projeto mas adicona um file com o nome prompts.md mostrando como a IA foi usada no projeto (a conversa que eu tive nesse chat)

**Como a IA ajudou:**
* Adicionou exclusivamente este arquivo (`prompts.md`) na raiz do projeto, sem alterar nenhum outro arquivo existente.

---

## Papel do estudante e revisão posterior

* O estudante forneceu o problema, o material de referência da disciplina e a implementação base do simulador (`rule110.py`), orientou o desenho experimental e os critérios de rigor científico (remoção de viés pentatônico, análise de transiente, múltiplos controles e ausência de linguagem subjetiva), e realizou alterações e validações próprias no código após a geração inicial.
