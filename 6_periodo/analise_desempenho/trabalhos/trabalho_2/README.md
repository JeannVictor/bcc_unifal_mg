# Trabalho 2 de Análise de Desempenho: Fila M/M/c

Autores: Jeann Victor Batista e Thallysson Luis Teixeira Carvalho
Disciplina: Análise de Desempenho, UNIFAL-MG
Professor: Flávio Barbieri Gonzaga

O simulador M/M/1 da disciplina (`simulacao_v3.c`) foi estendido para **c servidores com fila única** (M/M/c),
e os resultados foram comparados com as fórmulas do processo de nascimento e morte. O artigo usa como contexto
um servidor web com *pool* de threads (ex.: Apache Tomcat).

## Arquivos

| Arquivo | Descrição |
|:---|:---|
| [`artigo/artigo.pdf`](./artigo/artigo.pdf) | Artigo compilado |
| [`artigo/main.tex`](./artigo/main.tex) | Fonte do artigo (abnTeX2, duas colunas) |
| [`artigo/imagem/`](./artigo/imagem/) | Figuras usadas no artigo |
| `artigo/backups/main_backup.tex`, `artigo/backups/artigo_backup.pdf` | Versão do artigo antes de entrar o intervalo de confiança |
| [`codigo/simulacao_v3.c`](./codigo/simulacao_v3.c) | Simulador M/M/1 original, fornecido em sala |
| [`codigo/simulacao_mmc.c`](./codigo/simulacao_mmc.c) | Simulador M/M/c feito a partir do v3 (as mudanças estão marcadas com `NOVO` nos comentários) |
| [`codigo/experimentos_mmc.py`](./codigo/experimentos_mmc.py) | Compila, roda os cenários, calcula a teoria e gera tabela e gráficos |
| [`codigo/figura_cadeia.py`](./codigo/figura_cadeia.py) | Desenha a cadeia de nascimento e morte do exemplo (c = 2), em estilo "à mão" |
| `codigo/dados/resultados.csv` | Experimento principal: uma linha por execução (28.000 linhas) |
| `codigo/dados/resumo.csv` | Por cenário: teoria, média, desvio padrão, IC de 95% (limites, margem `h` e se contém a teoria) e erro relativo |
| `codigo/dados/figuras/` | `ew_por_c.pdf`, `erro_en_por_c.pdf` (com o IC como barra de erro) e a figura da cadeia |
| `codigo/dados/sem_aquecimento/` | Mesmo experimento sem aquecimento (comparação) |
| `codigo/dados/rand/` | Mesmo experimento com o `rand()` do v3 (comparação dos geradores) |
| `codigo/dados/rand/sem_aquecimento/` | `rand()` e sem aquecimento (primeira rodada) |

## O que mudou do v3 para o M/M/c

1. O programa lê também o número de servidores `c` (até 1024), o tempo de aquecimento e a semente.
2. `saida_cliente` virou um vetor: um tempo de saída para cada servidor.
3. Servidor livre tem tempo de saída `INFINITY`, então nunca é escolhido como próximo evento.
4. Na chegada, se `fila < c`, o cliente vai para um servidor livre; senão espera.
5. Na saída, se `fila >= c` depois de decrementar, o servidor que liberou já atende o próximo; senão fica livre.
6. A ocupação é dividida por `c` (ocupação média de cada servidor).
7. Aquecimento: quando o relógio passa do tempo de aquecimento, as áreas e a soma dos atendimentos são
   zeradas e as médias passam a ser calculadas só sobre a janela que sobra.
8. O gerador `rand()` foi trocado por `drand48()`: com `rand()`, alguns cenários (c = 16 e 32) ficavam
   sistematicamente abaixo da teoria, mesmo com aquecimento. Compilando com `-DUSA_RAND` o simulador
   volta a usar o `rand()`, para comparação.

O cálculo de E[N], E[W] e do erro de Little é o mesmo do v3.

## Experimento

- Tempo médio de atendimento: 1 s (μ = 1)
- ρ (ocupação de cada servidor): 0,50, 0,90, 0,95 e 0,99
- c: 1, 2, 4, 8, 16, 32 e 64 → 28 cenários
- λ = ρ·c·μ (a carga cresce junto com o número de servidores)
- Cada execução descarta cerca de 10⁵ clientes de aquecimento e mede cerca de 10⁶:
  T_a = 10⁵/λ e T = (10⁵ + 10⁶)/λ
- 1000 repetições por cenário (sementes 1 a 1000) → 28.000 execuções, uns 8 minutos em 12 threads
- Estatísticas: média, desvio padrão, intervalo de confiança de 95% (média ± t·S/√m, com t = 1,9623 para
  999 graus de liberdade) e erro relativo à teoria
- Resultado: a teoria fica dentro do IC em 81 de 84 medidas (sem aquecimento: 72; com `rand()`: 45)

```bash
cd codigo
python3 experimentos_mmc.py                    # experimento principal
python3 experimentos_mmc.py --rand             # o mesmo com o rand() do v3 (salva em dados/rand/)
python3 experimentos_mmc.py --sem-aquecimento  # o mesmo sem aquecimento (salva em dados/sem_aquecimento/)
python3 experimentos_mmc.py --so-graficos      # refaz só os gráficos a partir do resumo.csv
```

## Rodar o simulador sozinho

Entradas, uma por linha: tempo médio entre chegadas, tempo médio de atendimento, número de servidores,
tempo total de simulação, tempo de aquecimento (0 = sem aquecimento) e semente. Para ocupação ρ com
c servidores e μ = 1, o tempo entre chegadas é 1/(ρ·c).

```bash
cd codigo
gcc simulacao_mmc.c -o simulacao_mmc -lm
printf "0.2778\n1\n4\n110000\n10000\n1\n" | ./simulacao_mmc
```

## Compilar o artigo

Precisa da classe `abntex2` (pacote `texlive-publishers` no Ubuntu/Debian, ou Overleaf).

Atenção: o `pdflatex` do TinyTeX (`~/.local/bin`) não tem o abntex2; use o do sistema (`/usr/bin/pdflatex`).

```bash
cd artigo
pdflatex -jobname=artigo main.tex
pdflatex -jobname=artigo main.tex
```
