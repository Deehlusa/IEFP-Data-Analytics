"""
01_modelo_descritivo_clustering.py
MODELO DESCRITIVO: segmentação de clientes com K-Means (Fase 7 do projeto)

Passos:
 1. Selecionar variáveis (RFM + comportamento) e padronizá-las
 2. Escolher k: método do cotovelo (elbow) + coeficiente de silhueta
 3. Aplicar K-Means
 4. (Opcional) comparar com clustering hierárquico
 5. Interpretar e nomear os segmentos (perfis médios, radar, barras)
 6. Propor uma ação de marketing por segmento -> ficha de caracterização
"""
from pathlib import Path
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
from sklearn.preprocessing import StandardScaler
from sklearn.cluster import KMeans, AgglomerativeClustering
from sklearn.metrics import silhouette_score, adjusted_rand_score
from scipy.cluster.hierarchy import dendrogram, linkage

PASTA = Path(__file__).parent

# Se faltar algum ficheiro de dados, gera-os automaticamente
if not all((PASTA / f).exists() for f in ("clientes.csv", "vendas_mensais.csv", "cestos_compras.csv")):
    import subprocess, sys
    subprocess.run([sys.executable, str(PASTA / "00_gerar_dados.py")], check=True)
RES = PASTA / "resultados"
RES.mkdir(exist_ok=True)

# ----------------------------------------------------------------------
# 1. DADOS E VARIÁVEIS
# ----------------------------------------------------------------------
df = pd.read_csv(PASTA / "clientes.csv")

VARS = ["recencia_dias",      # R - há quantos dias comprou pela última vez
        "frequencia",         # F - nº de compras
        "valor_total",        # M - total gasto (€)
        "ticket_medio",       # comportamento
        "visitas_site_mes",   # comportamento
        "taxa_devolucao"]     # comportamento

# K-Means usa distâncias -> é OBRIGATÓRIO padronizar (média 0, desvio 1)
X = StandardScaler().fit_transform(df[VARS])

# ----------------------------------------------------------------------
# 2. ESCOLHER k: cotovelo + silhueta
# ----------------------------------------------------------------------
ks = range(2, 9)
inercias, silhuetas = [], []
for k in ks:
    km = KMeans(n_clusters=k, n_init=10, random_state=42).fit(X)
    inercias.append(km.inertia_)
    silhuetas.append(silhouette_score(X, km.labels_))

fig, eixos = plt.subplots(1, 2, figsize=(11, 4))
eixos[0].plot(ks, inercias, "o-")
eixos[0].set(title="Método do cotovelo (elbow)", xlabel="k", ylabel="Inércia")
eixos[1].plot(ks, silhuetas, "o-", color="green")
eixos[1].set(title="Coeficiente de silhueta", xlabel="k", ylabel="Silhueta média")
plt.tight_layout()
plt.savefig(RES / "01_elbow_silhueta.png", dpi=120)

print("k  | inércia | silhueta")
for k, i, s in zip(ks, inercias, silhuetas):
    print(f"{k}  | {i:7.1f} | {s:.3f}")

# >>> ALUNOS: com base nos gráficos, escolham k e justifiquem no relatório.
K = 4

# ----------------------------------------------------------------------
# 3. K-MEANS FINAL
# ----------------------------------------------------------------------
kmeans = KMeans(n_clusters=K, n_init=10, random_state=42).fit(X)
df["cluster"] = kmeans.labels_
print(f"\nSilhueta com k={K}: {silhouette_score(X, kmeans.labels_):.3f}")

# ----------------------------------------------------------------------
# 4. (OPCIONAL) CLUSTERING HIERÁRQUICO
# ----------------------------------------------------------------------
hier = AgglomerativeClustering(n_clusters=K, linkage="ward").fit(X)
print(f"Silhueta hierárquico (Ward): {silhouette_score(X, hier.labels_):.3f}")
print(f"Concordância K-Means vs hierárquico (ARI): "
      f"{adjusted_rand_score(kmeans.labels_, hier.labels_):.3f}  (1 = iguais)")

plt.figure(figsize=(10, 4))
dendrogram(linkage(X, method="ward"), truncate_mode="lastp", p=20,
           no_labels=True, color_threshold=None)
plt.title("Dendrograma (Ward) - últimos 20 agrupamentos")
plt.tight_layout()
plt.savefig(RES / "02_dendrograma.png", dpi=120)

