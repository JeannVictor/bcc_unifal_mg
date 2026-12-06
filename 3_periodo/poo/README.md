# Programação Orientada a Objetos

> 3º período · 2025/1

Orientação a objetos com **Java**: classes, objetos, encapsulamento, construtores, arrays, herança e polimorfismo, além do uso de JDK e Maven para organizar projetos. Boa parte do estudo é feita por uma série de vídeo-aulas (*Java SE Fundamentos*), complementada por laboratórios práticos em que um mesmo sistema bancário vai evoluindo a cada aula.

## Organização

| Pasta | Conteúdo |
|---|---|
| [videos/](videos/) | `resumo.txt` com anotações episódio a episódio da série de vídeo-aulas e, em `codigo/`, o código escrito acompanhando cada episódio. |
| [atividades/](atividades/) | Laboratórios 1 a 10: enunciados e projetos Maven com as soluções (detalhes no README da pasta). |
| [listas/](listas/) | Exercícios para casa: instalação de JDKs (l1), primeiro programa por linha de comando (l2), série de vídeos partes 1 e 2 (l3, l4), arrays (l5) e herança/polimorfismo (l6). |
| [listas/resolucoes/](listas/resolucoes/) | Respostas das listas 1 e 2. |

## Como rodar um laboratório

Entre na pasta que contém o `pom.xml` e use:

```bash
mvn compile
mvn exec:java -Dexec.mainClass="org.example.NomeDaClasse"
```

[← 3º período](../README.md)
