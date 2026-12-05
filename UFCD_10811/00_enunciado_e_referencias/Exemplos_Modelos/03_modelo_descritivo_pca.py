"""
03_modelo_descritivo_pca.py
MODELO DESCRITIVO: PCA (Análise de Componentes Principais)

Objetivo: RESUMIR muitas variáveis correlacionadas em poucas "componentes"
que guardam a maior parte da informação. Serve para:
  - perceber a ESTRUTURA dos dados (que variáveis andam juntas)
  - VISUALIZAR dados com muitas dimensões em 2D
  - simplificar os dados antes de outros modelos

Passos:
 1. Matriz de correlações
 2. Padronizar + aplicar PCA
 3. Variância explicada (scree plot) -> quantas componentes manter?
 4. Interpretar as componentes (loadings)
 5. Mapa 2D dos clientes colorido por segmento (biplot)
"""
from pathlib import Path
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
from sklearn.preprocessing import StandardScaler
from sklearn.decomposition import PCA
from sklearn.cluster import KMeans

PASTA = Path(__file__).parent

# Se faltar algum ficheiro de dados, gera-os automaticamente
if not all((PASTA / f).exists() for f in ("clientes.csv", "vendas_mensais.csv", "cestos_compras.csv")):
    import subprocess, sys
    subprocess.run([sys.executable, str(PASTA / "00_gerar_dados.py")], check=True)
RES = PASTA / "resultados"
RES.mkdir(exist_ok=True)
df = pd.read_csv(PASTA / "clientes.csv")

VARS = ["recencia_dias", "frequencia", "valor_total", "ticket_medio",
        "visitas_site_mes", "taxa_devolucao", "n_categorias", "antiguidade_meses"]

# ----------------------------------------------------------------------
# 1. CORRELAÇÕES
# ----------------------------------------------------------------------
corr = df[VARS].corr()
fig, ax = plt.subplots(figsize=(7, 6))
im = ax.imshow(corr, cmap="coolwarm", vmin=-1, vmax=1)
ax.set_xticks(range(len(VARS))); ax.set_xticklabels(VARS, rotation=45, ha="right")
ax.set_yticks(range(len(VARS))); ax.set_yticklabels(VARS)
for i in range(len(VARS)):
    for j in range(len(VARS)):
        ax.text(j, i, f"{corr.iloc[i, j]:.1f}", ha="center", va="center", fontsize=8)
plt.colorbar(im)
plt.title("Matriz de correlações")
plt.tight_layout()
plt.savefig(RES / "16_pca_correlacoes.png", dpi=120)

# ----------------------------------------------------------------------
# 2. PCA (sobre dados padronizados!)
# ----------------------------------------------------------------------
X = StandardScaler().fit_transform(df[VARS])
pca = PCA().fit(X)
scores = pca.transform(X)

# ----------------------------------------------------------------------
# 3. VARIÂNCIA EXPLICADA
# ----------------------------------------------------------------------
var = pca.explained_variance_ratio_
acum = np.cumsum(var)
print("Componente | variância explicada | acumulada")
for i, (v, a) in enumerate(zip(var, acum), 1):
    print(f"   PC{i}     |       {v:6.1%}        |  {a:6.1%}")
n90 = int(np.argmax(acum >= 0.90)) + 1
print(f"\nSão precisas {n90} componentes para reter 90% da informação "
      f"(em vez de {len(VARS)} variáveis).")

plt.figure(figsize=(7, 4))
plt.bar(range(1, len(var) + 1), var, label="Por componente")
plt.plot(range(1, len(var) + 1), acum, "ro-", label="Acumulada")
plt.axhline(0.90, color="gray", linestyle="--")
plt.xlabel("Componente"); plt.ylabel("Variância explicada")
plt.title("Scree plot")
plt.legend()
plt.tight_layout()
plt.savefig(RES / "17_pca_variancia.png", dpi=120)

# ----------------------------------------------------------------------
# 4. LOADINGS: o que significa cada componente?
# ----------------------------------------------------------------------
loadings = pd.DataFrame(pca.components_[:3].T, index=VARS, columns=["PC1", "PC2", "PC3"])
print("\n=== LOADINGS (peso de cada variável em cada componente) ===")
print(loadings.round(2))
print("\nDica de leitura: pesos grandes (positivos ou negativos) indicam as variáveis "
      "que 'definem' a componente.\nPC1 costuma ser um eixo de 'valor/atividade do cliente'.")

# ----------------------------------------------------------------------
# 5. BIPLOT: clientes no plano PC1-PC2, coloridos por segmento (K-Means k=4)
# ----------------------------------------------------------------------
seg = KMeans(n_clusters=4, n_init=10, random_state=42).fit_predict(X)
fig, ax = plt.subplots(figsize=(9, 7))
sc = ax.scatter(scores[:, 0], scores[:, 1], c=seg, cmap="tab10", s=15, alpha=0.6)
for var_nome, (x, y) in zip(VARS, loadings[["PC1", "PC2"]].values):
    ax.arrow(0, 0, x * 4, y * 4, color="black", head_width=0.08)
    ax.text(x * 4.3, y * 4.3, var_nome, fontsize=9)
ax.set_xlabel(f"PC1 ({var[0]:.0%})"); ax.set_ylabel(f"PC2 ({var[1]:.0%})")
ax.set_title("Biplot: clientes e variáveis (cores = segmentos K-Means)")
ax.axhline(0, color="gray", lw=0.5); ax.axvline(0, color="gray", lw=0.5)
plt.tight_layout()
plt.savefig(RES / "18_pca_biplot.png", dpi=120)
plt.show()
