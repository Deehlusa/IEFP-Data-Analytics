# Relatório Técnico: Fase 2 – Integração de Dados de Diversas Fontes
**UC10811 – Projeto de Análise de Dados**  
**Formadora:** Sónia Rodrigues Martins  
**Formando:** André  

---

## 1. O que foi feito nesta fase

Depois de termos o modelo relacional criado na Fase 1, nesta Fase 2 juntámos as 8 tabelas num formato analítico para podermos trabalhar os dados nas fases seguintes.

Como o objetivo do projeto é estudar o comportamento dos clientes e a recompra, preparámos duas tabelas com níveis de detalhe diferentes:
* **Tabela de Encomendas:** uma linha por cada pedido, com a informação do cliente, valores de produtos e portes, datas e prazos de entrega, forma de pagamento e nota de avaliação.
* **Tabela de Clientes:** uma linha por cada cliente único, resumindo o histórico de compras, gastos acumulados, ticket médio e se voltou a comprar.

---

## 2. Principais decisões na junção das tabelas

Ao cruzar os dados, tivemos de resolver três situações práticas:

1. **Vários itens na mesma encomenda:**  
   Uma encomenda pode ter vários produtos diferentes. Se fizéssemos um join direto entre encomendas e itens, a mesma encomenda aparecia repetida várias vezes. Para evitar isso, agregámos primeiro os itens por encomenda (somando o valor dos produtos, o valor dos portes e guardando a categoria principal), ficando com uma linha por encomenda antes de juntar à tabela principal.

2. **Pagamentos parcelados ou combinados:**  
   Algumas encomendas têm mais do que um registo de pagamento ou pagamentos a prestações. Agrupámos os pagamentos por encomenda para somar o valor total pago, o método principal e o número máximo de prestações.

3. **Avaliações em falta:**  
   Nem todos os clientes avaliam a encomenda depois de a receberem. Usámos um `LEFT JOIN` para garantir que nenhuma encomenda era excluída da análise por não ter avaliação. Nesses casos, o campo da nota fica vazio para ser tratado na fase de limpeza.

---

## 3. Verificações de integridade e prazos de entrega

A junção começou na tabela de encomendas e foi ligando sucessivamente os clientes, os itens agregados, os pagamentos e as avaliações. 

Em cada passo no notebook, confirmámos que o número de encomendas se manteve sempre exatamente o mesmo, sem perder pedidos nem criar linhas duplicadas.

Com as datas reunidas na mesma tabela, calculámos três variáveis de prazos:
* **Prazo real de entrega:** dias que demorou entre a compra e a chegada ao cliente.
* **Prazo previsto:** dias estimados comunicados no momento da compra.
* **Atraso de entrega:** dias de atraso caso a encomenda tenha chegado depois da data prevista (ou 0 se foi entregue a tempo).

---

## 4. Tabelas Analíticas Finais

### Tabela de Encomendas (`tabela_analitica_encomendas.csv`)
Reúne os dados de cada pedido para permitir analisar o que afeta a satisfação e os prazos de entrega:
* Identificadores da encomenda e do cliente;
* Distrito e concelho de entrega;
* Estado da encomenda e datas;
* Quantidade de artigos, subtotal de produtos, portes e valor total;
* Categoria principal e método de pagamento;
* Prazos de entrega, atrasos e nota de avaliação.

### Tabela de Clientes (`tabela_analitica_clientes.csv`)
Agrupa as compras por cada cliente físico para servir de base à segmentação e previsão de recompra:
* Identificador persistente do cliente;
* Total de encomendas feitas e quantidade de artigos comprados;
* Total gasto na loja e ticket médio por compra;
* Média das avaliações deixadas;
* Data da primeira compra e da última compra;
* Indicador de cliente recorrente (comprou mais de uma vez).

---

## 5. Ficheiros Entregues

Na pasta `entregaveis_fase2`:
* **Notebook Jupyter (`01_notebook_integracao.ipynb`):** código com os passos de importação, junção, validação e exportação.
* **Ficheiros CSV:** `tabela_analitica_encomendas.csv` e `tabela_analitica_clientes.csv`.
* **Base de dados SQLite:** as duas tabelas analíticas foram também gravadas no ficheiro `ecommerce.db` para podermos consultá-las facilmente no Beekeeper Studio.
