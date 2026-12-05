"""
05_modelo_preditivo_classificacao.py
MODELO PREDITIVO (classificação): prever se um cliente vai ABANDONAR
a loja nos próximos 90 dias (abandonou = 1) .

Passos:
 1. Separar variáveis (X) e alvo (y)
 2. Dividir em treino (75%) e teste (25%)
 3. Treinar: Regressão Logística (simples) e Random Forest (mais flexível)
 4. Avaliar no conjunto de TESTE (accuracy, precision, recall, F1, AUC)
 5. Interpretar: matriz de confusão, curva ROC, importância das variáveis
 6. Usar o modelo para prever clientes novos
"""
from pathlib import Path
import pandas as pd
import matplotlib.pyplot as plt
from sklearn.model_selection import train_test_split, cross_val_score
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler
from sklearn.linear_model import LogisticRegression
from sklearn.ensemble import RandomForestClassifier
from sklearn.metrics import (classification_report, ConfusionMatrixDisplay,
                             roc_auc_score, RocCurveDisplay)

PASTA = Path(__file__).parent

# Se faltar algum ficheiro de dados, gera-os automaticamente
if not all((PASTA / f).exists() for f in ("clientes.csv", "vendas_mensais.csv", "cestos_compras.csv")):
    import subprocess, sys
    subprocess.run([sys.executable, str(PASTA / "00_gerar_dados.py")], check=True)
RES = PASTA / "resultados"
RES.mkdir(exist_ok=True)
df = pd.read_csv(PASTA / "clientes.csv")

# 1. X e y  (NÃO usar gasto_prox_90d: é informação do futuro -> "data leakage")
FEATURES = ["recencia_dias", "frequencia", "ticket_medio", "visitas_site_mes",
            "taxa_devolucao", "n_categorias", "antiguidade_meses"]
X, y = df[FEATURES], df["abandonou"]

# 2. Treino / teste (stratify mantém a proporção de abandonos nos dois)
X_tr, X_te, y_tr, y_te = train_test_split(
    X, y, test_size=0.25, random_state=42, stratify=y)

# 3. Modelos
modelos = {
    "Regressão Logística": make_pipeline(StandardScaler(), LogisticRegression(max_iter=1000)),
    "Random Forest": RandomForestClassifier(n_estimators=200, max_depth=6, random_state=42),
}

fig_roc, ax_roc = plt.subplots(figsize=(6, 5))
for nome, modelo in modelos.items():
    modelo.fit(X_tr, y_tr)
    previsao = modelo.predict(X_te)
    prob = modelo.predict_proba(X_te)[:, 1]
    cv = cross_val_score(modelo, X, y, cv=5, scoring="roc_auc").mean()

    print("=" * 60)
    print(nome)
    print("=" * 60)
    print(classification_report(y_te, previsao, target_names=["Ficou", "Abandonou"]))
    print(f"AUC (teste): {roc_auc_score(y_te, prob):.3f} | AUC (validação cruzada 5x): {cv:.3f}\n")

    RocCurveDisplay.from_predictions(y_te, prob, name=nome, ax=ax_roc)

    ConfusionMatrixDisplay.from_predictions(
        y_te, previsao, display_labels=["Ficou", "Abandonou"], cmap="Blues")
    plt.title(f"Matriz de confusão - {nome}")
    plt.tight_layout()
    plt.savefig(RES / f"05_confusao_{("logistica" if "Log" in nome else "forest")}.png", dpi=120)

ax_roc.plot([0, 1], [0, 1], "k--", label="Aleatório")
ax_roc.set_title("Curva ROC")
ax_roc.legend()
fig_roc.tight_layout()
fig_roc.savefig(RES / "06_curva_roc.png", dpi=120)

# 5. Interpretação: que variáveis mais pesam?
rf = modelos["Random Forest"]
imp = pd.Series(rf.feature_importances_, index=FEATURES).sort_values()
fig_imp, ax_imp = plt.subplots(figsize=(7, 4))          # figura própria (evita sobrepor outros gráficos)
imp.plot(kind="barh", ax=ax_imp, title="Importância das variáveis (Random Forest)")
fig_imp.tight_layout()
fig_imp.savefig(RES / "07_importancia_variaveis.png", dpi=120)

coef = pd.Series(modelos["Regressão Logística"][-1].coef_[0], index=FEATURES)
print("Coeficientes da Regressão Logística (variáveis padronizadas):")
print(coef.sort_values().round(3))
print("(positivo = aumenta a probabilidade de abandono; negativo = diminui)\n")

# 6. Prever clientes NOVOS
novos = pd.DataFrame([
    dict(recencia_dias=10,  frequencia=20, ticket_medio=80, visitas_site_mes=12,
         taxa_devolucao=0.03, n_categorias=5, antiguidade_meses=36),
    dict(recencia_dias=250, frequencia=3,  ticket_medio=30, visitas_site_mes=1,
         taxa_devolucao=0.15, n_categorias=1, antiguidade_meses=24),
])
novos["prob_abandono"] = rf.predict_proba(novos[FEATURES])[:, 1].round(3)
print("Previsão para clientes novos:")
print(novos[["recencia_dias", "frequencia", "visitas_site_mes", "prob_abandono"]])

plt.show()
