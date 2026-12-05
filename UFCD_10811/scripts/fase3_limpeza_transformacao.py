"""
fase3_limpeza_transformacao.py
UC10811 - Fase 3: Limpeza, correcao e transformacao de dados.

Reaproveita o padrao de estrutura e padronizacao (StandardScaler) dos
scripts de Exemplos_Modelos aplicados as tabelas consolidadas na Fase 2.
"""
from pathlib import Path
import numpy as np
import pandas as pd
from sklearn.preprocessing import StandardScaler

BASE_DIR = next(
    (p for p in Path(__file__).resolve().parents if (p / "data" / "processed").exists()),
    Path(__file__).resolve().parent.parent,
)
PROC_DIR = BASE_DIR / "data" / "processed"
OUT_DIR = BASE_DIR / "03_fase3_limpeza"
OUT_DIR.mkdir(exist_ok=True)

METODOS_PAGAMENTO = [
    "cartao_credito",
    "mbway",
    "multibanco",
    "paypal",
    "contra_reembolso",
]

VARS_STD_ENC = [
    "valor_produtos",
    "valor_portes_capped",
    "valor_total_pago_capped",
    "prazo_entrega_dias",
]

VARS_STD_CLI = [
    "total_encomendas",
    "valor_total_gasto",
    "ticket_medio",
    "media_review_score_tratada",
]


def calcular_limites_iqr(serie: pd.Series) -> dict:
    q1 = float(serie.quantile(0.25))
    mediana = float(serie.quantile(0.50))
    q3 = float(serie.quantile(0.75))
    iqr = q3 - q1
    lim_inf = q1 - 1.5 * iqr
    lim_sup = q3 + 1.5 * iqr
    p99 = float(serie.quantile(0.99))
    n_outliers = int((serie > lim_sup).sum())
    z = (serie - serie.mean()) / serie.std(ddof=0)
    n_z3 = int((z.abs() > 3).sum())
    return {
        "q1": round(q1, 2),
        "mediana": round(mediana, 2),
        "q3": round(q3, 2),
        "iqr": round(iqr, 2),
        "lim_inf": round(lim_inf, 2),
        "lim_sup": round(lim_sup, 2),
        "p99": round(p99, 2),
        "max": round(float(serie.max()), 2),
        "n_iqr": n_outliers,
        "pct_iqr": round(100 * n_outliers / len(serie), 2),
        "n_zscore_gt3": n_z3,
    }


