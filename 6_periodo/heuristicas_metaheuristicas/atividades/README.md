# Atividades — Heurísticas e Meta-heurísticas

Todas as atividades atacam o mesmo problema: o **caminho mais longo** entre qualquer par de vértices de um grafo (definição em `caminho_mais_longo.pdf`, presente em cada pasta). A cada aula uma técnica nova é implementada sobre o código-base do professor (`codigo_base/`), que já traz leitura de instâncias, gerador de grafos e o formato de saída.

| Atividade | Técnica implementada |
|---|---|
| [atividade_1](atividade_1/) | **Heurística construtiva** gulosa para montar um caminho. |
| [atividade_2](atividade_2/) | **Verificação e reparo**: detecta soluções inválidas (vértice repetido) e as conserta destruindo e reconstruindo parte do caminho. |
| [atividade_3](atividade_3/) | **Vizinhança e busca local**: refina uma solução até não haver movimento de melhora. |
| [atividade_4](atividade_4/) | **Meta-heurística de busca local** (VND/VNS/GRASP) com limite de 30 s. |
| [atividade_5](atividade_5/) | **ILS** — *Iterated Local Search*. |
| [atividade_6](atividade_6/) | **Algoritmo genético**. |
| [atividade_7](atividade_7/) | **BRKGA** — algoritmo genético com chaves aleatórias. |
| [atividade_8](atividade_8/) | **NSGA-II + BRKGA** para a versão **bi-objetivo** do problema, devolvendo uma aproximação da fronteira de Pareto. |

As atividades 5 a 8 têm README próprio explicando a implementação e como executar.

[← Heurísticas e Meta-heurísticas](../README.md)
