# Trabalho Final - Etapa 2: CBOA

Aluno: Jeann Victor Batista
Disciplina: DCE770 - Heurísticas e Metaheurísticas

Implementação em Python do Chef-Based Optimization Algorithm (CBOA), proposto por Trojovská e Dehghani
(2022), aplicada às 23 funções benchmark (F1 a F23) usadas no artigo. O relatório, com os resultados e
a comparação com o artigo, está em `relatorio/relatorio_final.pdf`.

## Requisitos

- Python 3.10 ou superior
- NumPy

Para instalar o NumPy:

    pip install -r requirements.txt

## Execução

Os comandos devem ser executados na pasta onde está este arquivo.

Para rodar o experimento completo (23 funções, 20 execuções cada, população 30 e 1000 iterações):

    python src/experiments.py

Os resultados são salvos em `resultados/seed42/`. A execução leva alguns minutos.

Para repetir o experimento com outra semente (salvo em `resultados/seed123/`):

    python src/experiments.py --seed 123

Para gerar as tabelas de comparação com o artigo, usadas no relatório:

    python src/gera_comparacao.py

Para conferir se a implementação reproduz o código MATLAB dos autores:

    python src/verifica_porte.py

## Arquivos

- `src/cboa.py`: o algoritmo CBOA.
- `src/benchmarks.py`: as funções F1 a F23 (as instâncias do trabalho), com limites e dimensões.
- `src/experiments.py`: executa os experimentos.
- `src/gera_comparacao.py`: compara os resultados com os do artigo e gera as tabelas.
- `src/verifica_porte.py`: compara `cboa.py` com uma tradução linha a linha do código original.
- `resultados/`: resultados obtidos (`resultados.csv` com as estatísticas por função e `execucoes.csv`
  com o valor final de cada execução).
- `relatorio/`: relatório em PDF.
