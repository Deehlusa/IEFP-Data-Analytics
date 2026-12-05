"""
fase4_feature_engineering.py
UC10811 - Fase 4: Criacao de novas variaveis (Feature Engineering).

Constroi a feature table por cliente e por encomenda a partir dos dados limpos
da Fase 3 e das tabelas raw de itens/produtos. Os nomes das variaveis RFM e a
padronizacao com StandardScaler seguem a convencao de Exemplos_Modelos para
facilitar o reaproveitamento direto nas Fases 7 e 8.
"""
from pathlib import Path
import numpy as np
import pandas as pd
from sklearn.preprocessing import StandardScaler

BASE_DIR = next(
    (p for p in Path(__file__).resolve().parents if (p / "data" / "raw").exists()),
    Path(__file__).resolve().parent.parent,
)
RAW_DIR = BASE_DIR / "data" / "raw"
F3_DIR = BASE_DIR / "03_fase3_limpeza"
OUT_DIR = BASE_DIR / "04_fase4_feature_engineering"
OUT_DIR.mkdir(exist_ok=True)

DIAS_SEMANA_PT = {
    0: "Segunda",
    1: "Terca",
    2: "Quarta",
    3: "Quinta",
    4: "Sexta",
    5: "Sabado",
    6: "Domingo",
}

VARS_CLUSTER = [
    "recencia_dias",
    "frequencia",
    "valor_total_capped",
    "ticket_medio",
    "n_categorias",
    "peso_portes_medio_pct",
    "media_review_score_tratada",
]


def classificar_epoca(dt: pd.Timestamp) -> str:
    mes = dt.month
    dia = dt.day
    if mes == 12 and 1 <= dia <= 25:
        return "Natal"
    if mes == 11 and 20 <= dia <= 30:
        return "Black Friday"
    if mes in (1, 8):
        return "Saldos"
    return "Normal"


def score_quartil(serie: pd.Series, inverso: bool = False) -> pd.Series:
    # rank(method='first') evita erro quando ha muitos empates (ex.: frequencia = 1)
    q = pd.qcut(serie.rank(method="first"), q=4, labels=[1, 2, 3, 4]).astype(int)
    return (5 - q) if inverso else q


