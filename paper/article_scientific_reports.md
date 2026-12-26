# Estrutura espectral, informacional e intervalar de sequências simbólicas geradas por autômatos celulares elementares 1D sob dois mapeamentos determinísticos

**Autores:** Julia Beatriz Justino Rebelo¹  
¹ * UFRPE — Sistemas de Informação — Disciplina de Fundamentos de Autômatos Celulares*

---

## Abstract

Autômatos celulares elementares (ECAs) unidimensionais são frequentemente empregados na geração algorítmica de sequências musicais, mas avaliações costumam depender de escolhas subjetivas de mapeamento, omissão do corte de transiente e ausência de controles estatísticos. Neste trabalho, comparamos quantitativamente quatro regras arquetípicas — 250 (Classe I), 90 (Classe II), 30 (Classe III) e 110 (Classe IV) — contra ruído uniforme discreto em [0, 15], em redes periódicas ($N = 128$, $T = 256$, 30 sementes aleatórias mais condição inicial de célula única). Avaliamos o corte de transiente (`burn_in` ∈ {0, 64, 128}) e dois mapeamentos sem viés pentatônico: janela binária central de 4 bits (`window4`) e soma local de 15 células (`density15`), projetados de forma bijetiva em 16 graus diatônicos de Dó maior (C4–D6, voz única, 120 BPM, colcheias). Após `burn_in = 128`, as Regras 250 e 90 colapsaram em estados constantes (densidade 1,000 e 0,000; $H_1 = 0,000$ bits; razão zlib = 0,047), inviabilizando expoentes espectrais $\beta$ em regime estacionário. Nenhuma regra exibiu espectro rosa ($1/f$, $\beta = 1$): a Regra 110 apresentou inclinação média próxima de zero ($\beta = -0,076 \pm 0,307$ em `window4` e $-0,011 \pm 0,236$ em `density15`, indistinguível do ruído uniforme; $p_{\text{Holm}} \ge 0,739$, com $R^2 \le 0,022$), enquanto a Regra 30 mostrou inclinação negativa (viés em altas frequências: $\beta = -0,322 \pm 0,105$ e $-0,625 \pm 0,137$). Os indicadores intervalares dependeram criticamente do mapeamento: em `window4`, a Regra 110 apresentou menor fração de graus conjuntos que o controle uniforme (0,066 vs. 0,119; $p_{\text{Holm}} = 1,95 \times 10^{-4}$), mas em `density15` exibiu a maior fração de graus conjuntos (0,363 ± 0,083) e a menor fração de saltos grandes (0,059 ± 0,027). Os resultados evidenciam que propriedades estatísticas associadas à organização sequencial em ECAs derivam da interação entre dinâmica da regra, condições de contorno, transiente e operador de leitura — não sendo intrínsecas a uma única classe de Wolfram.

---

## Introduction

Autômatos celulares (CAs) são sistemas dinâmicos discretos no espaço, no tempo e nos estados em que regras locais simples geram comportamentos globais variados, desde atratores triviais até computação universal¹,². Nos autômatos celulares elementares (ECAs) unidimensionais estudados por Wolfram², o estado de cada célula binária depende apenas de sua vizinhança imediata de raio 1 ($2^3 = 8$ configurações, 256 regras possíveis). As regras 250 (`11111010₂`), 90 (`01011010₂`), 30 (`00011110₂`) e 110 (`01101110₂`) ilustram, respectivamente, repetição, aninhamento fractal, comportamento pseudoaleatório e estruturas localizadas (gliders/éther), esta última comprovadamente Turing-completa³.

Na sonificação algorítmica, uma hipótese recorrente associa regras da Classe IV (em particular a Regra 110) a um suposto regime intermediário próximo ao ruído rosa ($S(f) \propto 1/f^\beta$ com $\beta \approx 1$), frequentemente observado em flutuações de altura e intensidade em corpora musicais⁴. Entretanto, testes rigorosos precisam evitar três fontes de viés metodológico: (i) **mapeamento harmônico restritivo** (como escalas pentatônicas), que mascara a estrutura estatística do gerador; (ii) **mistura entre transiente e regime estacionário**, que pode produzir inclinações espectrais aparentes decorrentes apenas do decaimento inicial; e (iii) **confusão entre propriedades da regra e propriedades do operador de projeção**, dado que decodificações binárias e somas locais impõem correlações e distribuições marginais distintas.

