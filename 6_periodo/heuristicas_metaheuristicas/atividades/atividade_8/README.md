# Atividade 8 - NSGA-II BRKGA para o caminho mais longo bi-objetivo

Foi implementado um algoritmo **NSGA-II BRKGA** para a variante bi-objetivo do
problema do caminho mais longo. Cada aresta possui dois pesos e o objetivo é
maximizar, ao mesmo tempo, a soma dos dois pesos do caminho. Em vez de uma
única solução, o algoritmo devolve uma aproximação da fronteira de Pareto.

O algoritmo parte do BRKGA da atividade anterior:

- cada cromossomo tem uma chave aleatória para cada vértice e uma chave extra,
  que define o quanto cada peso influencia a escolha do próximo vértice no
  decodificador;
- a elite é escolhida pela ordenação por não dominância e pela distância de
  aglomeração do NSGA-II;
- a população também recebe mutantes e filhos do cruzamento enviesado entre
  um pai da elite e outro do restante da população;
- todas as soluções não dominadas encontradas são guardadas em um arquivo, que
  forma a fronteira final.

A execução é limitada a no máximo 30 segundos.

Também foi gerado um novo conjunto de instâncias com dois pesos por aresta,
utilizando o gerador atualizado. As instâncias seguem os mesmos tipos e
tamanhos das atividades anteriores (`completo`, `regular` e `udg`).

Esta atividade também mantém os algoritmos desenvolvidos nas atividades
anteriores, que utilizam somente o primeiro peso:

- heurística construtiva;
- verificação e reparo de soluções;
- busca local;
- VND;
- ILS;
- algoritmo genético;
- BRKGA.

## Estrutura

- `caminhoMaisLongo.pdf`: definição do problema;
- `codigo_base/main.py`: execução dos algoritmos;
- `codigo_base/heuristics.py`: implementação das heurísticas e metaheurísticas;
- `codigo_base/teste.py`: testes, comparação e gráficos dos algoritmos;
- `codigo_base/instancias`: instâncias bi-objetivo;
- `codigo_base/gerador_de_instancias`: gerador de instâncias com dois pesos.

## Instalação

Dentro da pasta `codigo_base`:

```bash
python -m pip install -r requirements.txt
```

## Geração de instâncias

O gerador agora escreve dois pesos por aresta (`u v peso1 peso2`):

```bash
python gerador_de_instancias/generator.py regular 1000 5 > instancias/regular-1000-1
python gerador_de_instancias/generator.py udg_u 1000 20 > instancias/udg-1000-1
python gerador_de_instancias/generator.py complete 1000 > instancias/completo-1000-1
```

## Execução

Para executar o NSGA-II BRKGA:

```bash
python main.py regular-1000-1 nsga2
```

O terceiro argumento é opcional e permite utilizar um limite menor para testes:

```bash
python main.py regular-1000-1 nsga2 5
```

Ao final, são exibidos os dois pesos de cada solução da fronteira de Pareto.

Os algoritmos anteriores continuam disponíveis:

```bash
python main.py regular-1000-1 construtiva
python main.py regular-1000-1 local
python main.py regular-1000-1 vnd
python main.py regular-1000-1 ils 5
python main.py regular-1000-1 genetico 5
python main.py regular-1000-1 brkga 5
```

Para executar os testes do NSGA-II BRKGA e salvar os gráficos das fronteiras:

```bash
python teste.py --metodo nsga2 --instancia completo-1000-1 --tempo 10 --repeticoes 3 --graficos
```

Também é possível comparar todos os métodos:

```bash
python teste.py --metodo todos --instancia regular-1000-1 --tempo 5 --graficos
```

Os gráficos são salvos na pasta `codigo_base/graficos`.

## Questões para reflexão

1. A comparação é feita pelo **hipervolume**, que mede a área do espaço de
   objetivos dominada pela fronteira em relação ao ponto de referência
   `(0, 0)`. Quanto maior o hipervolume, melhor a fronteira, pois ela está mais
   próxima do ótimo e cobre melhor os dois objetivos. Os métodos mono-objetivo
   geram um único ponto, então também podem ser comparados pelo hipervolume.
   O teste mostra ainda a quantidade de soluções da fronteira, o maior valor
   obtido em cada peso e se todas as soluções são caminhos válidos.
2. Sim. Com a opção `--graficos`, o `teste.py` plota cada fronteira de Pareto
   com o peso 1 no eixo x e o peso 2 no eixo y. As fronteiras de repetições
   diferentes aparecem no mesmo gráfico como linhas, e as soluções dos métodos
   mono-objetivo aparecem como pontos, o que facilita a comparação visual.
