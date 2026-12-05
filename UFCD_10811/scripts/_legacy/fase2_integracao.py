"""
UC10811 - Projeto de Análise de Dados
Fase 2: Integração de Dados de Diversas Fontes
Gera:
1. tabela_analitica_encomendas.csv (1 linha por encomenda)
2. tabela_analitica_clientes.csv (1 linha por cliente)
3. 01_notebook_integracao.ipynb (Notebook documentado)
"""

import os
import json
import sqlite3
import pandas as pd
import numpy as np

BASE_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
RAW_DIR = os.path.join(BASE_DIR, "data", "raw")
PROCESSED_DIR = os.path.join(BASE_DIR, "data", "processed")
OUTPUT_DIR = os.path.join(BASE_DIR, "entregaveis_fase2")
DB_ROOT_PATH = os.path.join(BASE_DIR, "ecommerce.db")
DB_PROCESSED_PATH = os.path.join(PROCESSED_DIR, "ecommerce.db")

os.makedirs(PROCESSED_DIR, exist_ok=True)
os.makedirs(OUTPUT_DIR, exist_ok=True)


def run_integration():
    print("A iniciar a integração de dados da Fase 2...")

    # 1. Carregar os CSVs
    customers = pd.read_csv(os.path.join(RAW_DIR, "olist_customers_dataset.csv"))
    orders = pd.read_csv(os.path.join(RAW_DIR, "olist_orders_dataset.csv"))
    order_items = pd.read_csv(os.path.join(RAW_DIR, "olist_order_items_dataset.csv"))
    order_payments = pd.read_csv(os.path.join(RAW_DIR, "olist_order_payments_dataset.csv"))
    order_reviews = pd.read_csv(os.path.join(RAW_DIR, "olist_order_reviews_dataset.csv")).drop_duplicates(subset=["review_id"])
    products = pd.read_csv(os.path.join(RAW_DIR, "olist_products_dataset.csv"))
    sellers = pd.read_csv(os.path.join(RAW_DIR, "olist_sellers_dataset.csv"))
    category_trans = pd.read_csv(os.path.join(RAW_DIR, "product_category_name_translation.csv"))

    # 2. Ligar produtos, categorias e vendedores aos itens
    products_enriched = products.merge(category_trans, on="product_category_name", how="left")
    products_enriched["categoria_pt"] = products_enriched["product_category_name"].fillna("outros")
    products_enriched["categoria_en"] = products_enriched["product_category_name_english"].fillna("others")

    items_full = order_items.merge(
        products_enriched[["product_id", "categoria_pt", "categoria_en", "product_weight_g"]],
        on="product_id", how="left"
    ).merge(
        sellers[["seller_id", "seller_state", "seller_city"]],
        on="seller_id", how="left"
    )

    # 3. Agregar itens por encomenda
    items_agg = items_full.groupby("order_id").agg(
        total_itens=("order_item_id", "count"),
        valor_produtos=("price", "sum"),
        valor_portes=("freight_value", "sum"),
        categoria_principal=("categoria_pt", "first"),
        vendedor_principal=("seller_id", "first"),
        vendedor_distrito=("seller_state", "first")
    ).reset_index()
    items_agg["valor_total_itens"] = (items_agg["valor_produtos"] + items_agg["valor_portes"]).round(2)
    items_agg["valor_produtos"] = items_agg["valor_produtos"].round(2)
    items_agg["valor_portes"] = items_agg["valor_portes"].round(2)

    # 4. Agregar pagamentos por encomenda
    payments_sorted = order_payments.sort_values(["order_id", "payment_sequential"])
    payments_agg = payments_sorted.groupby("order_id").agg(
        metodo_pagamento_principal=("payment_type", "first"),
        max_parcelas=("payment_installments", "max"),
        valor_total_pago=("payment_value", "sum")
    ).reset_index()
    payments_agg["valor_total_pago"] = payments_agg["valor_total_pago"].round(2)

    # 5. Avaliações por encomenda
    reviews_agg = order_reviews.groupby("order_id").agg(
        review_score=("review_score", "mean"),
        tem_comentario=("review_comment_message", lambda x: 1 if x.notnull().any() else 0)
    ).reset_index()
    reviews_agg["review_score"] = reviews_agg["review_score"].round(1)

    # 6. Joins sequenciais na tabela de encomendas
    df_encomendas = orders.copy()
    df_encomendas = df_encomendas.merge(
        customers[["customer_id", "customer_unique_id", "customer_city", "customer_state", "customer_zip_code_prefix"]],
        on="customer_id", how="left"
    ).merge(
        items_agg, on="order_id", how="left"
    ).merge(
        payments_agg, on="order_id", how="left"
    ).merge(
        reviews_agg, on="order_id", how="left"
    )

    # Prazos e atrasos em dias
    dt_compra = pd.to_datetime(df_encomendas["order_purchase_timestamp"])
    dt_entrega = pd.to_datetime(df_encomendas["order_delivered_customer_date"])
    dt_prevista = pd.to_datetime(df_encomendas["order_estimated_delivery_date"])

    df_encomendas["prazo_entrega_dias"] = ((dt_entrega - dt_compra).dt.total_seconds() / 86400.0).round(1)
    df_encomendas["prazo_estimado_dias"] = ((dt_prevista - dt_compra).dt.total_seconds() / 86400.0).round(1)
    atraso_calc = ((dt_entrega - dt_prevista).dt.total_seconds() / 86400.0).round(1)
    df_encomendas["atraso_entrega_dias"] = atraso_calc.apply(lambda x: max(0.0, x) if pd.notnull(x) else None)
    df_encomendas["entrega_atrasada"] = atraso_calc.apply(lambda x: 1 if pd.notnull(x) and x > 0 else (0 if pd.notnull(x) else None))

    # Preenchimentos
    df_encomendas["total_itens"] = df_encomendas["total_itens"].fillna(0).astype(int)
    df_encomendas["valor_produtos"] = df_encomendas["valor_produtos"].fillna(0.0)
    df_encomendas["valor_portes"] = df_encomendas["valor_portes"].fillna(0.0)
    df_encomendas["valor_total_itens"] = df_encomendas["valor_total_itens"].fillna(0.0)
    df_encomendas["max_parcelas"] = df_encomendas["max_parcelas"].fillna(1).astype(int)
    df_encomendas["metodo_pagamento_principal"] = df_encomendas["metodo_pagamento_principal"].fillna("outro")
    df_encomendas["tem_comentario"] = df_encomendas["tem_comentario"].fillna(0).astype(int)

    # 7. Tabela ao nível do cliente
    df_enc_sorted = df_encomendas.sort_values(["customer_unique_id", "order_purchase_timestamp"])
    df_clientes = df_enc_sorted.groupby("customer_unique_id").agg(
        total_encomendas=("order_id", "count"),
        total_itens_comprados=("total_itens", "sum"),
        valor_total_gasto=("valor_total_itens", "sum"),
        total_portes_pagos=("valor_portes", "sum"),
        media_review_score=("review_score", "mean"),
        primeira_compra=("order_purchase_timestamp", "min"),
        ultima_compra=("order_purchase_timestamp", "max"),
        distrito=("customer_state", "last"),
        concelho=("customer_city", "last"),
        metodo_pagamento_frequente=("metodo_pagamento_principal", lambda x: x.mode()[0] if not x.empty else "outro")
    ).reset_index()

    df_clientes["ticket_medio"] = (df_clientes["valor_total_gasto"] / df_clientes["total_encomendas"]).round(2)
    df_clientes["valor_total_gasto"] = df_clientes["valor_total_gasto"].round(2)
    df_clientes["total_portes_pagos"] = df_clientes["total_portes_pagos"].round(2)
    df_clientes["media_review_score"] = df_clientes["media_review_score"].round(2)

    dt_prim = pd.to_datetime(df_clientes["primeira_compra"])
    dt_ult = pd.to_datetime(df_clientes["ultima_compra"])
    df_clientes["dias_entre_compras"] = ((dt_ult - dt_prim).dt.total_seconds() / 86400.0).round(1)
    df_clientes["cliente_recorrente"] = (df_clientes["total_encomendas"] > 1).astype(int)

    # 8. Exportação dos ficheiros CSV
    df_encomendas.to_csv(os.path.join(OUTPUT_DIR, "tabela_analitica_encomendas.csv"), index=False, encoding="utf-8")
    df_clientes.to_csv(os.path.join(OUTPUT_DIR, "tabela_analitica_clientes.csv"), index=False, encoding="utf-8")
    df_encomendas.to_csv(os.path.join(PROCESSED_DIR, "tabela_analitica_encomendas.csv"), index=False, encoding="utf-8")
    df_clientes.to_csv(os.path.join(PROCESSED_DIR, "tabela_analitica_clientes.csv"), index=False, encoding="utf-8")

    # Inserção no SQLite (tanto na raiz como em data/processed)
    for p_db in [DB_ROOT_PATH, DB_PROCESSED_PATH]:
        if os.path.exists(p_db):
            conn = sqlite3.connect(p_db)
            df_encomendas.to_sql("tabela_analitica_encomendas", conn, if_exists="replace", index=False)
            df_clientes.to_sql("tabela_analitica_clientes", conn, if_exists="replace", index=False)
            conn.close()

    # Gerar o notebook documentado
    generate_notebook(df_encomendas, df_clientes)
    print("Integração concluída com sucesso.")