Este estudo avalia de forma estritamente quantitativa, reprodutível e não subjetiva as propriedades espectrais ($\beta$, $R^2$), informacionais ($H_1$, $H_2$ condicional e compressão `zlib`) e intervalares de sequências simbólicas geradas pelas Regras 250, 90, 30 e 110 em comparação a ruído uniforme discreto em [0, 15], separando explicitamente os efeitos de corte de transiente, inicialização e mapeamento.

---

## Results

### Dinâmica espaço-temporal e efeito do corte de transiente

A análise preliminar para `burn_in` ∈ {0, 64, 128} passos em redes periódicas de largura $N = 128$ revelou comportamentos assintóticos distintos entre as quatro regras (Figs. 1a–d e 4a–c). Sob inicialização aleatória ($n = 30$ sementes), a **Regra 250** saturou rapidamente para o estado homogêneo todo-1 (densidade média $0,9960 \pm 0,0010$ em `burn_in = 0`, atingindo $1,0000 \pm 0,0000$ já em `burn_in = 64` e `128`). A **Regra 90**, por ser linear sobre $\mathbb{F}_2$ com condição periódica em $N = 2^7 = 128$, colapsou algebricamente para o estado todo-0 em no máximo $N/2 = 64$ passos em todas as 30 sementes (densidade média $0,1244 \pm 0,0029$ em `burn_in = 0`, $0,0000 \pm 0,0000$ em `burn_in = 64` e `128`). Em contraste, as **Regras 30** e **110** mantiveram densidade e atividade estacionárias ao longo de todo o horizonte observado (Tabela 1).

O descarte do transiente alterou substancialmente as estimativas espectrais aparentes (Fig. 4c e Tabela 1). Em `burn_in = 0`, a Regra 90 apresentou $\beta$ positivo apenas como artefato de decaimento rumo a zero ($\beta = 0,662 \pm 0,108$ em `window4` e $1,009 \pm 0,118$ em `density15`). Na condição clássica de célula única (`single_right`), a Regra 110 exibiu $\beta = 0,728$ ($R^2 = 0,167$) em `window4` e $\beta = 1,198$ ($R^2 = 0,412$) em `density15` quando o transiente foi mantido (`burn_in = 0`), mas caiu para $\beta = -0,081$ ($R^2 = 0,002$) e $\beta = 0,368$ ($R^2 = 0,037$), respectivamente, após `burn_in = 128`. Na condição `single_center`, a Regra 250 formou um padrão xadrez de período 2 em vez de saturar para todo-1 ($H_1 = 1,000$ bits, $H_2 = 0,000$ bits, razão `zlib` = 0,051 em `burn_in = 128`, com energia concentrada na frequência de Nyquist).

**Tabela 1 — Efeito do corte de transiente (`burn_in` ∈ {0, 64, 128}) em médias ± DP ($n = 30$ sementes, $N = 128$, $T = 256$, periódico).**

