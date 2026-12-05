"""
build_notebooks_f3_f4.py
Gera e executa de verdade os notebooks Jupyter da Fase 3 e Fase 4 usando nbformat e nbclient.
"""
from pathlib import Path
import nbformat
from nbformat.v4 import new_notebook, new_markdown_cell, new_code_cell
from nbclient import NotebookClient

BASE_DIR = Path(__file__).resolve().parent.parent


def executar_e_gravar(cells: list, destino: Path, cwd: Path) -> None:
    nb = new_notebook(cells=cells)
    nb["metadata"]["kernelspec"] = {
        "display_name": "Python 3",
        "language": "python",
        "name": "python3",
    }
    client = NotebookClient(nb, timeout=120, kernel_name="python3", resources={"metadata": {"path": str(cwd)}})
    client.execute()
    with open(destino, "w", encoding="utf-8") as f:
        nbformat.write(nb, f)
    print(f"Notebook executado e gravado: {destino}")


def construir_nb_fase3() -> list:
    return [
        new_markdown_cell(
            "# UC10811: Projeto de Análise de Dados\n"
            "## Fase 3: Limpeza, correção e transformação de dados\n\n"
            "Formadora: Sónia Rodrigues Martins\n"
            "Formando: André\n\n"
            "Este notebook executa o perfil de dados, o tratamento justificado de nulos e outliers, "
            "a normalização de texto, a codificação de métodos de pagamento e a padronização "
            "(`StandardScaler`, seguindo o padrão da pasta `Exemplos_Modelos`)."
        ),
        new_markdown_cell("### 1. Carregamento das tabelas consolidadas na Fase 2"),
        new_code_cell(
            "from pathlib import Path\n"
            "import numpy as np\n"
            "import pandas as pd\n"
            "from sklearn.preprocessing import StandardScaler\n\n"
            "BASE = next(\n"
            "    (p for p in [Path.cwd().resolve(), *Path.cwd().resolve().parents] if (p / 'data' / 'processed').exists()),\n"
            "    Path('..').resolve(),\n"
            ")\n"
            "F3_DIR = BASE / '03_fase3_limpeza' if (BASE / '03_fase3_limpeza').exists() else Path.cwd()\n"
            "df_enc = pd.read_csv(BASE / 'data' / 'processed' / 'tabela_analitica_encomendas.csv')\n"
            "df_cli = pd.read_csv(BASE / 'data' / 'processed' / 'tabela_analitica_clientes.csv')\n\n"
            "print(f'Encomendas: {df_enc.shape[0]} linhas x {df_enc.shape[1]} colunas')\n"
            "print(f'Clientes:   {df_cli.shape[0]} linhas x {df_cli.shape[1]} colunas')"
        ),
        new_markdown_cell("### 2. Perfil dos dados: duplicados, nulos e coerência temporal"),
        new_code_cell(
            "print('Duplicados order_id:', df_enc.duplicated(subset=['order_id']).sum())\n"
            "print('Duplicados customer_unique_id:', df_cli.duplicated(subset=['customer_unique_id']).sum())\n\n"
            "cols_data = [\n"
            "    'order_purchase_timestamp', 'order_approved_at',\n"
            "    'order_delivered_carrier_date', 'order_delivered_customer_date',\n"
            "    'order_estimated_delivery_date'\n"
            "]\n"
            "for c in cols_data:\n"
            "    df_enc[c] = pd.to_datetime(df_enc[c], errors='coerce')\n\n"
            "invertidas = (df_enc['order_delivered_customer_date'] < df_enc['order_purchase_timestamp']).sum()\n"
            "print('Entregas anteriores a compra:', invertidas)\n\n"
            "print('\\nNulos em encomendas:')\n"
            "print(df_enc.isna().sum()[df_enc.isna().sum() > 0])\n"
            "print('\\nNulos em clientes:')\n"
            "print(df_cli.isna().sum()[df_cli.isna().sum() > 0])"
        ),
        new_markdown_cell(
            "### 3. Tratamento justificado de valores nulos\n\n"
            "Nas avaliações (`review_score` e `media_review_score`), a mediana global (4,0) é imputada "
            "com a flag `review_imputado`. Nos prazos, as 206 encomendas canceladas mantêm valor nulo e "
            "as 63 encomendas entregues sem data recebem a mediana do distrito."
        ),
        new_code_cell(
            "mediana_review = float(df_enc['review_score'].median())\n"
            "df_enc['review_imputado'] = df_enc['review_score'].isna().astype(int)\n"
            "df_enc['review_score_tratado'] = df_enc['review_score'].fillna(mediana_review)\n\n"
            "mask_entregue_sem_prazo = (df_enc['order_status'] == 'delivered') & (df_enc['prazo_entrega_dias'].isna())\n"
            "med_distrito = df_enc.loc[df_enc['order_status'] == 'delivered'].groupby('customer_state')['prazo_entrega_dias'].median()\n"
            "med_global = float(df_enc.loc[df_enc['order_status'] == 'delivered', 'prazo_entrega_dias'].median())\n\n"
            "df_enc['prazo_imputado'] = mask_entregue_sem_prazo.astype(int)\n"
            "df_enc.loc[mask_entregue_sem_prazo, 'prazo_entrega_dias'] = (\n"
            "    df_enc.loc[mask_entregue_sem_prazo, 'customer_state'].map(med_distrito).fillna(med_global)\n"
            ")\n"
            "df_enc.loc[mask_entregue_sem_prazo, 'atraso_entrega_dias'] = (\n"
            "    df_enc.loc[mask_entregue_sem_prazo, 'prazo_entrega_dias']\n"
            "    - df_enc.loc[mask_entregue_sem_prazo, 'prazo_estimado_dias']\n"
            ")\n"
            "df_enc.loc[mask_entregue_sem_prazo, 'entrega_atrasada'] = (\n"
            "    df_enc.loc[mask_entregue_sem_prazo, 'atraso_entrega_dias'] > 0\n"
            ").astype(float)\n\n"
            "df_cli['review_imputado'] = df_cli['media_review_score'].isna().astype(int)\n"
            "df_cli['media_review_score_tratada'] = df_cli['media_review_score'].fillna(mediana_review)\n\n"
            "print('Reviews imputadas (encomendas):', int(df_enc['review_imputado'].sum()))\n"
            "print('Prazos imputados (entregues):', int(df_enc['prazo_imputado'].sum()))\n"
            "print('Prazos nulos restantes (canceladas):', int(df_enc['prazo_entrega_dias'].isna().sum()))\n"
            "print('Nulos em media_review_score_tratada (clientes):', int(df_cli['media_review_score_tratada'].isna().sum()))"
        ),
        new_markdown_cell(
            "### 4. Outliers por IQR e Z-score\n\n"
            "Os valores acima de `Q3 + 1.5 * IQR` são sinalizados sem apagar encomendas reais, "
            "com colunas adicionais limitadas ao percentil 99 (`_capped`)."
        ),
        new_code_cell(
            "for col, nome_flag, nome_cap in [\n"
            "    ('valor_total_pago', 'is_outlier_valor', 'valor_total_pago_capped'),\n"
            "    ('valor_portes', 'is_outlier_portes', 'valor_portes_capped'),\n"
            "]:\n"
            "    q1, q3 = df_enc[col].quantile(0.25), df_enc[col].quantile(0.75)\n"
            "    lim_sup = q3 + 1.5 * (q3 - q1)\n"
            "    p99 = df_enc[col].quantile(0.99)\n"
            "    z3 = ((df_enc[col] - df_enc[col].mean()) / df_enc[col].std(ddof=0)).abs() > 3\n"
            "    df_enc[nome_flag] = (df_enc[col] > lim_sup).astype(int)\n"
            "    df_enc[nome_cap] = df_enc[col].clip(upper=p99)\n"
            "    print(f'{col}: lim_sup={lim_sup:.2f} | P99={p99:.2f} | outliers_IQR={df_enc[nome_flag].sum()} | |z|>3={z3.sum()}')"
        ),
        new_markdown_cell(
            "### 5. Normalização de texto, One-Hot Encoding e padronização (`StandardScaler`)\n\n"
            "A padronização segue o mesmo padrão da pasta `Exemplos_Modelos` (média 0, desvio 1)."
        ),
        new_code_cell(
            "df_enc['customer_city'] = df_enc['customer_city'].astype(str).str.strip().str.title()\n"
            "df_enc['customer_state'] = df_enc['customer_state'].astype(str).str.strip().str.title()\n"
            "df_enc['categoria_principal'] = df_enc['categoria_principal'].astype(str).str.strip().str.lower()\n"
            "df_cli['concelho'] = df_cli['concelho'].astype(str).str.strip().str.title()\n"
            "df_cli['distrito'] = df_cli['distrito'].astype(str).str.strip().str.title()\n\n"
            "df_enc['ano_compra'] = df_enc['order_purchase_timestamp'].dt.year\n"
            "df_enc['mes_compra'] = df_enc['order_purchase_timestamp'].dt.month\n"
            "df_enc['trimestre_compra'] = df_enc['order_purchase_timestamp'].dt.quarter\n\n"
            "for m in ['cartao_credito', 'mbway', 'multibanco', 'paypal', 'contra_reembolso']:\n"
            "    df_enc[f'pag_{m}'] = (df_enc['metodo_pagamento_principal'] == m).astype(int)\n\n"
            "vars_enc = ['valor_produtos', 'valor_portes_capped', 'valor_total_pago_capped', 'prazo_entrega_dias']\n"
            "scaled_enc = StandardScaler().fit_transform(df_enc[vars_enc])\n"
            "for i, c in enumerate(vars_enc):\n"
            "    df_enc[f'{c}_z'] = np.round(scaled_enc[:, i], 4)\n\n"
            "vars_cli = ['total_encomendas', 'valor_total_gasto', 'ticket_medio', 'media_review_score_tratada']\n"
            "scaled_cli = StandardScaler().fit_transform(df_cli[vars_cli])\n"
            "for i, c in enumerate(vars_cli):\n"
            "    df_cli[f'{c}_z'] = np.round(scaled_cli[:, i], 4)\n\n"
            "print('Verificacao StandardScaler (clientes, medias e desvios):')\n"
            "print(df_cli[[f'{c}_z' for c in vars_cli]].agg(['mean', 'std']).round(3))"
        ),
        new_markdown_cell("### 6. Inspeção do Log de Qualidade de Dados exportado"),
        new_code_cell(
            "log_path = Path('log_qualidade_dados.csv')\n"
            "if not log_path.exists():\n"
            "    log_path = F3_DIR / 'log_qualidade_dados.csv'\n"
            "log_df = pd.read_csv(log_path)\n"
            "print(f'Registos no log de qualidade: {len(log_df)}')\n"
            "log_df[['tabela', 'coluna', 'problema', 'acao_tomada']]"
        ),
    ]


