# Códigos — AEDS II (Teoria)

Implementações em C das estruturas de dados vistas nas aulas teóricas. Cada arquivo é autocontido (tem seu próprio `main`) e, em geral, gera dados aleatórios para demonstrar as operações. Para rodar qualquer um:

```bash
gcc arquivo.c -o programa && ./programa
```

A ordem abaixo segue a ordem das [aulas](../slides/).

---

## 1. Listas lineares — alocação sequencial (vetores)

Na alocação sequencial os elementos ficam em posições contíguas de um vetor de tamanho fixo. Acesso por índice é O(1), mas inserir ou remover no meio exige deslocar elementos.

| Arquivo | Estrutura / ideia |
|---|---|
| [vetor_sequencial.c](listas_lineares/alocacao_sequencial/vetor_sequencial.c) | Lista em vetor com **busca, inserção e remoção** — mostra o custo de deslocar elementos. |
| [pilha_sequencial.c](listas_lineares/alocacao_sequencial/pilha_sequencial.c) | **Pilha** (LIFO) em vetor: inserção e remoção sempre no topo. |
| [fila_sequencial.c](listas_lineares/alocacao_sequencial/fila_sequencial.c) | **Fila circular** (FIFO) em vetor: os índices de início e fim avançam com `% M`, reaproveitando as posições liberadas. |

### Buscas em vetor

| Arquivo | Estratégia | Custo |
|---|---|---|
| [busca.c](listas_lineares/alocacao_sequencial/buscas/busca.c) | Busca sequencial percorrendo todo o vetor. | O(n) |
| [busca1.c](listas_lineares/alocacao_sequencial/buscas/busca1.c) | Busca sequencial que para assim que encontra a chave. | O(n) no pior caso |
| [busca_ordenada.c](listas_lineares/alocacao_sequencial/buscas/busca_ordenada.c) | Ordena o vetor e interrompe a busca quando passa do valor procurado. | O(n), mas desiste antes |
| [busca_binaria.c](listas_lineares/alocacao_sequencial/buscas/busca_binaria.c) | Em vetor ordenado, compara com o meio e descarta metade a cada passo. | O(log n) |

## 2. Listas lineares — alocação encadeada (ponteiros)

Cada nó aponta para o próximo, então o tamanho é dinâmico e inserir/remover não desloca nada, mas o acesso deixa de ser direto.

| Arquivo | Estrutura / ideia |
|---|---|
| [simples_encadeada.c](listas_lineares/alocacao_encadeada/simples_encadeada.c) | **Lista simplesmente encadeada ordenada**, com busca que devolve o nó anterior (`ant`) para facilitar inserção e remoção. |
| [duplamente_encadeada.c](listas_lineares/alocacao_encadeada/duplamente_encadeada.c) | **Lista duplamente encadeada circular**: cada nó conhece o anterior e o próximo, permitindo percorrer nos dois sentidos. |
| [pilha_encadeada.c](listas_lineares/alocacao_encadeada/pilha_encadeada.c) | **Pilha** com ponteiro para o topo; empilhar/desempilhar em O(1). |
| [fila_encadeada.c](listas_lineares/alocacao_encadeada/fila_encadeada.c) | **Fila** com ponteiros para início e fim; insere no fim e remove no início em O(1). |

## 3. Árvores

| Arquivo | Estrutura / ideia |
|---|---|
| [arvore_binaria.c](arvores/arvore_binaria_busca/arvore_binaria.c) | **Árvore binária de busca (ABB)**: inserção, busca recursiva e iterativa (inclusive do nó pai), remoção dos três casos (folha, um filho, dois filhos) e percursos pré-ordem, em ordem e pós-ordem. |
| [arvore_heap.c](arvores/arvore_heap/arvore_heap.c) | **Heap mínimo** armazenado em vetor: os filhos do nó *i* ficam em *2i+1* e *2i+2*; inserção "sobe" o elemento e a remoção do mínimo "desce" a raiz até restaurar a propriedade de heap. |
| [arvore_partilha.c](arvores/arvore_partilha/arvore_partilha.c) | **Árvore de partilha**: constrói uma árvore binária a partir de valores ordenados com frequências de acesso, colocando os mais acessados perto da raiz. O [artigo original](arvores/arvore_partilha/arvore_binaria_partilha_paper_original.pdf) está na pasta. |

As árvores balanceadas (AVL, rubro-negra) e a árvore B são estudadas nos [slides](../slides/) e implementadas na prática no [trabalho 2 de AEDS II — Prática](../../aeds_ii_pratica/trabalhos/trabalho_2/).

## 4. Tabela hash

| Arquivo | Estrutura / ideia |
|---|---|
| [tabela_hash.c](tabela_hash/tabela_hash.c) | Tabela hash com **endereçamento aberto** guardando registros de estudantes. Implementa três funções de hash (**divisão**, **multiplicação** e **dobra**) e três formas de tratar colisões (**sondagem linear**, **sondagem quadrática** e **hash duplo**). O PDF ao lado é o material da aula. |

## 5. Ordenação

| Arquivo | Algoritmo | Complexidade |
|---|---|---|
| [bubble_sort.c](ordenacao/bubble_sort/bubble_sort.c) | **Bubble sort** com parada antecipada quando uma passada não faz trocas. | O(n²), O(n) se já ordenado |
| [merge_sort.c](ordenacao/merge_sort/merge_sort.c) | **Merge sort**: divide o vetor ao meio, ordena cada metade e intercala. | O(n log n), estável |
| [heap_sort.c](ordenacao/heap_sort/heap_sort.c) | **Heap sort**: transforma o vetor num *max-heap* (`heapify`) e extrai o maior repetidamente. | O(n log n), in-place |

[← AEDS II — Teoria](../README.md)