| Mapeamento | Grupo | `burn_in` | Densidade CA | $H_1$ bruto (bits) | Razão `zlib` (bruto) | $\beta$ bruto ($n_{\text{válido}}$) |
| :--- | :--- | :---: | :---: | :---: | :---: | :---: |
| `window4` | Regra 250 | 0 | 0,996 ± 0,001 | 0,083 ± 0,064 | 0,052 ± 0,006 | 0,652 ± 0,445 (26) |
| `window4` | Regra 250 | 128 | 1,000 ± 0,000 | 0,000 ± 0,000 | 0,047 ± 0,000 | n/a (0) |
| `window4` | Regra 90 | 0 | 0,124 ± 0,003 | 1,659 ± 0,038 | 0,236 ± 0,004 | 0,662 ± 0,108 (30) |
| `window4` | Regra 90 | 128 | 0,000 ± 0,000 | 0,000 ± 0,000 | 0,047 ± 0,000 | n/a (0) |
| `window4` | Regra 30 | 0 | 0,500 ± 0,001 | 3,943 ± 0,034 | 0,497 ± 0,013 | −0,328 ± 0,116 (30) |
| `window4` | Regra 30 | 128 | 0,500 ± 0,001 | 3,961 ± 0,018 | 0,497 ± 0,013 | −0,322 ± 0,105 (30) |
| `window4` | Regra 110 | 0 | 0,565 ± 0,004 | 3,554 ± 0,221 | 0,307 ± 0,062 | 0,107 ± 0,239 (30) |
| `window4` | Regra 110 | 128 | 0,570 ± 0,004 | 3,371 ± 0,334 | 0,235 ± 0,078 | −0,076 ± 0,307 (30) |
| `density15` | Regra 30 | 0 | 0,500 ± 0,001 | 2,974 ± 0,107 | 0,525 ± 0,013 | −0,655 ± 0,137 (30) |
| `density15` | Regra 30 | 128 | 0,500 ± 0,001 | 2,976 ± 0,093 | 0,526 ± 0,009 | −0,625 ± 0,137 (30) |
| `density15` | Regra 110 | 0 | 0,565 ± 0,004 | 2,599 ± 0,264 | 0,422 ± 0,067 | 0,109 ± 0,178 (30) |
| `density15` | Regra 110 | 128 | 0,570 ± 0,004 | 2,219 ± 0,331 | 0,328 ± 0,076 | −0,011 ± 0,236 (30) |

---

### Ausência de lei de potência $1/f$ em regime estacionário

Os espectros de potência (PSD) em escala log-log (Fig. 2a–b) e os expoentes $\beta$ estimados após `burn_in = 128` (Fig. 2c–d; Tabela 2) diferiram significativamente entre os três grupos não constantes (Regra 30, Regra 110 e ruído uniforme): Kruskal-Wallis $H = 36,333$ ($p = 1,29 \times 10^{-8}$, $k = 3$, $n = 90$) em `window4` e $H = 58,490$ ($p = 1,99 \times 10^{-13}$, $k = 3$, $n = 90$) em `density15`. As Regras 250 e 90 foram excluídas desses ajustes porque sequências constantes têm variância nula ($n_{\text{válido}} = 0$).

Entretanto, **nenhuma regra se aproximou do regime rosa ($\beta = 1$)**. A Regra 110 apresentou inclinação média próxima de zero em ambos os mapeamentos ($\beta = -0,076 \pm 0,307$ em `window4`, $\beta = -0,011 \pm 0,236$ em `density15`), sem diferença estatisticamente significativa em relação ao ruído uniforme ($\beta = -0,009 \pm 0,126$; Mann-Whitney $U = 449,0$, $p_{\text{Holm}} = 0,994$ em `window4`; $U = 427,0$, $p_{\text{Holm}} = 0,739$ em `density15`). Ademais, o ajuste linear log-log explicou fração mínima da variância espectral da Regra 110 ($R^2 = 0,022 \pm 0,040$ em `window4` e $0,017 \pm 0,017$ em `density15`), pois o espectro é dominado por picos harmônicos discretos oriundos da periodicidade do fundo ("éther") e de colisões recorrentes (Fig. 2a). A Regra 30 exibiu inclinação **negativa** (maior densidade espectral em altas frequências), mais acentuada em `density15` ($\beta = -0,625 \pm 0,137$, $R^2 = 0,165 \pm 0,061$) do que em `window4` ($\beta = -0,322 \pm 0,105$, $R^2 = 0,058 \pm 0,034$), diferindo tanto da Regra 110 ($p_{\text{Holm}} \le 1,44 \times 10^{-4}$) quanto do ruído uniforme ($p_{\text{Holm}} \le 7,11 \times 10^{-10}$). Os valores de $\beta$ na escala MIDI concordaram estreitamente com os do índice bruto (diferença média $\le 0,02$ em todos os grupos).

**Tabela 2 — Estatísticas em regime estacionário (`burn_in = 128`, $n = 30$ sementes por grupo, média ± DP).**

