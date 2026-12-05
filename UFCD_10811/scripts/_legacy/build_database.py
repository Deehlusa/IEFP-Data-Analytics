"""
UC10811 - Projeto de Análise de Dados
Criação e carregamento da base de dados ecommerce.db no SQLite a partir dos CSVs brutos.
"""

import os
import shutil
import sqlite3
import pandas as pd

BASE_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
RAW_DIR = os.path.join(BASE_DIR, "data", "raw")
PROCESSED_DIR = os.path.join(BASE_DIR, "data", "processed")
SQL_SCRIPT = os.path.join(BASE_DIR, "entregaveis_fase1", "03_script_criacao_bd.sql")
DB_PROCESSED_PATH = os.path.join(PROCESSED_DIR, "ecommerce.db")
DB_ROOT_PATH = os.path.join(BASE_DIR, "ecommerce.db")


def main():
    print("A iniciar a criação da base de dados...")

    os.makedirs(PROCESSED_DIR, exist_ok=True)
    if os.path.exists(DB_PROCESSED_PATH):
        try:
            os.remove(DB_PROCESSED_PATH)
        except Exception as e:
            print(f"Aviso ao remover ficheiro anterior: {e}")

    conn = sqlite3.connect(DB_PROCESSED_PATH)
    conn.execute("PRAGMA foreign_keys = ON;")
    cursor = conn.cursor()

    # Executar o script DDL de criação das 8 tabelas
    with open(SQL_SCRIPT, "r", encoding="utf-8") as f:
        ddl_script = f.read()
    cursor.executescript(ddl_script)
    conn.commit()
    print("Tabelas criadas com sucesso.")

    # Carregar dados dos CSVs respeitando as chaves estrangeiras
    # 1. Tradução de categorias
    df_trans = pd.read_csv(os.path.join(RAW_DIR, "product_category_name_translation.csv"))
    df_trans.to_sql("product_category_name_translation", conn, if_exists="append", index=False)

    # 2. Produtos
    df_products = pd.read_csv(os.path.join(RAW_DIR, "olist_products_dataset.csv"))
    df_products.to_sql("products", conn, if_exists="append", index=False)

    # 3. Clientes
    df_customers = pd.read_csv(os.path.join(RAW_DIR, "olist_customers_dataset.csv"))
    df_customers.to_sql("customers", conn, if_exists="append", index=False)

    # 4. Vendedores
    df_sellers = pd.read_csv(os.path.join(RAW_DIR, "olist_sellers_dataset.csv"))
    df_sellers.to_sql("sellers", conn, if_exists="append", index=False)

    # 5. Encomendas
    df_orders = pd.read_csv(os.path.join(RAW_DIR, "olist_orders_dataset.csv"))
    df_orders.to_sql("orders", conn, if_exists="append", index=False)

    # 6. Itens de encomenda
    df_items = pd.read_csv(os.path.join(RAW_DIR, "olist_order_items_dataset.csv"))
    df_items.to_sql("order_items", conn, if_exists="append", index=False)

    # 7. Pagamentos
    df_payments = pd.read_csv(os.path.join(RAW_DIR, "olist_order_payments_dataset.csv"))
    df_payments.to_sql("order_payments", conn, if_exists="append", index=False)

    # 8. Avaliações (filtrar 150 linhas duplicadas para respeitar a PK review_id)
    df_reviews = pd.read_csv(os.path.join(RAW_DIR, "olist_order_reviews_dataset.csv"))
    df_reviews = df_reviews.drop_duplicates(subset=["review_id"])
    df_reviews.to_sql("order_reviews", conn, if_exists="append", index=False)

    conn.commit()

    # Validações de chaves e integridade
    fk_check = cursor.execute("PRAGMA foreign_key_check;").fetchall()
    if fk_check:
        print(f"Atenção: existem {len(fk_check)} erros de chaves estrangeiras.")
    else:
        print("Chaves estrangeiras validadas sem erros.")

    integrity_res = cursor.execute("PRAGMA integrity_check;").fetchone()
    print(f"Integridade do SQLite: {integrity_res[0]}")

    conn.close()

    # Copiar também para a raiz para facilitar o acesso no Beekeeper
    try:
        shutil.copy2(DB_PROCESSED_PATH, DB_ROOT_PATH)
        print("Ficheiro copiado para ecommerce.db na raiz.")
    except Exception as e:
        print(f"Aviso ao copiar para a raiz: {e}")

    print("Base de dados pronta.")


if __name__ == "__main__":
    main()
