"""
02_modelo_descritivo_dbscan.py
MODELO DESCRITIVO: DBSCAN (clustering baseado em DENSIDADE)

Diferenças face ao K-Means:
  - NÃO é preciso escolher k: o algoritmo descobre quantos grupos existem
  - Encontra grupos de qualquer forma (não só "bolas")
  - Identifica RUÍDO / OUTLIERS (etiqueta -1): clientes que não pertencem a nenhum grupo

Parâmetros:
  eps          - raio da vizinhança
  min_samples  - nº mínimo de clientes dentro desse raio para formar uma zona "densa"

Passos:
 1. Padronizar as variáveis
 2. Escolher eps com o gráfico das distâncias ao k-ésimo vizinho (k-distance)
 3. Aplicar DBSCAN e analisar grupos + ruído
 4. Perfil dos clientes atípicos (outliers)
 5. Comparar com o K-Means
"""
from pathlib import Path
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
from sklearn.preprocessing import StandardScaler
from sklearn.cluster import DBSCAN, KMeans
from sklearn.neighbors import NearestNeighbors
from sklearn.decomposition import PCA
from sklearn.metrics import adjusted_rand_score

PASTA = Path(__file__).parent

# Se faltar algum ficheiro de dados, gera-os automaticamente
if not all((PASTA / f).exists() for f in ("clientes.csv", "vendas_mensais.csv", "cestos_compras.csv")):
    import subprocess, sys
    subprocess.run([sys.executable, str(PASTA / "00_gerar_dados.py")], check=True)
RES = PASTA / "resultados"
RES.mkdir(exist_ok=True)
df = pd.read_csv(PASTA / "clientes.csv")

VARS = ["recencia_dias", "frequencia", "valor_total", "ticket_medio",
        "visitas_site_mes", "taxa_devolucao"]
X = StandardScaler().fit_transform(df[VARS])

# ----------------------------------------------------------------------
# 2. ESCOLHER eps: gráfico k-distance (procurar o "cotovelo")
# ----------------------------------------------------------------------
MIN_SAMPLES = 10
dist, _ = NearestNeighbors(n_neighbors=MIN_SAMPLES).fit(X).kneighbors(X)
dist_ordenada = np.sort(dist[:, -1])

# >>> ALUNOS: olhem para o gráfico e experimentem outros valores de EPS
EPS = 0.9

plt.figure(figsize=(7, 4))
plt.plot(dist_ordenada)
plt.axhline(EPS, color="red", linestyle="--", label=f"eps = {EPS}")
plt.xlabel("Clientes (ordenados)")
plt.ylabel(f"Distância ao {MIN_SAMPLES}.º vizinho")
plt.title("Escolha do eps (k-distance)")
plt.legend()
plt.tight_layout()
plt.savefig(RES / "14_dbscan_kdistance.png", dpi=120)

# ----------------------------------------------------------------------
# 3. DBSCAN
# ----------------------------------------------------------------------
db = DBSCAN(eps=EPS, min_samples=MIN_SAMPLES).fit(X)
df["cluster_dbscan"] = db.labels_
n_grupos = len(set(db.labels_)) - (1 if -1 in db.labels_ else 0)
n_ruido = int((db.labels_ == -1).sum())
print(f"eps={EPS}, min_samples={MIN_SAMPLES}")
print(f"Grupos encontrados: {n_grupos} | Clientes atípicos (ruído): {n_ruido} "
      f"({n_ruido / len(df):.1%})")
print(df["cluster_dbscan"].value_counts().sort_index().rename("n_clientes"))

# Visualização em 2D (PCA só para desenhar)
pc = PCA(n_components=2).fit_transform(X)
plt.figure(figsize=(8, 6))
for c in sorted(set(db.labels_)):
    m = db.labels_ == c
    if c == -1:
        plt.scatter(pc[m, 0], pc[m, 1], c="black", marker="x", s=30, label="Ruído (outliers)")
    else:
        plt.scatter(pc[m, 0], pc[m, 1], s=15, alpha=0.6, label=f"Grupo {c}")
plt.xlabel("Componente 1"); plt.ylabel("Componente 2")
plt.title("DBSCAN - grupos e outliers (projeção PCA)")
plt.legend()
plt.tight_layout()
plt.savefig(RES / "15_dbscan_grupos.png", dpi=120)

# ----------------------------------------------------------------------
# 4. PERFIL DOS CLIENTES ATÍPICOS vs. restantes
# ----------------------------------------------------------------------
df["tipo"] = np.where(df["cluster_dbscan"] == -1, "Atípico", "Normal")
print("\n=== PERFIL MÉDIO: atípicos vs normais ===")
print(df.groupby("tipo")[VARS].mean().round(2))
print("\nOs 5 clientes mais atípicos (maior valor total):")
print(df[df["tipo"] == "Atípico"].nlargest(5, "valor_total")[["id_cliente"] + VARS].to_string(index=False))
print("\nUso prático: clientes atípicos de valor muito alto -> tratamento VIP/gestor de conta; "
      "atípicos com muitas devoluções -> verificar possível fraude.")

# ----------------------------------------------------------------------
# 5. COMPARAR COM K-MEANS (k=4)
# ----------------------------------------------------------------------
km = KMeans(n_clusters=4, n_init=10, random_state=42).fit(X)
print(f"\nConcordância DBSCAN vs K-Means (ARI): {adjusted_rand_score(km.labels_, db.labels_):.3f}")
print(pd.crosstab(df["cluster_dbscan"], km.labels_,
                  rownames=["DBSCAN"], colnames=["K-Means"]))

df.to_csv(RES / "clientes_dbscan.csv", index=False)
plt.show()