def main() -> None:
    enc = pd.read_csv(F3_DIR / "tabela_encomendas_limpa.csv")
    cli = pd.read_csv(F3_DIR / "tabela_clientes_limpa.csv")
    items = pd.read_csv(RAW_DIR / "olist_order_items_dataset.csv")
    prods = pd.read_csv(RAW_DIR / "olist_products_dataset.csv")

    enc["dt_compra"] = pd.to_datetime(enc["order_purchase_timestamp"])
    data_ref = enc["dt_compra"].max() + pd.Timedelta(days=1)  # 2025-01-01
    print(f"Data de referencia RFM: {data_ref.date()} | Encomendas: {len(enc)} | Clientes: {len(cli)}")

    # 1. Variaveis a nivel de encomenda
    enc["peso_portes_pct"] = np.where(
        enc["valor_total_pago"] > 0,
        enc["valor_portes"] / enc["valor_total_pago"],
        0.0,
    ).round(4)
    enc["usa_prestacoes"] = (enc["max_parcelas"] > 1).astype(int)
    enc["dia_semana_num"] = enc["dt_compra"].dt.day_of_week
    enc["dia_semana_nome"] = enc["dia_semana_num"].map(DIAS_SEMANA_PT)
    enc["fim_de_semana"] = enc["dia_semana_num"].isin([5, 6]).astype(int)
    enc["epoca_comercial"] = enc["dt_compra"].apply(classificar_epoca)
    enc["is_natal"] = (enc["epoca_comercial"] == "Natal").astype(int)
    enc["is_black_friday"] = (enc["epoca_comercial"] == "Black Friday").astype(int)

    # 2. Numero real de categorias distintas por cliente (orders -> order_items -> products)
    itens_cat = (
        items[["order_id", "product_id"]]
        .merge(prods[["product_id", "product_category_name"]], on="product_id", how="left")
        .merge(enc[["order_id", "customer_unique_id"]], on="order_id", how="inner")
    )
    cat_por_cli = (
        itens_cat.groupby("customer_unique_id")["product_category_name"]
        .nunique()
        .rename("n_categorias")
    )

    # 3. Agregacoes por cliente (RFM + comportamento operacional)
    enc_ord = enc.sort_values(["customer_unique_id", "dt_compra", "order_id"]).copy()

    agg_cli = enc_ord.groupby("customer_unique_id").agg(
        dt_primeira=("dt_compra", "min"),
        dt_ultima=("dt_compra", "max"),
        frequencia=("order_id", "count"),
        valor_total=("valor_total_pago", "sum"),
        valor_total_capped=("valor_total_pago_capped", "sum"),
        total_portes=("valor_portes", "sum"),
        peso_portes_medio_pct=("peso_portes_pct", "mean"),
        prazo_medio_entrega=("prazo_entrega_dias", "mean"),
        atraso_medio_entrega=("atraso_entrega_dias", "mean"),
        taxa_entrega_atrasada=("entrega_atrasada", "mean"),
        taxa_cancelamento=("order_status", lambda s: (s == "canceled").mean()),
        usa_prestacoes=("usa_prestacoes", "max"),
        media_parcelas=("max_parcelas", "mean"),
        max_parcelas=("max_parcelas", "max"),
        comprou_natal=("is_natal", "max"),
        comprou_black_friday=("is_black_friday", "max"),
        metodo_pagamento_principal=("metodo_pagamento_principal", lambda s: s.mode().iloc[0]),
        categoria_principal=("categoria_principal", lambda s: s.mode().iloc[0]),
    ).reset_index()

    agg_cli = agg_cli.merge(cat_por_cli, on="customer_unique_id", how="left")
    agg_cli["n_categorias"] = agg_cli["n_categorias"].fillna(1).clip(lower=1).astype(int)

    # RFM e antiguidade (compativel com Exemplos_Modelos)
    agg_cli["recencia_dias"] = (data_ref - agg_cli["dt_ultima"]).dt.days
    agg_cli["antiguidade_dias"] = (data_ref - agg_cli["dt_primeira"]).dt.days
    agg_cli["antiguidade_meses"] = (agg_cli["antiguidade_dias"] / 30.4375).round(1)

    agg_cli["r_score"] = score_quartil(agg_cli["recencia_dias"], inverso=True)
    agg_cli["f_score"] = score_quartil(agg_cli["frequencia"], inverso=False)
    agg_cli["m_score"] = score_quartil(agg_cli["valor_total"], inverso=False)
    agg_cli["rfm_score"] = agg_cli["r_score"] + agg_cli["f_score"] + agg_cli["m_score"]

    # Preencher prazos nulos apenas para clientes cuja unica encomenda foi cancelada
    mediana_prazo = float(agg_cli["prazo_medio_entrega"].median())
    mediana_atraso = float(agg_cli["atraso_medio_entrega"].median())
    n_so_cancelada = int(agg_cli["prazo_medio_entrega"].isna().sum())
    agg_cli["sem_entrega_concluida"] = agg_cli["prazo_medio_entrega"].isna().astype(int)
    agg_cli["prazo_medio_entrega"] = agg_cli["prazo_medio_entrega"].fillna(mediana_prazo)
    agg_cli["atraso_medio_entrega"] = agg_cli["atraso_medio_entrega"].fillna(mediana_atraso)
    agg_cli["taxa_entrega_atrasada"] = agg_cli["taxa_entrega_atrasada"].fillna(0.0)

    # 4. Variavel alvo: recompra_6m (1 se voltou a comprar nos 180 dias apos a primeira compra)
    enc_ord["ordem_compra"] = enc_ord.groupby("customer_unique_id").cumcount() + 1
    primeiras = enc_ord.loc[enc_ord["ordem_compra"] == 1].copy()
    subsequentes = enc_ord.loc[enc_ord["ordem_compra"] > 1, ["customer_unique_id", "dt_compra"]].merge(
        primeiras[["customer_unique_id", "dt_compra"]].rename(columns={"dt_compra": "dt_primeira"}),
        on="customer_unique_id",
        how="left",
    )
    subsequentes["dias_apos_primeira"] = (
        subsequentes["dt_compra"] - subsequentes["dt_primeira"]
    ).dt.days

    clientes_recompra_6m = set(
        subsequentes.loc[subsequentes["dias_apos_primeira"] <= 180, "customer_unique_id"]
    )
    agg_cli["recompra_6m"] = agg_cli["customer_unique_id"].isin(clientes_recompra_6m).astype(int)

    # Janela de observacao completa (>= 180 dias entre 1a compra e fim do historico)
    data_corte_6m = enc["dt_compra"].max() - pd.Timedelta(days=180)
    agg_cli["elegivel_janela_6m"] = (agg_cli["dt_primeira"] <= data_corte_6m).astype(int)

    # 5. Variaveis da 1a compra (sem data leakage para o modelo preditivo da Fase 8)
    p1 = primeiras[
        [
            "customer_unique_id",
            "valor_total_pago",
            "peso_portes_pct",
            "prazo_entrega_dias",
            "atraso_entrega_dias",
            "entrega_atrasada",
            "review_score_tratado",
            "usa_prestacoes",
            "max_parcelas",
            "mes_compra",
            "dia_semana_num",
            "fim_de_semana",
            "epoca_comercial",
            "is_natal",
            "is_black_friday",
        ]
    ].rename(
        columns={
            "valor_total_pago": "p1_valor_total",
            "peso_portes_pct": "p1_peso_portes_pct",
            "prazo_entrega_dias": "p1_prazo_entrega",
            "atraso_entrega_dias": "p1_atraso_entrega",
            "entrega_atrasada": "p1_entrega_atrasada",
            "review_score_tratado": "p1_review_score",
            "usa_prestacoes": "p1_usa_prestacoes",
            "max_parcelas": "p1_max_parcelas",
            "mes_compra": "p1_mes_compra",
            "dia_semana_num": "p1_dia_semana_num",
            "fim_de_semana": "p1_fim_de_semana",
            "epoca_comercial": "p1_epoca_comercial",
            "is_natal": "p1_is_natal",
            "is_black_friday": "p1_is_black_friday",
        }
    )
    p1["p1_prazo_entrega"] = p1["p1_prazo_entrega"].fillna(mediana_prazo)
    p1["p1_atraso_entrega"] = p1["p1_atraso_entrega"].fillna(mediana_atraso)
    p1["p1_entrega_atrasada"] = p1["p1_entrega_atrasada"].fillna(0.0)

    # Preserva todas as colunas originais da Fase 2/3 e adiciona as novas da Fase 4
    feat_cli = (
        cli.merge(agg_cli.drop(columns=["dt_primeira", "dt_ultima"]), on="customer_unique_id", how="left")
        .merge(p1, on="customer_unique_id", how="left")
    )

    # 6. Padronizacao das variaveis de clustering (StandardScaler como em Exemplos_Modelos)
    scaler = StandardScaler()
    z_mat = scaler.fit_transform(feat_cli[VARS_CLUSTER])
    for idx, col in enumerate(VARS_CLUSTER):
        feat_cli[f"{col}_z"] = np.round(z_mat[:, idx], 4)

    # Arredondamento limpo
    for col in [
        "valor_total",
        "valor_total_capped",
        "ticket_medio",
        "total_portes",
        "p1_valor_total",
    ]:
        feat_cli[col] = feat_cli[col].round(2)
    for col in [
        "peso_portes_medio_pct",
        "prazo_medio_entrega",
        "atraso_medio_entrega",
        "taxa_entrega_atrasada",
        "taxa_cancelamento",
        "media_parcelas",
        "media_review_score_tratada",
        "p1_peso_portes_pct",
    ]:
        feat_cli[col] = feat_cli[col].round(4)

    # Exportar tabelas finais
    enc.drop(columns=["dt_compra"]).to_csv(
        OUT_DIR / "feature_table_encomendas.csv", index=False, encoding="utf-8"
    )
    feat_cli.to_csv(OUT_DIR / "feature_table_clientes.csv", index=False, encoding="utf-8")

    # Dicionario de variaveis da Fase 4
    dicionario = pd.DataFrame(
        [
            ("recencia_dias", "int", "RFM", "Dias entre a ultima compra e a data de referencia (2025-01-01)."),
            ("frequencia", "int", "RFM", "Numero total de encomendas do cliente."),
            ("valor_total", "float", "RFM", "Soma do valor total pago pelo cliente em euros."),
            ("valor_total_capped", "float", "RFM", "Soma do valor pago com teto P99 por encomenda (para clustering)."),
            ("r_score / f_score / m_score / rfm_score", "int", "RFM", "Pontuacoes por quartis (1 a 4) e soma composta (3 a 12)."),
            ("ticket_medio", "float", "Comportamento", "Valor medio gasto por encomenda (EUR)."),
            ("peso_portes_medio_pct", "float", "Comportamento", "Media da razao valor_portes / valor_total_pago por cliente."),
            ("n_categorias", "int", "Comportamento", "Numero de categorias distintas compradas (via order_items + products)."),
            ("usa_prestacoes / media_parcelas / max_parcelas", "int/float", "Pagamento", "Indicador de pagamento parcelado e numero medio/maximo de prestacoes."),
            ("prazo_medio_entrega / atraso_medio_entrega / taxa_entrega_atrasada", "float", "Logistica", "Prazo real medio (dias), atraso face ao previsto e proporcao de entregas atrasadas."),
            ("media_review_score_tratada / review_imputado", "float/int", "Satisfacao", "Avaliacao media tratada (1 a 5) e flag de imputacao."),
            ("antiguidade_dias / antiguidade_meses", "int/float", "Temporal", "Tempo decorrido desde a primeira compra ate 2025-01-01."),
            ("comprou_natal / comprou_black_friday", "int", "Temporal", "Flags de compra em epoca de Natal (1-25 dez) ou Black Friday (20-30 nov)."),
            ("p1_* (14 colunas)", "misto", "Sem Leakage", "Atributos observados apenas na 1a compra para treinar recompra_6m na Fase 8 sem fuga de dados."),
            ("recompra_6m", "int (0/1)", "Alvo", "1 se o cliente fez nova encomenda ate 180 dias apos a primeira compra; 0 caso contrario."),
            ("elegivel_janela_6m", "int (0/1)", "Controlo", "1 se a 1a compra ocorreu ate 2024-07-04 (janela completa de 6 meses observavel)."),
            ("*_z (7 colunas)", "float", "Padronizacao", "Variaveis de clustering padronizadas via StandardScaler (media 0, desvio 1)."),
        ],
        columns=["variavel", "tipo", "grupo", "descricao"],
    )
    dicionario.to_csv(OUT_DIR / "dicionario_variaveis_fase4.csv", index=False, encoding="utf-8")

    # Resumo estatistico para validacao
    elig = feat_cli["elegivel_janela_6m"] == 1
    print("\n=== RESUMO FASE 4 ===")
    print(f"Feature table clientes:   {feat_cli.shape[0]} linhas x {feat_cli.shape[1]} colunas")
    print(f"Feature table encomendas: {enc.shape[0]} linhas x {enc.shape[1] - 1} colunas")
    print(f"Nulos em feature_table_clientes: {int(feat_cli.isna().sum().sum())}")
    print(f"Clientes so com encomenda cancelada (prazo imputado): {n_so_cancelada}")
    print(f"recompra_6m (todos, n={len(feat_cli)}): {int(feat_cli['recompra_6m'].sum())} ({feat_cli['recompra_6m'].mean():.2%})")
    print(f"recompra_6m (elegiveis >=6m, n={int(elig.sum())}): {int(feat_cli.loc[elig, 'recompra_6m'].sum())} ({feat_cli.loc[elig, 'recompra_6m'].mean():.2%})")
    print(f"RFM medianas -> R: {feat_cli['recencia_dias'].median():.0f}d | F: {feat_cli['frequencia'].median():.0f} | M: {feat_cli['valor_total'].median():.2f} EUR")
    print(f"Peso portes medio: {feat_cli['peso_portes_medio_pct'].mean():.2%} | Usa prestacoes: {feat_cli['usa_prestacoes'].mean():.2%}")
    print("Distribuicao n_categorias:\n", feat_cli["n_categorias"].value_counts().sort_index().to_dict())
    print("Distribuicao epoca_comercial (encomendas):\n", enc["epoca_comercial"].value_counts().to_dict())


if __name__ == "__main__":
    main()
