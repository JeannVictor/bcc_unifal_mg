# Projeto 3 — Plataforma de vendas com Kafka e Spark

**Disciplina:** DCE540 — Computação Paralela (2026/2)
**Prazo de entrega:** sexta-feira, 4 de dezembro de 2026, 23:59

---

## Contexto

Uma loja virtual publica cada venda como um evento no Kafka. A diretoria quer duas coisas: um painel que mostre o que está acontecendo agora e relatórios históricos confiáveis, e os números dos dois precisam bater entre si.

O grupo (até 3 alunos) é a equipe de dados da loja. Vocês recebem um fluxo de eventos real o bastante para ter problemas: mensagens repetidas, campos vazios, JSON quebrado, eventos que chegam atrasados e alguns produtos que vendem muito mais que os outros. Cabe ao grupo decidir como tratar cada um deles, justificar a decisão e mostrar que o resultado funciona.

O projeto usa apenas o que vimos nas aulas 1 a 4: Spark em modo local, leitura do Kafka em lote e em streaming, janelas e watermark, checkpoint, Parquet e particionamento, joins, desempenho e skew.

## O que o kit fornece

O kit traz o ambiente e a fonte de dados; todo o processamento é do grupo.

- `docker-compose.yml`: Kafka e Kafka UI, como nas aulas (porta 9094 para o Spark, 8080 para a interface).
- `produtor_vendas.py`: publica os eventos de venda no tópico `vendas`. Aceita o número de eventos e a velocidade de envio, e pode ser executado mais de uma vez.
- `dados/catalogo_produtos.csv`: SKU, nome, categoria e preço de cada produto.
  Para testar o código sem o Kafka, o grupo pode gerar um arquivo CSV com os mesmos eventos e o tamanho que quiser (`python produtor_vendas.py --csv dados/vendas.csv --n 20000`; ver o README). **O trabalho entregue deve ler do tópico `vendas`.**
- `requirements.txt` e `README.md` com a preparação do ambiente.
- `RELATORIO_MODELO.md`: roteiro do relatório.

Cada evento é um JSON com: identificador do evento, pedido, SKU, quantidade, preço unitário, cliente, canal (`site`, `app` ou `loja`), forma de pagamento, status (`pago`, `cancelado` ou `devolvido`), desconto, frete, estado (UF) e horário em que a venda ocorreu. Nem todo evento chega perfeito; descobrir como são os defeitos faz parte do trabalho.

## O que o grupo deve construir

Quatro entregas técnicas, que devem ser executadas a partir de **um único notebook**.

1. **Ingestão e limpeza.** Ler o tópico `vendas` e gravar no disco um conjunto de dados limpo em Parquet, pronto para consultas.
2. **Painel em tempo real.** Uma consulta em streaming que mostre as vendas por janela de tempo (por exemplo, faturamento e itens vendidos por categoria), com checkpoint para poder reiniciar sem perder nem repetir dados.
3. **Relatórios históricos.** Consultas sobre o Parquet que respondam, no mínimo, às perguntas:
   - quais são os produtos mais vendidos;
   - como evolui o faturamento por dia e por categoria;
   - como ele se distribui por canal e por estado;
   - quais clientes mais compram.
4. **Conferência e desempenho.** Mostrar que o painel e os relatórios concordam (e explicar as diferenças, se houver) e comparar o desempenho de duas configurações em pelo menos duas consultas (ver exemplos abaixo).

### Exemplos de comparações de desempenho

O grupo escolhe pelo menos duas, ou propõe outra. Em cada uma, compare a configuração padrão do Spark com a ajustada, repita a medição (**mediana de 3 a 5 execuções, depois de uma execução de aquecimento**) e explique o resultado com o plano (`explain()`) ou com a Spark UI.

- Ler o mesmo conjunto em JSON e em Parquet: tempo e tamanho em disco.
- Alterar `spark.sql.shuffle.partitions` (o padrão é 200) em uma agregação, por exemplo o ranking de clientes.
- Juntar as vendas com o catálogo com e sem broadcast.
- Gravar o Parquet em muitos arquivos pequenos e em poucos arquivos maiores.
- Repetir uma consulta com e sem cache.
- Consultar um dia do Parquet com e sem `partitionBy`; o resultado pode surpreender.
- Comparar `local[1]`, `local[2]` e `local[4]` e calcular o speedup.
- Repetir uma consulta com 20 mil, 100 mil e 300 mil eventos.

Em um computador pessoal, com poucos dados, um ganho pequeno ou nenhum ganho é um resultado válido, se estiver medido e explicado. Para esta parte, o grupo pode publicar mais eventos (por exemplo, `--n 3000000`), lembrando que isso ocupa mais disco e demora mais.

## Decisões que cabem ao grupo

O enunciado não diz como fazer. Estas são as decisões que o grupo deve tomar e registrar no relatório, com o motivo e o que foi descartado.

| Tema                    | Pergunta que o grupo precisa responder |
|-------------------------|----------------------------------------|
| Dados defeituosos       | O que é evento inválido? Descartar, corrigir ou guardar à parte? E vendas canceladas ou devolvidas: contam no faturamento? |
| Repetições              | Como identificar a mesma venda enviada duas vezes e qual cópia vale? |
| Atrasos                 | Qual watermark usar? O que se perde e o que se ganha com ele? |
| Janelas e modo de saída | Qual tamanho de janela e qual output mode atendem ao painel? |
| Armazenamento           | Quais colunas de particionamento? Quantos arquivos pequenos aceitar? |
| Produtos populares      | Alguns SKUs concentram as vendas: isso causa problema? Como tratar? |
| Consistência            | Streaming e lote devem dar o mesmo total? Se não, por quê? |
| Desempenho              | O que medir, o que melhorar e como provar que melhorou? |

Não há resposta única. Uma boa decisão é aquela que o grupo consegue defender com números.

## Regras, entrega e relatório

O grupo tem até 3 integrantes e entrega, em um único `.zip` chamado `grupoN_dce540_vendas.zip`, **somente**:

- os **códigos-fonte** (notebook e, se o grupo preferir, módulos `.py`);
- o **relatório** em PDF, com até 6 páginas.

O notebook deve executar o projeto de ponta a ponta, na ordem, a partir do kit e de um tópico `vendas` recém-criado, sem ajustes manuais. **Não entreguem** dados gerados, Parquet, checkpoints nem o ambiente virtual.

O relatório deve conter:

- a arquitetura adotada (um diagrama simples basta);
- cada decisão da tabela acima com sua justificativa;
- os resultados com números (contagens, totais, tempos);
- as dificuldades encontradas;
- a divisão de tarefas entre os integrantes.

O modelo em `RELATORIO_MODELO.md` é apenas um roteiro.

Todos os integrantes devem saber explicar qualquer parte do trabalho.

## Avaliação

A nota pesa mais a qualidade das decisões e das evidências do que a quantidade de código.

| Critério                                                               | Pontos |
|------------------------------------------------------------------------|-------:|
| Ingestão e limpeza: dados defeituosos tratados e decisões justificadas | 25     |
| Painel em streaming: janelas, watermark e checkpoint funcionando       | 25     |
| Relatórios históricos corretos e conferidos com o painel               | 30     |
| Desempenho e relatório: medições explicadas e texto claro              | 20     |

O notebook será executado do zero pelo professor; se não rodar, os critérios técnicos são avaliados só pelo relatório, com nota reduzida.
