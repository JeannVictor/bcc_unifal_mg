# Cálculo Numérico

> 5º período · 2026/1

Como resolver no computador problemas matemáticos que não têm solução fechada ou que seriam caros demais de resolver exatamente — e como controlar o erro dessas aproximações. A disciplina começa pela representação de números em ponto flutuante (fonte de todo erro numérico) e segue pelos principais métodos.

## Conteúdos

| Aula | Tema |
|---|---|
| 02 | Representação numérica e erros |
| 03–04 | Zeros de funções: equações polinomiais e transcendentes (bisseção, falsa posição, Newton, secante, ponto fixo) |
| 05 | Sistemas lineares — métodos diretos (Gauss, LU, Cholesky) |
| 06 | Sistemas lineares — métodos iterativos (Jacobi, Gauss-Seidel, SOR) |
| 07 | Interpolação |
| 08 | Ajuste de curvas |

## Trabalhos (Python)

Cada trabalho tem enunciado (`trabalho.pdf`), código e relatório.

| Trabalho | O que foi implementado |
|---|---|
| [trabalho_1_metodos_diretos](trabalhos/trabalho_1_metodos_diretos/) | Eliminação de Gauss, LU, Cholesky e algoritmo de Thomas (tridiagonal); número de condição; aplicação ao **PageRank**. |
| [trabalho_2_metodos_iterativos](trabalhos/trabalho_2_metodos_iterativos/) | Jacobi, Gauss-Seidel, SOR e gradiente conjugado, comparando convergência e custo computacional. |
| [trabalho_3_interpolacao_ajuste_curvas](trabalhos/trabalho_3_interpolacao_ajuste_curvas/) | Interpolação de Lagrange e spline cúbica; ajuste linear e polinomial por mínimos quadrados. |
| [trabalho_4_derivacao_integracao_numerica](trabalhos/trabalho_4_derivacao_integracao_numerica/) | Diferenças finitas para derivadas e regras de integração numérica. |

## Outras pastas

| Pasta | Conteúdo |
|---|---|
| [slides/](slides/) | Slides das aulas da tabela acima. |
| [codigos/codigos_auxiliares/](codigos/codigos_auxiliares/) | Scripts dos métodos de zeros de funções usados para conferir a lista 1. |
| [listas/](listas/) | Lista 1 (zeros de funções) e lista de interpolação e ajuste de curvas. |
| [provas/](provas/) | Provas de 2025 e 2026 (P1, P2 e P3). |
| [referencias/](referencias/) | Roteiro de estudos (material de apoio às aulas) da disciplina. |
| [livro/](livro/) | **Livro autoral de estudo** (PDF, Markdown e LaTeX), com os quatro trabalhos anexados como cadernos computacionais. |

[← 5º período](../README.md)