| Mapeamento | Grupo | $H_1$ bruto (bits) | $H_2$ cond. (bits) | `zlib` bruto | $\beta$ bruto ($R^2$) | $\|\Delta\|$ médio (st) | Repetição ($\Delta=0$) | Graus conj. (1–2 st) | Saltos ($\ge 7$ st) |
| :--- | :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| `window4` | Regra 250 | 0,000 ± 0,000 | 0,000 ± 0,000 | 0,047 ± 0,000 | n/a | 0,00 ± 0,00 | 1,000 ± 0,000 | 0,000 ± 0,000 | 0,000 ± 0,000 |
| `window4` | Regra 90 | 0,000 ± 0,000 | 0,000 ± 0,000 | 0,047 ± 0,000 | n/a | 0,00 ± 0,00 | 1,000 ± 0,000 | 0,000 ± 0,000 | 0,000 ± 0,000 |
| `window4` | Regra 30 | 3,961 ± 0,018 | 1,406 ± 0,031 | 0,497 ± 0,012 | −0,322 ± 0,105 (0,058) | 10,30 ± 0,43 | 0,058 ± 0,019 | 0,090 ± 0,024 | 0,636 ± 0,024 |
| `window4` | Regra 110 | 3,371 ± 0,334 | 0,567 ± 0,238 | 0,235 ± 0,078 | −0,076 ± 0,307 (0,022) | 9,73 ± 0,68 | 0,021 ± 0,020 | 0,066 ± 0,043 | 0,636 ± 0,054 |
| `window4` | Uniforme | 3,960 ± 0,015 | 3,198 ± 0,050 | 0,606 ± 0,005 | −0,009 ± 0,126 (0,008) | 9,19 ± 0,38 | 0,059 ± 0,014 | 0,119 ± 0,022 | 0,599 ± 0,030 |
| `density15` | Regra 250 | 0,000 ± 0,000 | 0,000 ± 0,000 | 0,047 ± 0,000 | n/a | 0,00 ± 0,00 | 1,000 ± 0,000 | 0,000 ± 0,000 | 0,000 ± 0,000 |
| `density15` | Regra 90 | 0,000 ± 0,000 | 0,000 ± 0,000 | 0,047 ± 0,000 | n/a | 0,00 ± 0,00 | 1,000 ± 0,000 | 0,000 ± 0,000 | 0,000 ± 0,000 |
| `density15` | Regra 30 | 2,976 ± 0,093 | 2,401 ± 0,064 | 0,526 ± 0,009 | −0,625 ± 0,137 (0,165) | 4,49 ± 0,33 | 0,117 ± 0,016 | 0,228 ± 0,033 | 0,238 ± 0,042 |
| `density15` | Regra 110 | 2,219 ± 0,331 | 1,845 ± 0,319 | 0,328 ± 0,076 | −0,011 ± 0,236 (0,017) | 2,10 ± 0,46 | 0,351 ± 0,102 | 0,363 ± 0,083 | 0,059 ± 0,027 |
| `density15` | Uniforme | 3,960 ± 0,015 | 3,198 ± 0,050 | 0,606 ± 0,005 | −0,009 ± 0,126 (0,008) | 9,19 ± 0,38 | 0,059 ± 0,014 | 0,119 ± 0,022 | 0,599 ± 0,030 |

---

### Complexidade informacional e dependência forte do mapeamento

Todos os testes Kruskal-Wallis nas demais métricas atingiram significância global ($H \ge 118,85$, $p \le 9,40 \times 10^{-25}$; Fig. 3a–f). Como a escala `C_MAJOR_16_MIDI` é uma bijeção estrita sobre `[0, 15]`, $H_1$ e $H_2$ condicional são exatamente invariantes entre o índice bruto e a altura MIDI.

Em `window4`, a **Regra 30** foi estatisticamente indistinguível do ruído uniforme na entropia de primeira ordem ($H_1 = 3,961 \pm 0,018$ vs. $3,960 \pm 0,015$; $U = 483,0$, $p_{\text{Holm}} = 1,000$), mas apresentou entropia condicional $H_2$ drasticamente menor ($1,406 \pm 0,031$ vs. $3,198 \pm 0,050$; $r = -1,000$, $p_{\text{Holm}} = 1,21 \times 10^{-10}$) e menor razão `zlib` ($0,497$ vs. $0,606$; $p_{\text{Holm}} = 9,93 \times 10^{-11}$). Essa queda decorre diretamente do acoplamento causal local da janela deslizante de 4 bits (apenas duas novas células de contorno podem injetar informação a cada passo temporal). Já em `density15`, a soma de 15 células aproximadamente independentes na Regra 30 concentrou a distribuição marginal em torno do formato binomial $\mathrm{Bin}(15, 0,5)$ (cuja entropia teórica é $3,000$ bits, próxima ao valor empírico $2,976 \pm 0,093$).