def construir_nb_fase4() -> list:
    return [
        new_markdown_cell(
            "# UC10811: Projeto de Análise de Dados\n"
            "## Fase 4: Criação de novas variáveis (Feature Engineering)\n\n"
            "Formadora: Sónia Rodrigues Martins\n"
            "Formando: André\n\n"
            "Constrói as variáveis RFM, logísticas, comportamentais, temporais, o alvo `recompra_6m` "
            "e o bloco de variáveis da 1ª compra (`p1_*`) sem fuga de dados, reutilizando as convenções "
            "de `Exemplos_Modelos` (`StandardScaler` e nomenclatura RFM)."
        ),
        new_markdown_cell("### 1. Carregamento dos dados limpos da Fase 3 e tabelas de itens/produtos"),
        new_code_cell(
            "from pathlib import Path\n"
            "import numpy as np\n"
            "import pandas as pd\n"
            "from sklearn.preprocessing import StandardScaler\n\n"
            "BASE = next(\n"
            "    (p for p in [Path.cwd().resolve(), *Path.cwd().resolve().parents] if (p / 'data' / 'raw').exists()),\n"
            "    Path('..').resolve(),\n"
            ")\n"
            "F3_DIR = BASE / '03_fase3_limpeza'\n"
            "F4_DIR = BASE / '04_fase4_feature_engineering' if (BASE / '04_fase4_feature_engineering').exists() else Path.cwd()\n"
            "enc = pd.read_csv(F3_DIR / 'tabela_encomendas_limpa.csv')\n"
            "items = pd.read_csv(BASE / 'data' / 'raw' / 'olist_order_items_dataset.csv')\n"
            "prods = pd.read_csv(BASE / 'data' / 'raw' / 'olist_products_dataset.csv')\n"
            "feat_cli = pd.read_csv(F4_DIR / 'feature_table_clientes.csv')\n"
            "feat_enc = pd.read_csv(F4_DIR / 'feature_table_encomendas.csv')\n\n"
            "cli_f3 = pd.read_csv(F3_DIR / 'tabela_clientes_limpa.csv')\n"
            "perdidas_cli = [c for c in cli_f3.columns if c not in feat_cli.columns]\n"
            "nulos_novas = int(feat_cli.drop(columns=['media_review_score']).isna().sum().sum())\n"
            "print(f'Feature table clientes:   {feat_cli.shape[0]} linhas x {feat_cli.shape[1]} colunas')\n"
            "print(f'Feature table encomendas: {feat_enc.shape[0]} linhas x {feat_enc.shape[1]} colunas')\n"
            "print(f'Colunas da Fase 3 perdidas: {len(perdidas_cli)}')\n"
            "print(f'Nulos em variaveis tratadas/novas: {nulos_novas}')"
        ),
        new_markdown_cell("### 2. Estatísticas RFM e métricas operacionais por cliente"),
        new_code_cell(
            "cols_rfm = [\n"
            "    'recencia_dias', 'frequencia', 'valor_total', 'ticket_medio',\n"
            "    'peso_portes_medio_pct', 'n_categorias', 'prazo_medio_entrega',\n"
            "    'atraso_medio_entrega', 'media_review_score_tratada'\n"
            "]\n"
            "feat_cli[cols_rfm].describe().T[['mean', '50%', 'std', 'min', 'max']].round(2)"
        ),
        new_markdown_cell("### 3. Distribuição temporal, prestações e categorias distintas"),
        new_code_cell(
            "print('Encomendas por epoca comercial:')\n"
            "print(feat_enc['epoca_comercial'].value_counts())\n\n"
            "print('\\nClientes por numero de categorias distintas:')\n"
            "print(feat_cli['n_categorias'].value_counts().sort_index())\n\n"
            "print(f\"\\nClientes que usam prestacoes: {feat_cli['usa_prestacoes'].mean():.2%}\")\n"
            "print(f\"Peso medio dos portes no valor total: {feat_cli['peso_portes_medio_pct'].mean():.2%}\")"
        ),
        new_markdown_cell(
            "### 4. Variável alvo `recompra_6m` e controle de janela observável\n\n"
            "A base completa (9.000 clientes) fica separada dos 7.496 clientes com pelo menos 180 dias "
            "de observação antes de 2024-12-31 (`elegivel_janela_6m = 1`)."
        ),
        new_code_cell(
            "elig = feat_cli['elegivel_janela_6m'] == 1\n"
            "print(f\"Base completa (n={len(feat_cli)}): recompra_6m=1 em {feat_cli['recompra_6m'].sum()} ({feat_cli['recompra_6m'].mean():.2%})\")\n"
            "print(f\"Elegiveis >=6m (n={elig.sum()}): recompra_6m=1 em {feat_cli.loc[elig, 'recompra_6m'].sum()} ({feat_cli.loc[elig, 'recompra_6m'].mean():.2%})\")\n\n"
            "p1_cols = [c for c in feat_cli.columns if c.startswith('p1_')]\n"
            "print(f'\\nVariaveis sem leakage da 1a compra ({len(p1_cols)}):')\n"
            "print(p1_cols)"
        ),
        new_markdown_cell(
            "### 5. Verificação das colunas padronizadas (`StandardScaler`) prontas para a Fase 7"
        ),
        new_code_cell(
            "z_cols = [c for c in feat_cli.columns if c.endswith('_z')]\n"
            "print('Colunas padronizadas:', z_cols)\n"
            "feat_cli[z_cols].agg(['mean', 'std']).round(3)"
        ),
        new_markdown_cell("### 6. Dicionário de variáveis da Fase 4"),
        new_code_cell(
            "dic = pd.read_csv(F4_DIR / 'dicionario_variaveis_fase4.csv')\n"
            "dic"
        ),
    ]


def main() -> None:
    executar_e_gravar(
        construir_nb_fase3(),
        BASE_DIR / "03_fase3_limpeza" / "01_notebook_limpeza_transformacao.ipynb",
        BASE_DIR / "03_fase3_limpeza",
    )
    executar_e_gravar(
        construir_nb_fase4(),
        BASE_DIR / "04_fase4_feature_engineering" / "01_notebook_feature_engineering.ipynb",
        BASE_DIR / "04_fase4_feature_engineering",
    )


if __name__ == "__main__":
    main()
