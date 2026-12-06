# Bacharelado em Ciência da Computação — UNIFAL-MG

Acervo da minha graduação em Ciência da Computação na Universidade Federal de Alfenas, iniciada em 2024. Reúne, disciplina por disciplina, os materiais de aula, listas e resoluções, provas usadas como estudo, códigos, trabalhos práticos e alguns livros de revisão escritos a partir das aulas.

A ideia é que cada pasta se explique sozinha: o README de cada período resume o semestre, e o README de cada disciplina conta do que ela trata, quais temas foram vistos e o que há em cada subpasta.

## Períodos

| Período | Semestre | Foco |
|---|---|---|
| [1º período](1_periodo/) | 2024/1 | Programação em C, lógica digital e base matemática. |
| [2º período](2_periodo/) | 2024/2 | Estruturas de dados, arquitetura de computadores, Cálculo I e Álgebra Linear. |
| [3º período](3_periodo/) | 2025/1 | Paradigmas (OO, funcional, lógico), grafos e complexidade, matemática discreta. |
| [4º período](4_periodo/) | 2025/2 | Banco de dados, engenharia de software, sistemas operacionais, computação gráfica e compiladores. |
| [5º período](5_periodo/) | 2026/1 | Redes, IA, processamento de imagens, cálculo numérico e segurança de sistemas. |
| [6º período](6_periodo/) | 2026/2 | Desempenho, computação distribuída, meta-heurísticas e web *full-stack* — **em andamento**. |

## Destaques

Alguns trabalhos maiores, para quem quiser ir direto ao código:

| Projeto | Disciplina | Tecnologias |
|---|---|---|
| [Códigos de estruturas de dados](2_periodo/aeds_ii_teoria/codigos/) | AEDS II | C |
| [Compilador da linguagem Simples](4_periodo/teoria_linguagens_compiladores/trabalhos/trabalho_final/) | Compiladores | C, Flex, Bison |
| [Simulador de FAT](4_periodo/sistemas_operacionais/trabalhos/trabalho_sistemas_operacionais/) | Sistemas Operacionais | C |
| [MadBots](4_periodo/computacao_grafica/trabalhos/trabalho_final/) | Computação Gráfica | Godot, C# |
| [Blue Velvet Music Store](4_periodo/gestao_ciclo_vida/trabalhos/trabalho_final/) | Gestão do Ciclo de Vida | Spring Boot, MySQL |
| [Go-Back-N](5_periodo/rede_computadores/trabalhos/trabalho_redes/) | Redes | Java |
| [Coin Converter](5_periodo/gestao_projetos/trabalhos/trabalho_final/) | Gestão de Projetos | Spring Boot, Docker |
| [Pipeline de ML — Wine Quality](5_periodo/inteligencia_artificial/trabalhos/trabalho_final/) | Inteligência Artificial | Python, scikit-learn |
| [Reading Tracker](6_periodo/programacao_web/trabalhos/trabalho_2/) | Programação Web | Spring Boot, JavaScript |

## Como as disciplinas são organizadas

Nem toda disciplina tem todas as pastas, mas quando existem elas seguem sempre o mesmo nome e significado:

| Pasta | O que contém |
|---|---|
| `aulas/` | Material apresentado em aula (slides, notas de aula, roteiros); às vezes dividido por semana. |
| `listas/` | Enunciados das listas de exercícios. |
| `listas/resolucoes/` | Minhas resoluções dessas listas. |
| `atividades/` | Exercícios práticos feitos em aula ou laboratório. |
| `codigos/` | Implementações de apoio ao conteúdo. |
| `trabalhos/` / `projetos/` | Trabalhos avaliativos, cada um com README próprio quando envolve código. |
| `provas/` | Provas (inclusive de anos anteriores) usadas como preparação. |
| `resumos/` | Resumos e transcrições para revisão. |
| `referencias/` | Livros, apostilas e artigos de consulta. |
| `livro/` | Livro autoral de revisão da disciplina (PDF + Markdown + LaTeX). |

## Convenções

- Nomes de pastas e arquivos em **minúsculas com `_`** no lugar de espaços (`aula_01.pdf`, `trabalho_final/`).
- Números com dois dígitos (`aula_01`, `semana_09`) para manter a ordem correta na listagem.
- **Exceção:** arquivos cujo nome é exigido por uma linguagem ou ferramenta mantêm o formato original — classes Java (`CustomerDAO.java`), `META-INF/`, `docker-compose.yml`, `gradle-wrapper.jar`, assets de projetos Godot etc. Renomeá-los quebraria a compilação.
- Ambientes virtuais, caches, credenciais e arquivos gerados na compilação não são versionados (ver `.gitignore`).

## Licença e autoria

O conteúdo autoral deste repositório — códigos, resoluções, resumos, relatórios, projetos e livros identificados como autorais — está sob a [Licença MIT](LICENSE).

Slides, enunciados, provas, livros e artigos produzidos por professores, pela universidade ou por terceiros **não** são cobertos por essa licença: estão aqui apenas para estudo e registro acadêmico, sem fins comerciais, e a autoria permanece de seus respectivos donos. Se você é autor ou titular de algum desses materiais e deseja a remoção, abra uma *issue* que ele será retirado.