def main() -> None:
    df_enc = pd.read_csv(PROC_DIR / "tabela_analitica_encomendas.csv")
    df_cli = pd.read_csv(PROC_DIR / "tabela_analitica_clientes.csv")

    print(f"Encomendas carregadas: {len(df_enc)} linhas x {df_enc.shape[1]} colunas")
    print(f"Clientes carregados:   {len(df_cli)} linhas x {df_cli.shape[1]} colunas")

    # 1. Perfil inicial: duplicados, nulos e coerencia de datas
    dup_enc = int(df_enc.duplicated(subset=["order_id"]).sum())
    dup_cli = int(df_cli.duplicated(subset=["customer_unique_id"]).sum())

    for col in [
        "order_purchase_timestamp",
        "order_approved_at",
        "order_delivered_carrier_date",
        "order_delivered_customer_date",
        "order_estimated_delivery_date",
    ]:
        df_enc[col] = pd.to_datetime(df_enc[col], errors="coerce")

    datas_invertidas = int(
        (df_enc["order_delivered_customer_date"] < df_enc["order_purchase_timestamp"]).sum()
    )
    print(f"Duplicados -> order_id: {dup_enc} | customer_unique_id: {dup_cli}")
    print(f"Datas de entrega anteriores a compra: {datas_invertidas}")

    # 2. Tratamento de valores nulos
    mediana_review = float(df_enc["review_score"].median())
    n_null_review = int(df_enc["review_score"].isna().sum())
    df_enc["review_imputado"] = df_enc["review_score"].isna().astype(int)
    df_enc["review_score_tratado"] = df_enc["review_score"].fillna(mediana_review)

    mask_canceladas = df_enc["order_status"] == "canceled"
    mask_entregue_sem_prazo = (df_enc["order_status"] == "delivered") & (
        df_enc["prazo_entrega_dias"].isna()
    )
    n_canceladas_sem_prazo = int((mask_canceladas & df_enc["prazo_entrega_dias"].isna()).sum())
    n_entregues_sem_prazo = int(mask_entregue_sem_prazo.sum())

    mediana_prazo_distrito = (
        df_enc.loc[df_enc["order_status"] == "delivered"]
        .groupby("customer_state")["prazo_entrega_dias"]
        .median()
    )
    mediana_prazo_global = float(
        df_enc.loc[df_enc["order_status"] == "delivered", "prazo_entrega_dias"].median()
    )

    df_enc["prazo_imputado"] = mask_entregue_sem_prazo.astype(int)
    prazos_imputados = (
        df_enc.loc[mask_entregue_sem_prazo, "customer_state"]
        .map(mediana_prazo_distrito)
        .fillna(mediana_prazo_global)
    )
    df_enc.loc[mask_entregue_sem_prazo, "prazo_entrega_dias"] = prazos_imputados
    df_enc.loc[mask_entregue_sem_prazo, "atraso_entrega_dias"] = (
        df_enc.loc[mask_entregue_sem_prazo, "prazo_entrega_dias"]
        - df_enc.loc[mask_entregue_sem_prazo, "prazo_estimado_dias"]
    )
    df_enc.loc[mask_entregue_sem_prazo, "entrega_atrasada"] = (
        df_enc.loc[mask_entregue_sem_prazo, "atraso_entrega_dias"] > 0
    ).astype(float)

    print(
        f"Nulos tratados -> review_score: {n_null_review} (mediana {mediana_review}) | "
        f"prazo entregues: {n_entregues_sem_prazo} (mediana por distrito) | "
        f"canceladas mantidas sem prazo: {n_canceladas_sem_prazo}"
    )

    # 3. Detecao e tratamento de outliers (IQR + verificacao Z-score)
    stats_valor = calcular_limites_iqr(df_enc["valor_total_pago"])
    stats_portes = calcular_limites_iqr(df_enc["valor_portes"])

    df_enc["is_outlier_valor"] = (df_enc["valor_total_pago"] > stats_valor["lim_sup"]).astype(int)
    df_enc["valor_total_pago_capped"] = df_enc["valor_total_pago"].clip(upper=stats_valor["p99"])

    df_enc["is_outlier_portes"] = (df_enc["valor_portes"] > stats_portes["lim_sup"]).astype(int)
    df_enc["valor_portes_capped"] = df_enc["valor_portes"].clip(upper=stats_portes["p99"])

    print(f"Outliers valor_total_pago: {stats_valor}")
    print(f"Outliers valor_portes:     {stats_portes}")

    # 4. Normalizacao de texto e tipos
    df_enc["customer_city"] = df_enc["customer_city"].astype(str).str.strip().str.title()
    df_enc["customer_state"] = df_enc["customer_state"].astype(str).str.strip().str.title()
    df_enc["vendedor_distrito"] = df_enc["vendedor_distrito"].astype(str).str.strip().str.title()
    df_enc["categoria_principal"] = df_enc["categoria_principal"].astype(str).str.strip().str.lower()

    # Decomposicao temporal basica
    df_enc["ano_compra"] = df_enc["order_purchase_timestamp"].dt.year
    df_enc["mes_compra"] = df_enc["order_purchase_timestamp"].dt.month
    df_enc["trimestre_compra"] = df_enc["order_purchase_timestamp"].dt.quarter

    # One-Hot Encoding dos metodos de pagamento
    for metodo in METODOS_PAGAMENTO:
        df_enc[f"pag_{metodo}"] = (df_enc["metodo_pagamento_principal"] == metodo).astype(int)

    # 5. Padronizacao (StandardScaler - mesmo padrao de Exemplos_Modelos)
    scaler_enc = StandardScaler()
    enc_num = df_enc[VARS_STD_ENC].copy()
    # Nas 206 canceladas, prazo_entrega_dias fica NaN; StandardScaler preserva NaN sem distorcer media/desvio
    enc_scaled = scaler_enc.fit_transform(enc_num)
    for idx, col in enumerate(VARS_STD_ENC):
        df_enc[f"{col}_z"] = np.round(enc_scaled[:, idx], 4)

    # 6. Limpeza e padronizacao da tabela de clientes
    n_null_cli_review = int(df_cli["media_review_score"].isna().sum())
    df_cli["review_imputado"] = df_cli["media_review_score"].isna().astype(int)
    df_cli["media_review_score_tratada"] = df_cli["media_review_score"].fillna(mediana_review)
    df_cli["concelho"] = df_cli["concelho"].astype(str).str.strip().str.title()
    df_cli["distrito"] = df_cli["distrito"].astype(str).str.strip().str.title()

    scaler_cli = StandardScaler()
    cli_scaled = scaler_cli.fit_transform(df_cli[VARS_STD_CLI])
    for idx, col in enumerate(VARS_STD_CLI):
        df_cli[f"{col}_z"] = np.round(cli_scaled[:, idx], 4)

    # 7. Exportar datasets limpos
    for col in [
        "order_purchase_timestamp",
        "order_delivered_carrier_date",
        "order_delivered_customer_date",
        "order_estimated_delivery_date",
    ]:
        df_enc[col] = df_enc[col].dt.strftime("%Y-%m-%d")
    df_enc["order_approved_at"] = df_enc["order_approved_at"].dt.strftime("%Y-%m-%d %H:%M:%S")

    df_enc.to_csv(OUT_DIR / "tabela_encomendas_limpa.csv", index=False, encoding="utf-8")
    df_cli.to_csv(OUT_DIR / "tabela_clientes_limpa.csv", index=False, encoding="utf-8")

    # 8. Log de qualidade de dados
    log_dados = pd.DataFrame(
        [
            {
                "tabela": "encomendas",
                "coluna": "review_score",
                "problema": f"{n_null_review} valores nulos ({n_null_review / len(df_enc):.2%}) por encomendas sem avaliacao submetida.",
                "acao_tomada": f"Imputacao pela mediana global ({mediana_review:.1f}) em review_score_tratado e criacao da flag review_imputado.",
                "impacto": "Mantem as 10.534 encomendas na analise sem perder o sinal de quais avaliacoes foram estimadas.",
            },
            {
                "tabela": "encomendas",
                "coluna": "order_delivered_customer_date / prazo_entrega_dias",
                "problema": f"{n_canceladas_sem_prazo + n_entregues_sem_prazo} registos nulos ({n_canceladas_sem_prazo} canceladas e {n_entregues_sem_prazo} entregues sem data).",
                "acao_tomada": "Canceladas mantidas como nulas; nas 63 entregues imputada a mediana do prazo do distrito e recalculados atraso_entrega_dias e entrega_atrasada com flag prazo_imputado.",
                "impacto": "Evita atribuir tempo de entrega a pedidos cancelados e recupera 63 entregas reais para o calculo de SLA.",
            },
            {
                "tabela": "encomendas",
                "coluna": "valor_total_pago",
                "problema": f"{stats_valor['n_iqr']} encomendas ({stats_valor['pct_iqr']}%) acima do limite IQR ({stats_valor['lim_sup']:.2f} EUR), maximo {stats_valor['max']:.2f} EUR ({stats_valor['n_zscore_gt3']} com |z| > 3).",
                "acao_tomada": f"Criada flag is_outlier_valor e coluna valor_total_pago_capped com teto no P99 ({stats_valor['p99']:.2f} EUR). Linhas preservadas.",
                "impacto": "Preserva a faturacao total real e impede que pedidos extremos distorcam distancias em modelos futuros.",
            },
            {
                "tabela": "encomendas",
                "coluna": "valor_portes",
                "problema": f"{stats_portes['n_iqr']} encomendas ({stats_portes['pct_iqr']}%) acima do limite IQR ({stats_portes['lim_sup']:.2f} EUR), maximo {stats_portes['max']:.2f} EUR.",
                "acao_tomada": f"Criada flag is_outlier_portes e coluna valor_portes_capped com teto no P99 ({stats_portes['p99']:.2f} EUR).",
                "impacto": "Controla fretes atipicos (artigos pesados ou multiplos itens) sem apagar vendas.",
            },
            {
                "tabela": "encomendas / clientes",
                "coluna": "customer_city / customer_state / categoria_principal / concelho / distrito",
                "problema": "Risco de espacos extras e maiusculas inconsistentes em campos de texto.",
                "acao_tomada": "Normalizacao com strip() + title() em localidades e strip() + lower() em categorias.",
                "impacto": "Garante agrupamentos consistentes por distrito, concelho e categoria.",
            },
            {
                "tabela": "encomendas",
                "coluna": "metodo_pagamento_principal e variaveis numericas",
                "problema": "Variaveis categoricas em texto e escalas numericas heterogeneas (euros vs dias).",
                "acao_tomada": "One-Hot Encoding dos 5 metodos de pagamento (pag_*) e padronizacao StandardScaler (*_z, media 0 e desvio 1).",
                "impacto": "Deixa a tabela pronta para correlacoes, PCA, K-Means e regressao logistica.",
            },
            {
                "tabela": "clientes",
                "coluna": "media_review_score e metricas numericas",
                "problema": f"{n_null_cli_review} clientes ({n_null_cli_review / len(df_cli):.2%}) sem avaliacao e variaveis em escalas diferentes.",
                "acao_tomada": f"Imputacao pela mediana ({mediana_review:.1f}) com flag review_imputado e padronizacao StandardScaler (*_z).",
                "impacto": "Elimina nulos na matriz de clientes exigida pelos algoritmos de clustering.",
            },
        ]
    )
    log_dados.to_csv(OUT_DIR / "log_qualidade_dados.csv", index=False, encoding="utf-8")

    print("\nFase 3 concluida:")
    print(f"- {OUT_DIR / 'tabela_encomendas_limpa.csv'} ({df_enc.shape[0]} x {df_enc.shape[1]})")
    print(f"- {OUT_DIR / 'tabela_clientes_limpa.csv'} ({df_cli.shape[0]} x {df_cli.shape[1]})")
    print(f"- {OUT_DIR / 'log_qualidade_dados.csv'} ({len(log_dados)} registos)")


if __name__ == "__main__":
    main()
