# Análise de Desempenho

> 6º período · 2026/2 · em andamento

Como prever e medir o desempenho de sistemas computacionais usando modelos probabilísticos. A disciplina revisa probabilidade e variáveis aleatórias, ensina a gerar números aleatórios com uma distribuição desejada e usa isso para **simular filas** — comparando os resultados da simulação com as fórmulas analíticas (lei de Little, cadeias de Markov).

## Conteúdos das aulas

| Aula | Tema |
|---|---|
| 01 | Introdução |
| 02–03 | Elementos de probabilidade, probabilidade condicional, valor esperado e medidas |
| 04 | Variáveis aleatórias discretas (binomial e outras) |
| 05 | Variáveis aleatórias contínuas (uniforme, exponencial…) |
| 06 | Geração de valores aleatórios pelo método da função inversa |
| 07 | Validação matemática e medidas de desempenho |
| 08–09 | Cadeias de Markov de tempo contínuo |

## Organização

| Pasta | Conteúdo |
|---|---|
| [slides/](slides/) | Slides das aulas acima. |
| [codigos/](codigos/) | Simulação de uma fila em C, em três versões incrementais: geração de tempos aleatórios, simulação por eventos (chegadas e atendimentos) e cálculo das medidas de desempenho. |
| [listas/](listas/) | Lista de exercícios 1. |
| [provas/](provas/) | P1 de 2023 e 2024 e P2 de 2023. |
| [resumos/](resumos/) | Resumo e lista de revisão para a P1. |
| [trabalhos/trabalho_1/](trabalhos/trabalho_1/) | **Simulação da fila M/M/1** com validação pelas fórmulas teóricas e artigo com os resultados. É um repositório Git separado (ver observação abaixo). |
| [trabalhos/trabalho_2/](trabalhos/trabalho_2/) | **Simulação da fila M/M/c** (vários servidores), feita a partir do simulador M/M/1 da disciplina e validada pelas fórmulas do processo de nascimento e morte. |

> **Observação:** `trabalhos/trabalho_1/` contém o próprio `.git` e aponta para o repositório [Trabalho_1_Analise_Desempenho](https://github.com/JeannVictor/Trabalho_1_Analise_Desempenho). Por isso, no GitHub deste repositório ele aparece como um link para outro repositório, e não como pasta comum.

[← 6º período](../README.md)