# ----------------------------------------------------------------------
# 5. INTERPRETAR E NOMEAR OS SEGMENTOS
# ----------------------------------------------------------------------
perfil = df.groupby("cluster")[VARS].mean()
tamanho = df["cluster"].value_counts().sort_index()

# Nomeação semi-automática (só para K=4): pontuação RFM dos centróides
nomes = {c: f"Segmento {c}" for c in perfil.index}
if K == 4:
    z = (perfil - perfil.mean()) / perfil.std()
    pontuacao = z["valor_total"] + z["frequencia"] - z["recencia_dias"]
    ordem = pontuacao.sort_values(ascending=False).index.tolist()
    campeoes, perdidos = ordem[0], ordem[-1]
    meio = ordem[1:3]
    ocasionais = min(meio, key=lambda c: perfil.loc[c, "recencia_dias"])
    em_risco = [c for c in meio if c != ocasionais][0]
    nomes = {campeoes: "Campeões", ocasionais: "Clientes ocasionais",
             em_risco: "Em risco", perdidos: "Perdidos"}

df["segmento"] = df["cluster"].map(nomes)
perfil.index = perfil.index.map(nomes)
tamanho.index = tamanho.index.map(nomes)

print("\n=== PERFIL MÉDIO POR SEGMENTO ===")
print(perfil.round(2))
print("\n=== Nº DE CLIENTES POR SEGMENTO ===")
print(tamanho)

# --- Gráfico de radar (valores normalizados 0-1 entre segmentos)
perfil_norm = (perfil - perfil.min()) / (perfil.max() - perfil.min())
angulos = np.linspace(0, 2 * np.pi, len(VARS), endpoint=False).tolist()
angulos += angulos[:1]
fig, ax = plt.subplots(figsize=(7, 7), subplot_kw=dict(polar=True))
for nome, linha in perfil_norm.iterrows():
    valores = linha.tolist() + [linha.iloc[0]]
    ax.plot(angulos, valores, label=nome, linewidth=2)
    ax.fill(angulos, valores, alpha=0.08)
ax.set_xticks(angulos[:-1])
ax.set_xticklabels(VARS, fontsize=9)
ax.set_title("Perfil dos segmentos (radar)", pad=20)
ax.legend(loc="upper right", bbox_to_anchor=(1.3, 1.1))
plt.tight_layout()
plt.savefig(RES / "03_radar_segmentos.png", dpi=120)

# --- Gráfico de barras (uma variável por painel, valores reais)
perfil.plot(kind="bar", subplots=True, layout=(2, 3), figsize=(13, 7),
            legend=False, rot=20, sharex=False)
plt.suptitle("Média de cada variável por segmento")
plt.tight_layout()
plt.savefig(RES / "04_barras_segmentos.png", dpi=120)

# ----------------------------------------------------------------------
# 6. AÇÃO DE MARKETING + FICHA DE CARACTERIZAÇÃO (entregável)
# ----------------------------------------------------------------------
acoes = {
    "Campeões": "Programa de fidelização VIP, acesso antecipado a novidades e pedido de recomendações.",
    "Clientes ocasionais": "Cupão de 2.ª compra, newsletters com sugestões de outras categorias.",
    "Em risco": "Campanha de reativação personalizada: 'Sentimos a sua falta' + desconto limitado no tempo.",
    "Perdidos": "Inquérito de saída e oferta forte de recuperação; se não responderem, reduzir investimento.",
}
ficha = perfil.round(2).copy()
ficha.insert(0, "n_clientes", tamanho)
ficha.insert(1, "% clientes", (tamanho / len(df) * 100).round(1))
ficha["acao_marketing"] = [acoes.get(s, "(definir)") for s in ficha.index]
ficha.to_csv(RES / "ficha_segmentos.csv", encoding="utf-8-sig")
df.to_csv(RES / "clientes_segmentados.csv", index=False)

print("\n=== FICHA DE CARACTERIZAÇÃO ===")
for seg, linha in ficha.iterrows():
    print(f"\n[{seg}] {int(linha['n_clientes'])} clientes ({linha['% clientes']}%)")
    print(f"  Ação: {linha['acao_marketing']}")

print(f"\nGráficos e ficheiros guardados em: {RES}")
plt.show()
