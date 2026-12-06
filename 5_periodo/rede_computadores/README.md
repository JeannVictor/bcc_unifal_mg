# Redes de Computadores

> 5º período · 2026/1

Funcionamento da Internet de cima para baixo (abordagem *top-down* do Kurose): começa nas aplicações que o usuário vê (HTTP, DNS), desce para a camada de transporte (como TCP garante entrega confiável e controla congestionamento) e chega à camada de rede (roteadores, endereçamento IP, sub-redes e NAT).

## Conteúdos das aulas

| Aula | Tema |
|---|---|
| 01 | Estrutura da Internet, protocolos, serviços orientados ou não à conexão |
| 02 | Atrasos: processamento, fila, transmissão e propagação |
| 03–08 | Camada de aplicação: cliente/servidor e P2P, HTTP (histórico, HTTP/2, métodos), proxy, GET condicional, FTP e DNS |
| 09 | Camada de transporte: multiplexação e UDP |
| 10 | Transferência confiável: Go-Back-N e Selective Repeat |
| 11–12 | TCP: estrutura do segmento e controle de congestionamento |
| 13 | Camada de rede: funções e arquitetura de um roteador |
| 14–15 | Endereçamento IP: sub-redes, CIDR, NAT e exercícios |

## Organização

| Pasta | Conteúdo |
|---|---|
| [slides/flavio/](slides/flavio/) | Slides das aulas acima. |
| [slides/kurose/](slides/kurose/) | Slides oficiais do livro para o capítulo 3 (camada de transporte). |
| [provas/](provas/) | Provas de anos anteriores separadas em `prova_1/`, `prova_2/` e `prova_3/`. |
| [resumos/](resumos/) | Resumos de estudo para a P1 e a P2. |
| [referencias/](referencias/) | Livro do Kurose (8ª ed.) e artigos sobre os algoritmos de congestionamento BIC e CUBIC. |
| [trabalhos/trabalho_redes/](trabalhos/trabalho_redes/) | **Go-Back-N em Java**: emissor e receptor em processos separados transferem imagens por uma rede simulada com perdas; inclui testes de desempenho, gráficos e relatório técnico. |

[← 5º período](../README.md)
