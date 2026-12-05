# Dicionário de Dados: Fase 1 – Modelação de Dados
**UC10811 – Projeto de Análise de Dados**  
**Formadora:** Sónia Rodrigues Martins  
**Formando:** André  
**Base de Dados:** `ecommerce.db` (SQLite 3)

---

Este documento descreve os campos e tipos de dados das 8 tabelas criadas no SQLite para a loja online em Portugal.

### Convenções
* **PK:** Chave primária (identificador único da linha).
* **FK:** Chave estrangeira (ligação a outra tabela).
* **Obrigatório:** Campo de preenchimento obrigatório (`NOT NULL`).

---

### 1. product_category_name_translation (Categorias)
Mapeamento do nome da categoria em português para inglês.

| Campo | Tipo | Restrição | Descrição |
| :--- | :--- | :--- | :--- |
| `product_category_name` | `TEXT` | `PK` | Nome da categoria em português |
| `product_category_name_english` | `TEXT` | `Obrigatório` | Nome equivalente em inglês |

---

### 2. products (Produtos)
Catálogo de produtos da loja.

| Campo | Tipo | Restrição | Descrição |
| :--- | :--- | :--- | :--- |
| `product_id` | `TEXT` | `PK` | Código identificador do produto |
| `product_category_name` | `TEXT` | `FK` | Categoria do produto |
| `product_weight_g` | `REAL` | - | Peso do artigo em gramas |

---

### 3. customers (Clientes)
Registo de localização dos clientes.

| Campo | Tipo | Restrição | Descrição |
| :--- | :--- | :--- | :--- |
| `customer_id` | `TEXT` | `PK` | Código da sessão/encomenda do cliente |
| `customer_unique_id` | `TEXT` | `Obrigatório` | Código persistente do cliente físico (permite juntar compras repetidas) |
| `customer_zip_code_prefix` | `INTEGER` | `Obrigatório` | Prefixo do código postal |
| `customer_city` | `TEXT` | `Obrigatório` | Concelho ou cidade |
| `customer_state` | `TEXT` | `Obrigatório` | Distrito ou Região Autónoma de Portugal |

---

### 4. sellers (Vendedores)
Comerciantes parceiros responsáveis pelo envio dos produtos.

| Campo | Tipo | Restrição | Descrição |
| :--- | :--- | :--- | :--- |
| `seller_id` | `TEXT` | `PK` | Código do vendedor |
| `seller_zip_code_prefix` | `INTEGER` | `Obrigatório` | Prefixo do código postal |
| `seller_city` | `TEXT` | `Obrigatório` | Localidade do vendedor |
| `seller_state` | `TEXT` | `Obrigatório` | Distrito ou Região Autónoma |

---

### 5. orders (Encomendas)
Registo de cada encomenda e do seu estado ao longo do tempo.

| Campo | Tipo | Restrição | Descrição |
| :--- | :--- | :--- | :--- |
| `order_id` | `TEXT` | `PK` | Código único da encomenda |
| `customer_id` | `TEXT` | `FK` | Cliente associado à encomenda |
| `order_status` | `TEXT` | `Obrigatório` | Estado do pedido (`delivered`, `canceled`, etc.) |
| `order_purchase_timestamp` | `TEXT` | `Obrigatório` | Data e hora em que a compra foi feita |
| `order_approved_at` | `TEXT` | - | Data e hora da aprovação do pagamento |
| `order_delivered_carrier_date` | `TEXT` | - | Data de envio para a transportadora |
| `order_delivered_customer_date` | `TEXT` | - | Data de entrega efetiva ao cliente |
| `order_estimated_delivery_date` | `TEXT` | `Obrigatório` | Data prevista de entrega comunicada ao cliente |

---

### 6. order_items (Itens da Encomenda)
Produtos incluídos em cada encomenda, preços e portes.

| Campo | Tipo | Restrição | Descrição |
| :--- | :--- | :--- | :--- |
| `order_id` | `TEXT` | `PK, FK` | Encomenda a que pertence o item |
| `order_item_id` | `INTEGER` | `PK` | Número do item dentro da mesma encomenda (1, 2, 3...) |
| `product_id` | `TEXT` | `FK` | Produto vendido |
| `seller_id` | `TEXT` | `FK` | Vendedor que expediu o produto |
| `shipping_limit_date` | `TEXT` | `Obrigatório` | Data limite para o vendedor enviar a encomenda |
| `price` | `REAL` | `Obrigatório` | Preço do produto em euros (€) |
| `freight_value` | `REAL` | `Obrigatório` | Custo dos portes em euros (€) |

---

### 7. order_payments (Pagamentos)
Formas de pagamento e parcelamento da encomenda.

| Campo | Tipo | Restrição | Descrição |
| :--- | :--- | :--- | :--- |
| `order_id` | `TEXT` | `PK, FK` | Encomenda liquidada |
| `payment_sequential` | `INTEGER` | `PK` | Número sequencial do pagamento (1 para pagamento único) |
| `payment_type` | `TEXT` | `Obrigatório` | Método (`cartão de crédito`, `MB WAY`, `Multibanco`, etc.) |
| `payment_installments` | `INTEGER` | `Obrigatório` | Número de prestações |
| `payment_value` | `REAL` | `Obrigatório` | Valor pago através deste método (€) |

---

### 8. order_reviews (Avaliações)
Classificação do cliente após receber o pedido.

| Campo | Tipo | Restrição | Descrição |
| :--- | :--- | :--- | :--- |
| `review_id` | `TEXT` | `PK` | Código da avaliação |
| `order_id` | `TEXT` | `FK` | Encomenda avaliada |
| `review_score` | `INTEGER` | `CHECK (1 a 5)` | Nota dada pelo cliente (1 a 5) |
| `review_comment_title` | `TEXT` | - | Título do comentário |
| `review_comment_message` | `TEXT` | - | Texto com a opinião do cliente |
| `review_creation_date` | `TEXT` | `Obrigatório` | Data de envio do pedido de avaliação |
| `review_answer_timestamp` | `TEXT` | `Obrigatório` | Data e hora em que o cliente respondeu |
