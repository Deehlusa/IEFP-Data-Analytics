"""
06_modelo_preditivo_regressao.py
MODELO PREDITIVO (regressão): prever QUANTO (€) um cliente vai gastar
nos próximos 90 dias (gasto_prox_90d).
"""
from pathlib import Path
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
from sklearn.model_selection import train_test_split
from sklearn.linear_model import LinearRegression
from sklearn.ensemble import RandomForestRegressor
from sklearn.metrics import mean_absolute_error, mean_squared_error, r2_score

PASTA = Path(__file__).parent

# Se faltar algum ficheiro de dados, gera-os automaticamente
if not all((PASTA / f).exists() for f in ("clientes.csv", "vendas_mensais.csv", "cestos_compras.csv")):
    import subprocess, sys
    subprocess.run([sys.executable, str(PASTA / "00_gerar_dados.py")], check=True)
RES = PASTA / "resultados"
RES.mkdir(exist_ok=True)
df = pd.read_csv(PASTA / "clientes.csv")

# Não usar 'abandonou' como variável: também é informação do futuro (leakage)
FEATURES = ["recencia_dias", "frequencia", "ticket_medio", "visitas_site_mes",
            "taxa_devolucao", "n_categorias", "antiguidade_meses"]
X, y = df[FEATURES], df["gasto_prox_90d"]
X_tr, X_te, y_tr, y_te = train_test_split(X, y, test_size=0.25, random_state=42)

modelos = {
    "Regressão Linear": LinearRegression(),
    "Random Forest": RandomForestRegressor(n_estimators=200, max_depth=8, random_state=42),
}

fig, eixos = plt.subplots(1, 2, figsize=(11, 5))
print(f"{'Modelo':<20} {'MAE (€)':>9} {'RMSE (€)':>9} {'R²':>7}")
for ax, (nome, modelo) in zip(eixos, modelos.items()):
    modelo.fit(X_tr, y_tr)
    pred = modelo.predict(X_te)
    mae = mean_absolute_error(y_te, pred)
    rmse = np.sqrt(mean_squared_error(y_te, pred))
    r2 = r2_score(y_te, pred)
    print(f"{nome:<20} {mae:9.2f} {rmse:9.2f} {r2:7.3f}")

    ax.scatter(y_te, pred, alpha=0.5)
    lim = [0, max(y_te.max(), pred.max())]
    ax.plot(lim, lim, "r--", label="Previsão perfeita")
    ax.set(title=f"{nome} (R²={r2:.2f})", xlabel="Gasto real (€)", ylabel="Gasto previsto (€)")
    ax.legend()

plt.tight_layout()
plt.savefig(RES / "08_regressao_real_vs_previsto.png", dpi=120)
print("\nMAE = erro médio absoluto (em €); RMSE penaliza erros grandes; "
      "R² = proporção da variação explicada (1 = perfeito).")
plt.show()