A **Regra 110** ocupou de modo consistente uma região intermediária no espaço $H_1 \times \text{zlib}$ entre os estados constantes (R250/R90) e a Regra 30/ruído uniforme (Fig. 4d), exibindo maior dispersão entre sementes devido à variação no número e na posição de estruturas localizadas atravessando a janela central (Tabela 2). Porém, o **perfil intervalar inverteu-se completamente entre os mapeamentos** (Fig. 3d–f; Tabela 3):
* Em **`window4`**, a leitura posicional em base 2 transforma inversões de bits mais significativos em saltos de até $\pm 8$ graus diatônicos. Consequentemente, a Regra 110 teve intervalo médio maior ($9,73 \pm 0,68$ st) e **menos** graus conjuntos ($0,066 \pm 0,043$) do que o próprio ruído uniforme ($9,19 \pm 0,38$ st e $0,119 \pm 0,022$; $p_{\text{Holm}} \le 4,21 \times 10^{-3}$), empatando com a Regra 30 em saltos grandes ($0,636$ vs. $0,636$; $p_{\text{Holm}} = 1,000$).
* Em **`density15`**, a soma local filtra oscilações binárias bruscas e preserva continuidade espacial. Nesse operador, a Regra 110 atingiu o menor intervalo médio entre os grupos ativos ($2,10 \pm 0,46$ st), a maior fração de graus conjuntos ($0,363 \pm 0,083$) e a menor fração de saltos grandes ($0,059 \pm 0,027$), superando com efeito máximo ($|r| \ge 0,961$) tanto a Regra 30 quanto o ruído uniforme ($p_{\text{Holm}} \le 3,33 \times 10^{-10}$).

**Tabela 3 — Comparações par a par selecionadas (Mann-Whitney U bicaudal, `burn_in = 128`, $n = 30$ por grupo).**

| Mapeamento | Métrica | Par | $U$ | $r$ rank-biserial | $p_{\text{Holm}}$ | $p_{\text{Bonf}}$ |
| :--- | :--- | :--- | :---: | :---: | :---: | :---: |
| `window4` | `raw_h1` | R30 vs. Unif. | 483,0 | +0,073 | 1,000 | 1,000 |
| `window4` | `raw_h2_cond` | R30 vs. Unif. | 0,0 | −1,000 | $1,21 \times 10^{-10}$ | $3,02 \times 10^{-10}$ |
| `window4` | `raw_beta` | R110 vs. Unif. | 449,0 | −0,002 | 0,994 | 1,000 |
| `window4` | `midi_stepwise_frac` | R110 vs. Unif. | 175,0 | −0,611 | $1,95 \times 10^{-4}$ | $4,88 \times 10^{-4}$ |
| `window4` | `midi_leap_frac` | R30 vs. R110 | 417,5 | −0,072 | 1,000 | 1,000 |
| `density15` | `raw_beta` | R30 vs. Unif. | 0,0 | −1,000 | $9,06 \times 10^{-11}$ | $9,06 \times 10^{-11}$ |
| `density15` | `raw_beta` | R110 vs. Unif. | 427,0 | −0,051 | 0,739 | 1,000 |
| `density15` | `raw_zlib_ratio` | R30 vs. R110 | 900,0 | +1,000 | $9,69 \times 10^{-11}$ | $2,81 \times 10^{-10}$ |
| `density15` | `midi_stepwise_frac` | R30 vs. R110 | 17,5 | −0,961 | $3,33 \times 10^{-10}$ | $1,66 \times 10^{-9}$ |
| `density15` | `midi_leap_frac` | R30 vs. R110 | 900,0 | +1,000 | $1,16 \times 10^{-10}$ | $2,95 \times 10^{-10}$ |

*(Os arquivos `results/kruskal_tests.csv` e `results/mannwhitney_tests.csv` contêm integralmente os 30 testes Kruskal-Wallis e as 272 comparações par a par.)*

