# Algoritmos e Estruturas de Dados II — Prática

> 2º período · 2024/2

Parte prática de AEDS II: implementar em C as estruturas vistas na [teoria](../aeds_ii_teoria/) e medir o desempenho delas. Além das estruturas, a disciplina ensina ferramentas do dia a dia de quem programa em C — `Makefile`, depuração com `gdb` e verificação de memória com `valgrind`.

## Conteúdos das aulas

| Aulas | Tema |
|---|---|
| 02–03 | Revisão de C |
| 05–06 | Compilação com Makefile; depuração com GDB e Valgrind |
| 08–12 | Listas, pilhas, filas (circulares e com apontadores) e listas duplamente encadeadas |
| 14–21 | Árvores binárias, percursos, balanceamento e árvore AVL (inserção e remoção) |
| 22–24 | Ordenação: algoritmos simples, ótimos (O(n log n)) e em tempo linear |
| 26–27 | Fila de prioridades e heaps |
| 28–29 | Tabelas hash, incluindo endereçamento aberto |

Os slides estão em [slides/](slides/); a numeração tem lacunas porque algumas aulas foram só práticas em laboratório.

## Trabalhos

| Trabalho | Descrição |
|---|---|
| [trabalho_1](trabalhos/trabalho_1/) | **Saída do labirinto** — encontra o caminho de saída em labirintos 10×10 usando pilha para o *backtracking*. |
| [trabalho_2](trabalhos/trabalho_2/) | **ABB × AVL** — implementa as duas árvores e compara o tempo de inserção e remoção em instâncias de teste, mostrando o ganho do balanceamento. |
| [trabalho_3](trabalhos/trabalho_3/) | **Ordenação de structs** — compara bubble sort, merge sort e bucket sort ordenando jogadores pelo nome. |
| [trabalho_1_2025](trabalhos/trabalho_1_2025/) | **Palíndromos com pilha e fila** — versão 2025 do primeiro trabalho: verifica palíndromos usando apenas uma pilha e uma fila. |

Cada trabalho tem README próprio com a explicação do código, como compilar e os resultados.

[← 2º período](../README.md)
