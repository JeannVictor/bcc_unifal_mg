# Compilador da linguagem Simples — árvore sintática e geração de código

Trabalho final de Teoria das Linguagens e Compiladores. Parte de um compilador já construído em aula para a linguagem didática **Simples** (palavras-chave em português: `programa`, `inteiro`, `leia`, `escreva`, `enquanto`…) e o modifica em duas etapas, conforme o [enunciado](trabalho.pdf):

1. **Construção da árvore sintática** — em vez de emitir código direto durante a análise, o analisador sintático monta uma árvore que representa a estrutura do programa (declarações, comandos, expressões).
2. **Geração de código** — um percurso nessa árvore produz o código para a **MVS** (Máquina Virtual Simples), uma máquina de pilha usada na disciplina.

A vantagem da árvore é poder percorrer o programa várias vezes (checagem de tipos, geração de código, visualização) sem reanalisar o texto-fonte.

## Arquivos

| Arquivo | Papel no compilador |
|---|---|
| [lexico.l](lexico.l) | Analisador léxico (Flex): transforma o texto em *tokens*. |
| [sintatico.y](sintatico.y) | Analisador sintático (Bison): valida a gramática e monta a árvore. |
| [tree.c](tree.c) | Tipos de nó da árvore sintática e funções para criá-la, percorrê-la e gerar o código MVS. |
| [utils.c](utils.c) | Tabela de símbolos e funções auxiliares. |
| [mvs.c](mvs.c) | Interpretador da MVS, para executar o código gerado. |
| [teste1.simples](teste1.simples) | Programa de teste (fatorial) escrito em Simples. |
| [makefile](makefile) | Gera o compilador (`make`) e limpa os arquivos gerados (`make limpa`). |

## Como usar

Requer `flex`, `bison` e `gcc`.

```bash
make                       # gera o executável ./simples
./simples teste1.simples   # gera teste1.mvs (código) e teste1.dot/.svg (desenho da árvore)
```

O arquivo `.mvs` pode ser executado com o simulador `mvs.c` (fornecido pelo professor).

[← Teoria das Linguagens e Compiladores](../../README.md)
