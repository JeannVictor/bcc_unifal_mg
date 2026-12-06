# Programação Lógica

> 3º período · 2025/1

Introdução ao paradigma lógico com **Prolog**: em vez de descrever *como* resolver um problema, descrevem-se fatos e regras, e o interpretador encontra as respostas por unificação e *backtracking*. A disciplina parte da lógica de primeira ordem, passa por recursão e manipulação de listas e termina com busca em espaço de estados (base de muitos problemas de IA).

## Organização

| Pasta | Conteúdo |
|---|---|
| [atividades/exercicios_slides/](atividades/exercicios_slides/) | Exercícios propostos nas notas de aula ([linguagem_prolog.pdf](referencias/linguagem_prolog.pdf)), um por arquivo. |
| [atividades/exercicio_sala/](atividades/exercicio_sala/) | Atividade feita em sala (enunciado + solução). |
| [listas/](listas/) | Enunciados das listas 1 e 2. |
| [listas/resolucoes/](listas/resolucoes/) | Uma questão por arquivo (`1.pl`, `2.pl`, …) para cada lista. |
| [provas/](provas/) | Resoluções das provas 1 e 2 de 2025. |
| [trabalhos/](trabalhos/) | **Missionários e canibais generalizado**: resolve o problema para qualquer número de missionários/canibais e qualquer capacidade de barco, representando estados como `[M, C, Margem]` e buscando a sequência de travessias válida. |
| [referencias/](referencias/) | Slides de lógica de primeira ordem, notas de aula de Prolog, notas sobre busca em espaço de estados (IME-USP), o livro *Logic Programming with Prolog* (Bramer) e notas do ILLC. |

## Como rodar

```bash
swipl arquivo.pl
?- predicado(argumentos).
```

[← 3º período](../README.md)
