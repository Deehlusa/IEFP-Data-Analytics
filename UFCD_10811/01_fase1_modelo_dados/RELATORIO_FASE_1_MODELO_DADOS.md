# Relatório Técnico: Fase 1 – Conceção do Modelo de Dados
**UC10811 – Projeto de Análise de Dados**  
**Formadora:** Sónia Rodrigues Martins  
**Formando:** André  

---

## 1. Problema de Negócio e Enquadramento

Este projeto analisa as vendas de uma loja online com entregas em Portugal continental e ilhas, com registos entre janeiro de 2022 e junho de 2026 e valores expressos em euros.

O desafio central colocado pela empresa reside no facto de muitos clientes fazerem apenas uma compra e não voltarem. A administração quer saber:
1. Quem são estes clientes e quais os seus hábitos de compra;
2. Que fatores (prazos de entrega, valor dos portes, categorias ou regiões) afetam a satisfação e a recompra;
3. Se é possível prever que clientes voltarão a comprar nos 6 meses seguintes.

Nesta primeira fase, o trabalho consistiu em analisar as fontes de dados fornecidas, desenhar o modelo relacional em diagrama ER e criar a base de dados no SQLite.

---

## 2. Estrutura do Modelo Relacional

A partir dos ficheiros CSV disponíveis na pasta de dados, foram identificadas 8 tabelas:

* **customers:** Dados de localização dos clientes. O campo `customer_id` serve de chave de transação e `customer_unique_id` identifica a pessoa física, permitindo cruzar compras repetidas do mesmo cliente.
* **orders:** Registo de cada pedido, com estados e datas das etapas de entrega.
* **order_items:** Itens comprados em cada encomenda, associando produto, preço e portes.
* **order_payments:** Formas de pagamento utilizadas e número de prestações.
* **order_reviews:** Avaliações de 1 a 5 dadas pelos clientes após a entrega.
* **products:** Catálogo de produtos com categoria e peso.
* **sellers:** Vendedores parceiros e respetivo distrito.
* **product_category_name_translation:** Tradução das categorias de português para inglês.

### Relações e Cardinalidades
* **customers para orders (1 : N):** Um cliente pode fazer várias encomendas ao longo do tempo.
* **orders para order_items (1 : N):** Uma encomenda pode ter um ou vários itens.
* **orders para order_payments (1 : N):** O pagamento pode ser feito de uma só vez ou com métodos combinados.
* **orders para order_reviews (1 : 1):** Cada encomenda recebe no máximo uma avaliação.
* **products para order_items (1 : N):** O mesmo produto pode ser vendido em encomendas diferentes.
* **sellers para order_items (1 : N):** Um vendedor expede itens para várias encomendas.
* **product_category_name_translation para products (1 : N):** Uma categoria agrupa vários produtos.

---

## 3. Diagrama Entidade-Relação (ERD)

O diagrama foi desenhado em notação 2D com caixas retangulares, indicando as chaves primárias (PK) e estrangeiras (FK), bem como as linhas de relacionamento com cardinalidades.

* Imagem: `01_diagrama_er_relacional.png`
* Vetorial: `01_diagrama_er_relacional.svg`

---

## 4. Criação da Base de Dados (SQLite)

As tabelas foram criadas no ficheiro `ecommerce.db` através do script SQL `03_script_criacao_bd.sql`.

Durante a carga dos dados, verificou-se uma situação prática no ficheiro `olist_order_reviews_dataset.csv`, onde existiam linhas repetidas com o mesmo `review_id`. Esses duplicados foram filtrados para respeitar a chave primária da tabela.

A integridade referencial foi verificada no SQLite através de `PRAGMA foreign_key_check;`, sem registo de qualquer erro ou chave órfã.