---

## Discussion

Os dados refutam duas simplificações comuns em trabalhos de sonificação com autômatos celulares. Primeiro, **a Regra 110 não gerou ruído rosa ($1/f$) nem "venceu" uniformemente as métricas avaliadas**. Quando o transiente inicial foi removido, seu expoente espectral médio convergiu para próximo de zero com $R^2 \approx 0,02$, refletindo um espectro dominado por linhas periódicas em vez de decaimento em lei de potência. Isso reforça que afirmações anteriores de comportamento $1/f$ em janelas curtas podem ser sensíveis à inclusão do transiente (como ilustrado pela queda de $\beta$ de $1,198$ para $0,368$ em `single_right`, `density15`).

Segundo, **o operador de mapeamento moldou a estatística intervalar tanto quanto — ou mais que — a escolha entre Regras 30 e 110**. Em `window4`, a ponderação binária ($8b_0 + 4b_1 + 2b_2 + b_3$) desestruturou a contiguidade espacial, resultando em maior incidência de saltos largos ($\ge 7$ st) na Regra 110 do que no ruído uniforme. Somente em `density15` (que opera como um filtro passa-baixas espacial) emergiram menor intervalo médio e maior proporção de graus conjuntos na Regra 110, ainda que acompanhados por elevada taxa de repetição (0,351 ± 0,102). Sob perspectiva de teoria da informação, a posição intermediária da Regra 110 em $H_1 \times \text{zlib}$ é a única característica robusta a ambos os mapeamentos.

Quanto às limitações, o estudo restringe-se a uma única largura de rede ($N = 128$, potência de 2, o que força o colapso algébrico da Regra 90 em `periodic` — em larguras ímpares ou compostas o comportamento difere), sequências relativamente curtas ($T = 256$ passos, onde o cabeçalho `zlib` impõe piso de compressão em torno de $0,047$ e cada símbolo ocupa 1 byte, impondo teto teórico próximo de $0,5\text{–}0,6$ para alfabeto de 4 bits), voz única com ritmo constante e ausência de experimentos perceptuais com ouvintes. Trabalhos futuros podem explorar larguras primas ou não potências de 2 para a Regra 90, horizontes $T \ge 2048$ para estimativas espectrais de banda mais ampla e protocolos psicoacústicos controlados sem assumir preferência estética *a priori*.

---

## Methods

### Simulação dos autômatos celulares elementares

Reutilizamos integralmente as funções `init_state` e `step_rule` de `src/rule110.py` (atualização síncrona *bitwise*, `(rule >> pattern) & 1`, preservando compatibilidade com a CLI original para exportação PBM). Cada experimento principal adotou $N = 128$ células, condição de contorno periódica (`boundary="periodic"`), `steps = 256` passos analisados e 30 sementes aleatórias (`seed` ∈ {0, ..., 29}, densidade inicial esperada 0,5). Também executamos as condições clássicas de semente única (`right` para Regra 110; `center` para Regras 250, 90 e 30). Para avaliar o corte de transiente, cada trajetória foi simulada por $256 + 128 = 384$ passos e fatiada em `burn_in` ∈ {0, 64, 128}; `burn_in = 128` foi adotado como conjunto estacionário primário. Como controle nulo independente de CA, geramos 30 sequências uniformes i.i.d. em {0, ..., 15} (`random.Random(10000 + seed)`).

### Mapeamentos simbólicos e síntese de áudio

Para evitar viés pentatônico, ambos os mapeamentos produziram índices brutos $x_t \in \{0, \dots, 15\}$ projetados de forma bijetiva e estritamente crescente sobre 16 graus diatônicos de Dó maior começando em C4: `C4, D4, E4, F4, G4, A4, B4, C5, D5, E5, F5, G5, A5, B5, C6, D6` (MIDI `60, 62, 64, 65, 67, 69, 71, 72, 74, 76, 77, 79, 81, 83, 84, 86`; isto é, duas oitavas completas C4–C6 mais D6 para acomodar 16 símbolos sem colisões):
1. **`window4`:** quatro células centrais $(c-2, c-1, c, c+1)$ com $c = \lfloor N/2 \rfloor$, codificadas em big-endian: $x_t = 8s_{t,c-2} + 4s_{t,c-1} + 2s_{t,c} + s_{t,c+1}$.
2. **`density15`:** soma de 15 células consecutivas centradas: $x_t = \sum_{j=-7}^{7} s_{t,(c+j)\bmod N} \in \{0, \dots, 15\}$.