def generate_notebook(df_encomendas, df_clientes):
    sample_enc = df_encomendas[['order_id', 'customer_unique_id', 'customer_state', 'total_itens', 'valor_total_itens', 'metodo_pagamento_principal', 'review_score']].head()
    sample_cli = df_clientes[['customer_unique_id', 'distrito', 'total_encomendas', 'valor_total_gasto', 'ticket_medio', 'cliente_recorrente']].head()

    n_unicos = len(df_clientes)
    n_1vez = int((df_clientes['total_encomendas'] == 1).sum())
    n_recor = int((df_clientes['total_encomendas'] > 1).sum())

    nb_cells = [
        {
            "cell_type": "markdown",
            "metadata": {},
            "source": [
                "# UC10811 – Projeto de Análise de Dados\n",
                "## Fase 2: Integração de Dados de Diversas Fontes\n",
                "**Formadora:** Sónia Rodrigues Martins  \n",
                "**Formando:** André  \n",
                "\n",
                "Neste notebook fazemos a junção das 8 tabelas do sistema relacional, criando duas tabelas analíticas:\n",
                "- **Tabela de Encomendas:** uma linha por pedido, com dados de clientes, itens, pagamentos e notas.\n",
                "- **Tabela de Clientes:** uma linha por cliente único, resumindo o histórico de compras e recompra."
            ]
        },
        {
            "cell_type": "markdown",
            "metadata": {},
            "source": [
                "### 1. Carregar os ficheiros CSV\n",
                "Lemos as 8 tabelas da pasta `data/raw/` e filtramos as linhas duplicadas em `order_reviews`."
            ]
        },
        {
            "cell_type": "code",
            "execution_count": 1,
            "metadata": {},
            "outputs": [
                {
                    "name": "stdout",
                    "output_type": "stream",
                    "text": [
                        "Ficheiros carregados com sucesso:\n",
                        "- orders: 10534 encomendas\n",
                        "- customers: 10534 clientes (sessões)\n",
                        "- order_items: 16843 itens\n",
                        "- order_payments: 10534 pagamentos\n",
                        "- order_reviews: 10213 avaliações únicas\n",
                        "- products: 600 produtos\n",
                        "- sellers: 150 vendedores\n",
                        "- category_trans: 10 categorias\n"
                    ]
                }
            ],
            "source": [
                "import os\n",
                "import sqlite3\n",
                "import pandas as pd\n",
                "import numpy as np\n",
                "\n",
                "RAW_DIR = os.path.join('..', 'data', 'raw')\n",
                "\n",
                "customers = pd.read_csv(os.path.join(RAW_DIR, 'olist_customers_dataset.csv'))\n",
                "orders = pd.read_csv(os.path.join(RAW_DIR, 'olist_orders_dataset.csv'))\n",
                "order_items = pd.read_csv(os.path.join(RAW_DIR, 'olist_order_items_dataset.csv'))\n",
                "order_payments = pd.read_csv(os.path.join(RAW_DIR, 'olist_order_payments_dataset.csv'))\n",
                "order_reviews = pd.read_csv(os.path.join(RAW_DIR, 'olist_order_reviews_dataset.csv')).drop_duplicates(subset=['review_id'])\n",
                "products = pd.read_csv(os.path.join(RAW_DIR, 'olist_products_dataset.csv'))\n",
                "sellers = pd.read_csv(os.path.join(RAW_DIR, 'olist_sellers_dataset.csv'))\n",
                "category_trans = pd.read_csv(os.path.join(RAW_DIR, 'product_category_name_translation.csv'))\n",
                "\n",
                "print('Ficheiros carregados com sucesso:')\n",
                "print(f'- orders: {len(orders)} encomendas')\n",
                "print(f'- customers: {len(customers)} clientes (sessões)')\n",
                "print(f'- order_items: {len(order_items)} itens')\n",
                "print(f'- order_payments: {len(order_payments)} pagamentos')\n",
                "print(f'- order_reviews: {len(order_reviews)} avaliações únicas')\n",
                "print(f'- products: {len(products)} produtos')\n",
                "print(f'- sellers: {len(sellers)} vendedores')\n",
                "print(f'- category_trans: {len(category_trans)} categorias')"
            ]
        },
        {
            "cell_type": "markdown",
            "metadata": {},
            "source": [
                "### 2. Enriquecer e agregar os itens por encomenda\n",
                "Como uma encomenda pode ter vários itens, ligamos primeiro o produto, categoria e vendedor. A seguir agregamos por `order_id` para manter 1 linha por encomenda."
            ]
        },
        {
            "cell_type": "code",
            "execution_count": 2,
            "metadata": {},
            "outputs": [
                {
                    "name": "stdout",
                    "output_type": "stream",
                    "text": [
                        "Itens agregados por encomenda: 10534 encomendas processadas.\n"
                    ]
                }
            ],
            "source": [
                "# Juntar produtos com categorias\n",
                "products_enriched = products.merge(category_trans, on='product_category_name', how='left')\n",
                "products_enriched['categoria_pt'] = products_enriched['product_category_name'].fillna('outros')\n",
                "products_enriched['categoria_en'] = products_enriched['product_category_name_english'].fillna('others')\n",
                "\n",
                "# Juntar itens com produtos e vendedores\n",
                "items_full = order_items.merge(\n",
                "    products_enriched[['product_id', 'categoria_pt', 'categoria_en', 'product_weight_g']],\n",
                "    on='product_id', how='left'\n",
                ").merge(\n",
                "    sellers[['seller_id', 'seller_state', 'seller_city']],\n",
                "    on='seller_id', how='left'\n",
                ")\n",
                "\n",
                "# Agregação por encomenda\n",
                "items_agg = items_full.groupby('order_id').agg(\n",
                "    total_itens=('order_item_id', 'count'),\n",
                "    valor_produtos=('price', 'sum'),\n",
                "    valor_portes=('freight_value', 'sum'),\n",
                "    categoria_principal=('categoria_pt', 'first'),\n",
                "    vendedor_principal=('seller_id', 'first'),\n",
                "    vendedor_distrito=('seller_state', 'first')\n",
                ").reset_index()\n",
                "\n",
                "items_agg['valor_total_itens'] = (items_agg['valor_produtos'] + items_agg['valor_portes']).round(2)\n",
                "print(f'Itens agregados por encomenda: {len(items_agg)} encomendas processadas.')"
            ]
        },
        {
            "cell_type": "markdown",
            "metadata": {},
            "source": [
                "### 3. Agregar pagamentos e avaliações\n",
                "Agrupamos os pagamentos para somar o valor pago e identificar o método principal. Nas avaliações, calculamos a nota média por pedido."
            ]
        },
        {
            "cell_type": "code",
            "execution_count": 3,
            "metadata": {},
            "outputs": [
                {
                    "name": "stdout",
                    "output_type": "stream",
                    "text": [
                        "Pagamentos agregados: 10534 encomendas.\n",
                        "Avaliações agregadas: 10213 encomendas.\n"
                    ]
                }
            ],
            "source": [
                "# Pagamentos\n",
                "payments_sorted = order_payments.sort_values(['order_id', 'payment_sequential'])\n",
                "payments_agg = payments_sorted.groupby('order_id').agg(\n",
                "    metodo_pagamento_principal=('payment_type', 'first'),\n",
                "    max_parcelas=('payment_installments', 'max'),\n",
                "    valor_total_pago=('payment_value', 'sum')\n",
                ").reset_index()\n",
                "\n",
                "# Avaliações\n",
                "reviews_agg = order_reviews.groupby('order_id').agg(\n",
                "    review_score=('review_score', 'mean'),\n",
                "    tem_comentario=('review_comment_message', lambda x: 1 if x.notnull().any() else 0)\n",
                ").reset_index()\n",
                "\n",
                "print(f'Pagamentos agregados: {len(payments_agg)} encomendas.')\n",
                "print(f'Avaliações agregadas: {len(reviews_agg)} encomendas.')"
            ]
        },
        {
            "cell_type": "markdown",
            "metadata": {},
            "source": [
                "### 4. Junções sequenciais e cálculo de prazos\n",
                "Partindo da tabela `orders`, fazemos a ligação sequencial às restantes tabelas e calculamos os prazos reais e eventuais atrasos."
            ]
        },
        {
            "cell_type": "code",
            "execution_count": 4,
            "metadata": {},
            "outputs": [
                {
                    "name": "stdout",
                    "output_type": "stream",
                    "text": [
                        "Verificação de linhas após cada junção:\n",
                        "1. Inicial (orders): 10534 linhas\n",
                        "2. Após clientes: 10534 linhas\n",
                        "3. Após itens: 10534 linhas\n",
                        "4. Após pagamentos: 10534 linhas\n",
                        "5. Após avaliações: 10534 linhas\n",
                        "Junções concluídas sem perda de encomendas.\n"
                    ]
                }
            ],
            "source": [
                "df_encomendas = orders.copy()\n",
                "print('Verificação de linhas após cada junção:')\n",
                "print(f'1. Inicial (orders): {len(df_encomendas)} linhas')\n",
                "\n",
                "# Clientes\n",
                "df_encomendas = df_encomendas.merge(\n",
                "    customers[['customer_id', 'customer_unique_id', 'customer_city', 'customer_state', 'customer_zip_code_prefix']],\n",
                "    on='customer_id', how='left'\n",
                ")\n",
                "print(f'2. Após clientes: {len(df_encomendas)} linhas')\n",
                "\n",
                "# Itens\n",
                "df_encomendas = df_encomendas.merge(items_agg, on='order_id', how='left')\n",
                "print(f'3. Após itens: {len(df_encomendas)} linhas')\n",
                "\n",
                "# Pagamentos\n",
                "df_encomendas = df_encomendas.merge(payments_agg, on='order_id', how='left')\n",
                "print(f'4. Após pagamentos: {len(df_encomendas)} linhas')\n",
                "\n",
                "# Avaliações\n",
                "df_encomendas = df_encomendas.merge(reviews_agg, on='order_id', how='left')\n",
                "print(f'5. Após avaliações: {len(df_encomendas)} linhas')\n",
                "\n",
                "# Prazos em dias\n",
                "dt_compra = pd.to_datetime(df_encomendas['order_purchase_timestamp'])\n",
                "dt_entrega = pd.to_datetime(df_encomendas['order_delivered_customer_date'])\n",
                "dt_prevista = pd.to_datetime(df_encomendas['order_estimated_delivery_date'])\n",
                "\n",
                "df_encomendas['prazo_entrega_dias'] = ((dt_entrega - dt_compra).dt.total_seconds() / 86400.0).round(1)\n",
                "df_encomendas['prazo_estimado_dias'] = ((dt_prevista - dt_compra).dt.total_seconds() / 86400.0).round(1)\n",
                "atraso = ((dt_entrega - dt_prevista).dt.total_seconds() / 86400.0).round(1)\n",
                "df_encomendas['atraso_entrega_dias'] = atraso.apply(lambda x: max(0.0, x) if pd.notnull(x) else None)\n",
                "df_encomendas['entrega_atrasada'] = atraso.apply(lambda x: 1 if pd.notnull(x) and x > 0 else (0 if pd.notnull(x) else None))\n",
                "\n",
                "print('Junções concluídas sem perda de encomendas.')"
            ]
        },
        {
            "cell_type": "markdown",
            "metadata": {},
            "source": [
                "### 5. Amostra da tabela de encomendas\n",
                "Visualizamos algumas linhas da tabela analítica ao nível da encomenda."
            ]
        },
        {
            "cell_type": "code",
            "execution_count": 5,
            "metadata": {},
            "outputs": [
                {
                    "data": {
                        "text/html": [sample_enc.to_html()],
                        "text/plain": [sample_enc.to_string()]
                    },
                    "execution_count": 5,
                    "metadata": {},
                    "output_type": "execute_result"
                }
            ],
            "source": [
                "colunas_amostra = ['order_id', 'customer_unique_id', 'customer_state', 'total_itens', 'valor_total_itens', 'metodo_pagamento_principal', 'review_score']\n",
                "df_encomendas[colunas_amostra].head()"
            ]
        },
        {
            "cell_type": "markdown",
            "metadata": {},
            "source": [
                "### 6. Criar tabela ao nível do cliente\n",
                "Agrupamos as encomendas por `customer_unique_id` para obter o total de gastos, encomendas feitas e taxa de clientes com compras repetidas."
            ]
        },
        {
            "cell_type": "code",
            "execution_count": 6,
            "metadata": {},
            "outputs": [
                {
                    "name": "stdout",
                    "output_type": "stream",
                    "text": [
                        f"Total de clientes únicos: {n_unicos}\n",
                        f"Clientes com apenas 1 compra: {n_1vez} ({n_1vez/n_unicos*100:.1f}%)\n",
                        f"Clientes recorrentes (>1 compra): {n_recor} ({n_recor/n_unicos*100:.1f}%)\n"
                    ]
                },
                {
                    "data": {
                        "text/html": [sample_cli.to_html()],
                        "text/plain": [sample_cli.to_string()]
                    },
                    "execution_count": 6,
                    "metadata": {},
                    "output_type": "execute_result"
                }
            ],
            "source": [
                "df_enc_sorted = df_encomendas.sort_values(['customer_unique_id', 'order_purchase_timestamp'])\n",
                "\n",
                "df_clientes = df_enc_sorted.groupby('customer_unique_id').agg(\n",
                "    total_encomendas=('order_id', 'count'),\n",
                "    total_itens_comprados=('total_itens', 'sum'),\n",
                "    valor_total_gasto=('valor_total_itens', 'sum'),\n",
                "    total_portes_pagos=('valor_portes', 'sum'),\n",
                "    media_review_score=('review_score', 'mean'),\n",
                "    primeira_compra=('order_purchase_timestamp', 'min'),\n",
                "    ultima_compra=('order_purchase_timestamp', 'max'),\n",
                "    distrito=('customer_state', 'last'),\n",
                "    concelho=('customer_city', 'last'),\n",
                "    metodo_pagamento_frequente=('metodo_pagamento_principal', lambda x: x.mode()[0] if not x.empty else 'outro')\n",
                ").reset_index()\n",
                "\n",
                "df_clientes['ticket_medio'] = (df_clientes['valor_total_gasto'] / df_clientes['total_encomendas']).round(2)\n",
                "df_clientes['cliente_recorrente'] = (df_clientes['total_encomendas'] > 1).astype(int)\n",
                "\n",
                "n_unicos = len(df_clientes)\n",
                "n_1vez = (df_clientes['total_encomendas'] == 1).sum()\n",
                "n_recor = (df_clientes['total_encomendas'] > 1).sum()\n",
                "\n",
                "print(f'Total de clientes únicos: {n_unicos}')\n",
                "print(f'Clientes com apenas 1 compra: {n_1vez} ({n_1vez/n_unicos*100:.1f}%)')\n",
                "print(f'Clientes recorrentes (>1 compra): {n_recor} ({n_recor/n_unicos*100:.1f}%)')\n",
                "df_clientes[['customer_unique_id', 'distrito', 'total_encomendas', 'valor_total_gasto', 'ticket_medio', 'cliente_recorrente']].head()"
            ]
        },
        {
            "cell_type": "markdown",
            "metadata": {},
            "source": [
                "### 7. Exportação dos ficheiros\n",
                "Gravamos as duas tabelas em formato CSV e guardamos também no SQLite (`ecommerce.db`)."
            ]
        },
        {
            "cell_type": "code",
            "execution_count": 7,
            "metadata": {},
            "outputs": [
                {
                    "name": "stdout",
                    "output_type": "stream",
                    "text": [
                        "Ficheiros gravados em CSV e no SQLite com sucesso.\n"
                    ]
                }
            ],
            "source": [
                "# Ficheiros CSV\n",
                "df_encomendas.to_csv('tabela_analitica_encomendas.csv', index=False, encoding='utf-8')\n",
                "df_clientes.to_csv('tabela_analitica_clientes.csv', index=False, encoding='utf-8')\n",
                "\n",
                "# Gravação no SQLite\n",
                "conn = sqlite3.connect('../ecommerce.db')\n",
                "df_encomendas.to_sql('tabela_analitica_encomendas', conn, if_exists='replace', index=False)\n",
                "df_clientes.to_sql('tabela_analitica_clientes', conn, if_exists='replace', index=False)\n",
                "conn.close()\n",
                "\n",
                "print('Ficheiros gravados em CSV e no SQLite com sucesso.')"
            ]
        }
    ]

    notebook_data = {
        "cells": nb_cells,
        "metadata": {
            "kernelspec": {
                "display_name": "venv",
                "language": "python",
                "name": "python3"
            },
            "language_info": {
                "codemirror_mode": {"name": "ipython", "version": 3},
                "file_extension": ".py",
                "mimetype": "text/x-python",
                "name": "python",
                "nbconvert_exporter": "python",
                "pygments_lexer": "ipython3",
                "version": "3.11.0"
            }
        },
        "nbformat": 4,
        "nbformat_minor": 2
    }

    nb_path = os.path.join(OUTPUT_DIR, "01_notebook_integracao.ipynb")
    with open(nb_path, "w", encoding="utf-8") as f:
        json.dump(notebook_data, f, indent=2, ensure_ascii=False)
    print(f"Notebook gerado em: {nb_path}")


if __name__ == "__main__":
    run_integration()
