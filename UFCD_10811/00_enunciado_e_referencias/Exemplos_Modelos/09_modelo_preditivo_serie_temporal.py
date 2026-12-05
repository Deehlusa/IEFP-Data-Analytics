"""
09_modelo_preditivo_serie_temporal.py
MODELO PREDITIVO (séries temporais): PREVER AS VENDAS MENSAIS

Numa série temporal a ORDEM importa: nunca se baralham os dados e o teste
são sempre os períodos MAIS RECENTES (não uma amostra aleatória).

Componentes: tendência + sazonalidade + ruído.

Passos:
 1. Visualizar a série e as suas componentes
 2. Dividir: treino = primeiros 36 meses | teste = últimos 12 meses
 3. Modelo de referência (baseline): "igual ao mesmo mês do ano anterior"
 4. Modelo de regressão com tendência + mês do ano
 5. Comparar (MAE, MAPE) e prever os próximos 6 meses
"""
from pathlib import Path
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
from sklearn.linear_model import LinearRegression
from sklearn.metrics import mean_absolute_error, mean_absolute_percentage_error

PASTA = Path(__file__).parent

# Se faltar algum ficheiro de dados, gera-os automaticamente
if not all((PASTA / f).exists() for f in ("clientes.csv", "vendas_mensais.csv", "cestos_compras.csv")):
    import subprocess, sys
    subprocess.run([sys.executable, str(PASTA / "00_gerar_dados.py")], check=True)
RES = PASTA / "resultados"
RES.mkdir(exist_ok=True)

serie = pd.read_csv(PASTA / "vendas_mensais.csv", parse_dates=["mes"]).set_index("mes")["vendas"]

# ----------------------------------------------------------------------
# 1. VISUALIZAR + DECOMPOSIÇÃO SIMPLES
# ----------------------------------------------------------------------
tendencia = serie.rolling(12, center=True).mean()           # média móvel de 12 meses
sazonal_medio = (serie / tendencia).groupby(serie.index.month).mean()

fig, eixos = plt.subplots(2, 1, figsize=(10, 7))
eixos[0].plot(serie, label="Vendas")
eixos[0].plot(tendencia, "r", label="Tendência (média móvel 12 meses)")
eixos[0].set_title("Vendas mensais"); eixos[0].legend()
eixos[1].bar(sazonal_medio.index, sazonal_medio.values - 1)
eixos[1].set(title="Sazonalidade: desvio face à tendência", xlabel="Mês do ano")
eixos[1].set_xticks(range(1, 13))
plt.tight_layout()
plt.savefig(RES / "12_serie_decomposicao.png", dpi=120)

# ----------------------------------------------------------------------
# 2. TREINO / TESTE (por ordem temporal!)
# ----------------------------------------------------------------------
N_TESTE = 12
treino, teste = serie.iloc[:-N_TESTE], serie.iloc[-N_TESTE:]

# ----------------------------------------------------------------------
# 3. BASELINE: previsão = valor do mesmo mês um ano antes
# ----------------------------------------------------------------------
prev_baseline = serie.shift(12).loc[teste.index]

# ----------------------------------------------------------------------
# 4. REGRESSÃO com tendência (t) + sazonalidade (mês em variáveis dummy)
# ----------------------------------------------------------------------
def construir_X(indice, inicio):
    """Cria as variáveis: t (nº do mês desde o início) + 11 dummies de mês."""
    t = np.arange(len(indice)) + inicio
    X = pd.get_dummies(pd.Series(indice.month, index=indice), prefix="mes").astype(float)
    X = X.reindex(columns=[f"mes_{m}" for m in range(2, 13)], fill_value=0.0)  # mês 1 = referência
    X.insert(0, "t", t)
    return X

X_tr = construir_X(treino.index, 0)
X_te = construir_X(teste.index, len(treino))
modelo = LinearRegression().fit(X_tr, treino)
prev_reg = pd.Series(modelo.predict(X_te), index=teste.index)

# ----------------------------------------------------------------------
# 5. COMPARAR
# ----------------------------------------------------------------------
print(f"{'Modelo':<32} {'MAE (€)':>10} {'MAPE':>8}")
for nome, prev in [("Baseline (mesmo mês ano anterior)", prev_baseline),
                   ("Regressão tendência+sazonal.", prev_reg)]:
    mae = mean_absolute_error(teste, prev)
    mape = mean_absolute_percentage_error(teste, prev)
    print(f"{nome:<32} {mae:10.0f} {mape:8.1%}")
print(f"\nTendência estimada: +{modelo.coef_[0]:.0f} € de vendas por mês")
print("(o baseline falha porque ignora o crescimento; o modelo de regressão captura-o)")

# Previsão do futuro: reajustar com TODOS os dados e prever 6 meses
X_all = construir_X(serie.index, 0)
modelo_final = LinearRegression().fit(X_all, serie)
futuro = pd.date_range(serie.index[-1] + pd.offsets.MonthBegin(), periods=6, freq="MS")
prev_futuro = pd.Series(modelo_final.predict(construir_X(futuro, len(serie))), index=futuro)
print("\n=== PREVISÃO DOS PRÓXIMOS 6 MESES ===")
print(prev_futuro.round(0).to_string())

plt.figure(figsize=(11, 5))
plt.plot(serie, label="Real", color="black")
plt.plot(prev_baseline, "--", label="Baseline (ano anterior)")
plt.plot(prev_reg, "--", label="Regressão tendência+sazonal.")
plt.plot(prev_futuro, "o-", color="green", label="Previsão futura")
plt.axvline(teste.index[0], color="gray", linestyle=":")
plt.text(teste.index[0], serie.min(), " início do teste", color="gray")
plt.title("Previsão de vendas mensais")
plt.ylabel("Vendas (€)")
plt.legend()
plt.tight_layout()
plt.savefig(RES / "13_serie_previsao.png", dpi=120)
plt.show()