Os exemplos de voz única foram exportados em MIDI (120 BPM, colcheias de 240 ticks com `ticks_per_beat = 480`, velocidade constante 90, via `mido` com fallback SMF puro) e em `.wav` PCM 16-bit mono senoidal (22050 Hz, 0,25 s/nota, envelope cossenoidal anti-clique de 10 ms, via `numpy` com fallback em Python puro).

### Métricas quantitativas e inferência estatística

Todas as métricas foram calculadas tanto no índice bruto `[0, 15]` quanto nas alturas MIDI:
* **Entropia de 1ª ordem ($H_1$):** $H_1 = -\sum_x p(x)\log_2 p(x)$ (bits; máximo 4,0 para 16 símbolos).
* **Entropia condicional de 2ª ordem ($H_2$):** $H(X_t \mid X_{t-1}) = H(X_{t-1}, X_t) - H(X_{t-1})$ (bits) sobre bigramas consecutivos.
* **Razão de compressão `zlib`:** `len(zlib.compress(bytes(seq), level=9)) / len(seq)`.
* **Inclinação espectral ($\beta$) e ajuste ($R^2$):** após subtrair a média, calculou-se o periodograma FFT unilateral $S(f_k) = |\hat{y}_k|^2/T$ ($k = 1, \dots, \lfloor T/2 \rfloor$, excluindo DC) e ajustou-se regressão linear OLS em $\log_{10} S(f_k)$ vs. $\log_{10} f_k$, com $\beta = -\text{inclinação}$. Sequências constantes retornaram `NaN`.
* **Intervalos absolutos ($|\Delta_t| = |x_t - x_{t-1}|$):** média de $|\Delta_t|$, fração de repetições ($\Delta_t = 0$), graus conjuntos ($1 \le |\Delta_t| \le 2$ semitons em MIDI; $|\Delta_t| = 1$ no índice bruto) e saltos grandes ($|\Delta_t| \ge 7$ semitons em MIDI; $|\Delta_t| \ge 4$ no índice bruto).

As diferenças globais entre grupos (`burn_in = 128`, $n = 30$ por grupo) foram avaliadas pelo teste não paramétrico de Kruskal-Wallis. Comparações par a par usaram Mann-Whitney U bicaudal com tamanho de efeito rank-biserial ($r = 2U/(n_1 n_2) - 1$) e correção para comparações múltiplas por Holm-Bonferroni (`p_holm`, primária) e Bonferroni (`p_bonf`), com $\alpha = 0,05$.

---

## Data and Code Availability

Todo o código-fonte (`src/`), testes unitários (`tests/`), dados tabulares (`results/*.csv`), figuras em 300 dpi (`figures/*.png`) e exemplos de áudio (`audio/*.mid`, `audio/*.wav`) são reproduzíveis em um único comando (`python run_all.py`) e encontram-se organizados para publicação no repositório GitHub do projeto. Ambiente executado: Python 3.14.4 com `numpy`, `scipy`, `matplotlib` e `mido`.

---

## References

1. von Neumann, J. *Theory of Self-Reproducing Automata* (University of Illinois Press, 1966).
2. Wolfram, S. *A New Kind of Science* (Wolfram Media, 2002).
3. Cook, M. Universality in elementary cellular automata. *Complex Systems* **15**, 1–40 (2004).
4. Voss, R. F. & Clarke, J. ‘1/f noise’ in music and speech. *Nature* **258**, 317–318 (1975).
5. Princeton University, COS 126. *Lecture P4: Cellular Automata* (Fall 2002).
6. Martin, O., Odlyzko, A. M. & Wolfram, S. Algebraic properties of cellular automata. *Commun. Math. Phys.* **93**, 219–258 (1984).
7. Holm, S. A simple sequentially rejective multiple test procedure. *Scand. J. Stat.* **6**, 65–70 (1979).
