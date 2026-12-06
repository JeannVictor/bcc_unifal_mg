# Atividade 5 - ILS para o caminho mais longo

Foi implementada a metaheurística **Iterated Local Search (ILS)**. Ela parte da
heurística construtiva das atividades anteriores, aplica busca local e repete
perturbações seguidas de busca local até o limite de 30 segundos.

## Execução

Dentro da pasta `codigo_base`:

```bash
python main.py regular-1000-1 ils
```

O terceiro argumento é opcional e permite usar um limite menor para testes:

```bash
python main.py regular-1000-1 ils 5
```

Mesmo que seja informado um valor maior, o algoritmo limita a execução a 30
segundos.

## Questões para reflexão

1. O ILS pode obter resultados melhores que a busca local simples, pois a
   perturbação permite escapar de ótimos locais e explorar outras regiões do
   espaço de soluções.
2. Sim. Execuções diferentes podem produzir soluções finais diferentes porque
   a perturbação escolhe aleatoriamente quantas arestas remover e um dos três
   melhores vizinhos durante a reconstrução do caminho.
