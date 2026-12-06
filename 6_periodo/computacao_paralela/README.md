# Computação Paralela e Distribuída

> 6º período · 2026/2 · em andamento

Como dividir trabalho entre vários processadores ou máquinas e manter tudo coerente. A teoria cobre a evolução histórica, conceitos e métricas de desempenho de sistemas paralelos e os fundamentos de sistemas distribuídos (arquitetura, processos, comunicação, coordenação, consistência e replicação). A prática vai do **MPI** (programação paralela por troca de mensagens) às plataformas de dados distribuídos **Apache Kafka** e **Apache Spark**.

## Conteúdos das aulas

| Aula | Tema |
|---|---|
| 01–02 | Evolução histórica e introdução à computação paralela e distribuída |
| 03 | Conceitos básicos de computação paralela |
| 04 | Métricas de desempenho em sistemas paralelos |
| 05 | Fundamentos de sistemas distribuídos |
| 06 | Arquitetura de software em sistemas distribuídos |
| 07 | Processos |
| 08 | Comunicação: RPC, mensagens e comunicação em grupo |
| 09 | Coordenação: relógios lógicos, exclusão mútua e eleição de líder |
| 10 | Consistência e replicação |

## Atividades práticas (`atividades/notebooks/`)

| Aula | Assunto |
|---|---|
| 01–03 | MPI: introdução, sincronização e operações coletivas, formas de *send/receive* e medição de tempo. |
| 05–08 | Kafka: introdução, semânticas de entrega (*at-most/at-least/exactly-once*), Avro e Schema Registry, particionamento customizado e streams. |
| 09–12 | Spark: integração com Kafka, *shuffle* e particionamento, Structured Streaming e armazenamento em lote. |

As aulas de Kafka e Spark têm `docker-compose.yml` para subir o ambiente e um README próprio com o passo a passo.

## Outras pastas

| Pasta | Conteúdo |
|---|---|
| [slides/](slides/) | Slides das aulas acima. |
| [listas/](listas/) | Lista de exercícios 1. |
| [provas/](provas/) | P1 de 2026 e gabarito da P1 de 2025. |
| [resumos/](resumos/) | Resumo para a P1 e, em `resumo_p2/`, resumo em LaTeX das aulas 07–11 para a P2 (com simulado). |
| [trabalhos/trabalho_1/](trabalhos/trabalho_1/) | **Mandelbrot com MPI** — notebook que paraleliza o cálculo do conjunto de Mandelbrot, partindo da divisão estática por blocos. |
| [trabalhos/trabalho_2/](trabalhos/trabalho_2/) | **Pedidos com Kafka** — serviços de pedidos, estoque, pagamento e métricas comunicando-se via Kafka, com garantias de entrega, evolução de esquema e logs; inclui relatório. |
| [trabalhos/trabalho_3/](trabalhos/trabalho_3/) | **Vendas com Kafka e Spark**: painel em streaming e relatórios em lote sobre o mesmo tópico, com tratamento de dados defeituosos, conferência entre os dois e medições de desempenho; inclui relatório. |

[← 6º período](../README.md)
