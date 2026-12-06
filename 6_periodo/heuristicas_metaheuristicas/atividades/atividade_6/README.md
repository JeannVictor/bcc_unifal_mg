# Atividade 6 - Algoritmo genético para o caminho mais longo

Foi implementado um algoritmo genético para o problema do caminho mais longo.
Cada indivíduo da população representa um caminho simples e válido do grafo.

O algoritmo utiliza seleção por torneio, cruzamento em um vértice comum,
mutação por reconstrução do final do caminho e elitismo. A execução é limitada
a no máximo 30 segundos.

Esta atividade também mantém os algoritmos desenvolvidos nas atividades
anteriores:

- heurística construtiva;
- verificação e reparo de soluções;
- busca local;
- VND;
- ILS;
- algoritmo genético.

## Estrutura

- `caminhoMaisLongo.pdf`: definição do problema;
- `codigo_base/main.py`: execução dos algoritmos;
- `codigo_base/heuristics.py`: implementação das heurísticas e metaheurísticas;
- `codigo_base/teste.py`: testes dos algoritmos;
- `codigo_base/instancias`: instâncias fornecidas;
- `codigo_base/gerador_de_instancias`: gerador de novas instâncias.

## Instalação

Dentro da pasta `codigo_base`:

```bash
python -m pip install -r requirements.txt
```

## Execução

Para executar o algoritmo genético:

```bash
python main.py regular-1000-1 genetico
```

O terceiro argumento é opcional e permite utilizar um limite menor para testes:

```bash
python main.py regular-1000-1 genetico 5
```

Mesmo que seja informado um valor maior, o algoritmo limita a execução a 30
segundos.

Os algoritmos anteriores continuam disponíveis:

```bash
python main.py regular-1000-1 construtiva
python main.py regular-1000-1 local
python main.py regular-1000-1 vnd
python main.py regular-1000-1 ils 5
```

Para executar os testes do algoritmo genético:

```bash
python teste.py --metodo genetico --instancia regular-1000-1 --tempo 5
```

Também é possível comparar todos os métodos:

```bash
python teste.py --metodo todos --instancia regular-1000-1 --tempo 5
```

## Questões para reflexão

1. O algoritmo genético consegue explorar várias regiões do espaço de soluções
   ao mesmo tempo, enquanto as buscas locais normalmente trabalham sobre uma
   única solução. Por outro lado, a busca local pode ser mais rápida para
   melhorar uma solução específica.
2. Sim. Execuções diferentes podem produzir soluções finais diferentes por
   causa da geração aleatória da população, da seleção dos pais, do cruzamento
   e da mutação.
